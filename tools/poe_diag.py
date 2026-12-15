#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PoE 交换机自动诊断脚本（多厂家） —— 「千里眼摄像头调试专家」配套工具
=====================================================================
用途：插上网线、给定交换机管理 IP + 登录信息，脚本 SSH 进交换机执行
      各厂家 PoE 状态命令，解析输出并生成"调摄/排障报告"。

支持厂家：huawei / h3c / cisco / ruijie / dahua / hikvision / tplink / ubiquiti
协议：SSH（优先 paramiko；否则回退 plink/ssh）

用法示例（账号密码以现场实际为准，本工具不内置任何默认凭据）：
  python poe_diag.py --host 192.168.1.1 --user <用户名> --password <实际密码> --vendor huawei
  python poe_diag.py --host 192.168.1.1 --user <用户名> --askpass --vendor auto
  python poe_diag.py --host 192.168.1.1 --user <用户名> --password <实际密码> --vendor cisco --port 22

说明：
  - 凭据仅在本进程内使用，不落盘、不回传。
  - 只读查询，不执行任何写配置命令。
  - auto 模式会尝试常见命令并启发式识别厂家与端口状态。
"""

import argparse
import getpass
import re
import sys
import subprocess
import json

# 各厂家"查看 PoE 状态"的命令模板（只读）
VENDOR_CMDS = {
    "huawei":  ["display poe interface", "display poe power", "display poe pse summary"],
    "h3c":     ["display poe interface", "display poe power", "display poe pse summary"],
    "cisco":   ["show power inline", "show power inline detail"],
    "ruijie":  ["show power inline", "show power inline interface gigabitethernet 0/1"],
    "dahua":   ["show poe interface", "show poe power"],
    "hikvision": ["display poe interface", "display poe power"],
    "tplink":  ["show poe power", "show poe interface"],
    "ubiquiti": ["show poe status"],
}


def ssh_paramiko(host, port, user, password, cmds, timeout=15):
    try:
        import paramiko
    except ImportError:
        return None, "paramiko 未安装（pip install paramiko），将回退 plink/ssh"
    try:
        c = paramiko.SSHClient()
        c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        c.connect(host, port=port, username=user, password=password, timeout=timeout, look_for_keys=False, allow_agent=False)
        out = []
        for cmd in cmds:
            stdin, stdout, stderr = c.exec_command(cmd, timeout=timeout)
            out.append("### " + cmd + "\n" + stdout.read().decode(errors="ignore"))
        c.close()
        return "\n".join(out), None
    except Exception as e:
        return None, "paramiko 连接失败: %s" % e


def ssh_cli(host, port, user, password, cmds, cli="plink"):
    """回退：使用 plink(putty) 或 ssh(OpenSSH)。plink 支持 -pw 明文密码。"""
    joined = " && ".join(cmds)
    if cli == "plink":
        cmd = ["plink", "-ssh", "-pw", password, "-P", str(port), "%s@%s" % (user, host), joined]
    else:  # OpenSSH（密码登录需 sshpass，Windows 一般没有；此处仅演示 key 登录）
        cmd = ["ssh", "-p", str(port), "%s@%s" % (user, host), joined]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if r.returncode != 0 and cli == "plink" and b"password" in r.stderr.encode("utf-8", "ignore"):
            return None, "plink 需交互或命令异常: " + r.stderr
        return r.stdout, None
    except Exception as e:
        return None, "%s 回退失败: %s" % (cli, e)


def parse_report(raw, vendor):
    """极简解析：提取端口状态/功率/异常关键词，给出调摄建议。"""
    if not raw:
        return []
    findings = []
    # 关键词命中（跨厂家通用）
    rules = [
        (r"Admin\s*State[^\n]*Disable|Admin\s*=\s*Disable|Oper\s*State\s*=\s*Down|power inline never",
         "端口 PoE 被关闭(Disabled/never) → 需 poe enable / power inline auto 打开"),
        (r"overcurrent|overload|power-deny|power-limit|power-lack",
         "过载/功率超限 → 总预算或单口上限不足，关非关键端口或换更大预算交换机"),
        (r"class fail|pd-class-mismatch|classification failed",
         "分级(class)失败 → 升固件 / 试 undo poe legacy disable / 确认标准匹配"),
        (r"searching|fault",
         "状态停留在 searching/fault → 协议/标准不匹配或 PD 异常"),
        (r"thermal|temperature",
         "过热保护 → 改善散热/通风"),
    ]
    for pat, advice in rules:
        if re.search(pat, raw, re.IGNORECASE):
            findings.append(advice)
    # 提取端口+状态行（示例匹配华为/H3C/Cisco常见格式）
    port_lines = re.findall(r"(?:GigabitEthernet|GE|Gi|Gigabit|Eth|Port)[^\n]*(?:Enable|Disable|Up|Down|on|off|auto)[^\n]*", raw)
    return findings, port_lines


def main():
    ap = argparse.ArgumentParser(description="PoE 交换机自动诊断（多厂家）")
    ap.add_argument("--host", required=True, help="交换机管理 IP")
    ap.add_argument("--user", required=True, help="登录用户名")
    ap.add_argument("--password", default=None, help="登录密码（不推荐命令行明文，可用 --askpass）")
    ap.add_argument("--askpass", action="store_true", help="交互输入密码")
    ap.add_argument("--vendor", default="auto", help="厂家: huawei/h3c/cisco/ruijie/dahua/hikvision/tplink/ubiquiti/auto")
    ap.add_argument("--port", type=int, default=22, help="SSH 端口，默认 22")
    ap.add_argument("--out", default=None, help="报告输出路径(json)，默认打印到控制台")
    args = ap.parse_args()

    password = args.password
    if args.askpass and not password:
        password = getpass.getpass("交换机密码: ")

    vendor = args.vendor.lower()
    cmds = VENDOR_CMDS.get(vendor, VENDOR_CMDS["huawei"])
    if vendor == "auto":
        cmds = ["display poe interface", "show power inline", "show poe status"]

    print("[*] 连接 %s:%d 厂家=%s ..." % (args.host, args.port, vendor))
    raw, err = ssh_paramiko(args.host, args.port, args.user, password, cmds)
    if raw is None:
        print("    paramiko: %s" % err)
        # 回退 plink
        raw, err2 = ssh_cli(args.host, args.port, args.user, password, cmds, "plink")
        if raw is None:
            raw, err2 = ssh_cli(args.host, args.port, args.user, password, cmds, "ssh")
        if raw is None:
            print("[!] 无法获取交换机数据：%s" % err2)
            print("    请确认：1) 本机与交换机管理 IP 网络可达；2) 已装 paramiko 或 putty(plink)；3) 凭据正确。")
            sys.exit(2)

    findings, port_lines = parse_report(raw, vendor)
    report = {
        "host": args.host,
        "vendor_hint": vendor,
        "raw_excerpt": raw[:4000],
        "findings": findings,
        "port_lines_sample": port_lines[:30],
    }
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print("[+] 报告已写入 %s" % args.out)
    else:
        print("\n========== PoE 诊断报告 ==========")
        print("交换机: %s  厂家推断: %s" % (args.host, vendor))
        if findings:
            print("\n[发现的问题 / 调摄建议]")
            for i, f in enumerate(findings, 1):
                print("  %d. %s" % (i, f))
        else:
            print("\n[未发现明显异常关键词]（仍建议人工核对端口 Up/功率余量）")
        if port_lines:
            print("\n[端口状态采样]")
            for l in port_lines[:15]:
                print("  " + l.strip())
        print("\n[下一步] 把本报告贴给「千里眼摄像头调试专家」即可获得逐厂家处置步骤。")


if __name__ == "__main__":
    main()

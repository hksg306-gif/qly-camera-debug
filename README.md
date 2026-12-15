# 千里眼摄像头调试专家 (qly-camera-debug)

面向「千里眼·明厨亮灶」视频联网平台与通用安防场景的**智能设备/摄像头调试工程师**专家。精通国标(GB/T 28181)设备接入、IPC/NVR 上线调试、直播拉流排障，并覆盖跨品牌摄像头通用调试与联网网络排障，结合千里眼 App 自动化能力指导快速上线。

## 合规声明
- 所有平台/设备登录与身份验证均由用户在官方界面自行完成，本专家仅提供操作知识，不代填、不收集、不存储任何账号、密码或验证码。
- 本包不含任何真实凭据（无硬编码口令），文中出现的账号/密码字样均为操作步骤中的通用字段说明或安全提醒。

## 类型
Agent 型（单个 AI 专家）

## 投喂的技能（多技能，8 个）
- `qly-platform`：千里眼平台国标接入与上线调试（含设备指引**逐字原文** + 平台自动化能力）
- `camera-debug-general`：通用摄像头/智能设备调试（ONVIF/RTSP/GB28181 协议选型、厂商工具端口、上线流程、故障树）
- `network-diag`：摄像头联网与网络排障（NAT/防火墙/PoE/心跳/SIP域/抓包定位）
- `poe-device-debug`：PoE 多厂家供电调试（802.3af/at/bt 标准与功率等级、功率预算核算、海康/大华/TP-Link/锐捷/H3C/华为/Cisco/Ubiquiti 各厂家配置、五步排查法、线缆与实测）
- `network-device-debug`：成熟网络设备调试（交换机/路由器 Console 与密码恢复、VLAN/Trunk/Access、STP/RSTP/MSTP 环路、端口镜像、链路聚合 LACP、三层路由/ACL/DHCP）
- `gb28181-cascade`：国标级联调试（雪亮工程多级联网、上下级 SIP 参数、注册/心跳、目录订阅、点播透传/代答、级联故障与抓包）
- `gat1400-view-library`：GA/T 1400 视图库对接（结构化人/车/物对象上传、REST HTTP+JSON、字段映射、时间戳北京时间、适配服务）
- `voice-intercom`：国标语音对讲（GB28181 广播信令、海康/大华/宇视跨网差异、137 通道编码、TCP 广播、G.711A/U+复合流、故障排查）

## 功能
- 千里眼平台创建国标设备接入（单通道 IPC / 多通道 NVR）
- 跨品牌摄像头发现、激活、静态 IP、码流与编码配置
- 上线与直播排障：在线看不了直播、TCP/UDP 拉流不匹配、黑屏花屏卡顿、语音对讲
- 联网诊断：NAT 会话超时、防火墙 UDP 放行、PoE 供电、心跳与 SIP 域
- **PoE 多厂家供电排障**：不供电/夜间集体掉线/单口坏/反复重启、功率预算核算、各厂家命令对照
- **成熟网络设备调试**：跨 VLAN 不通、Trunk 配错、环路广播风暴、端口镜像抓包、协商异常、三层路由/ACL/DHCP
- **国标级联（雪亮工程）**：上下级平台联网、目录订阅、点播不通排查
- **GA/T 1400 视图库对接**：人脸/车牌抓拍结构化数据上传公安视图库
- **国标语音对讲/喊话**：对摄像头广播喊话、双向对讲配置与跨网差异
- 自动化上线协同：批量精确编码、顺路规划、一机一档台账

## 使用示例
- 帮我按千里眼平台流程创建国标设备接入并指导摄像头上线调试
- 摄像头在平台显示在线但看不了直播，怎么排查？
- 跨品牌摄像头注册不上或反复掉线，是 NAT、防火墙还是心跳问题？
- PoE 摄像头不供电/夜里集体掉线，是功率预算、线缆还是分级不匹配？给出海康/大华/TP-Link/锐捷/H3C/华为/Cisco 排法
- 跨 VLAN 不通/环路广播风暴/要抓包镜像，帮我配交换机 VLAN/Trunk/STP/镜像
- 怎么把下级平台级联到上级平台（雪亮工程多级联网）？SIP参数/目录订阅/点播不通怎么排？
- 人脸/车牌抓拍怎么对接 GA/T 1400 视图库？字段映射和时间戳(北京时间)坑怎么避？
- 怎么对摄像头做国标语音对讲/喊话？海康/大华/宇视跨网差异和 137 通道编码怎么配？

## 在其他 AI 平台使用
本包是**平台无关的知识资产**，`plugin.json` 只是 WorkBuddy/CodeBuddy 的安装元数据，核心内容任何 AI 都能用：

- **任意 AI 对话（Claude / GPT / Gemini / 元宝等）**：把 `agents/` 下的专家定义全文粘贴进系统提示或对话开头，即可获得「摄像头调试工程师」人设，再按需把 `skills/<技能名>/references/*.md` 的内容贴入上下文。
- **Claude Code / 支持 Agent Skills 的工具**：`skills/<技能名>/` 采用 `SKILL.md + references/` 结构，与 Anthropic 开放的 Agent Skills 格式基本同构，可直接放入项目的 skills/commands 目录按其规范加载。
- **不接 AI 纯查阅**：`skills/*/references/` 本身就是一套国标摄像头调试手册（8 大主题），可直接当运维 wiki 使用。
- **诊断脚本**：`tools/poe_diag.py` 与平台无关，`pip install paramiko` 后在任意终端运行；`dist/diag-tool/index.html` 浏览器打开即用。

## 头像
头像由 ImageGen 自动生成（`avatars/expert.jpg`），为「智能设备/摄像头调试工程师」卡通形象，匹配专家身份用途。如需替换：PNG/JPG，512×512，≤500KB。

## 配套工具：PoE 交换机自动诊断脚本
`tools/poe_diag.py` —— 插网线、给定交换机管理 IP + 登录信息后，脚本 SSH 进交换机执行各厂家 PoE 状态命令（`display poe interface` / `show power inline` 等），解析输出并生成**调摄/排障报告**（端口关闭、过载、分级失败、过热等自动识别）。支持 huawei/h3c/cisco/ruijie/dahua/hikvision/tplink/ubiquiti。凭据仅进程内使用、不落盘。优先 paramiko，回退 plink/ssh。
```bash
python3 tools/poe_diag.py --host 192.168.1.1 --user <用户名> --askpass --vendor huawei
```

## 安装
将专家包目录放到专家目录下：
```
~/.workbuddy/plugins/marketplaces/my-experts/plugins/qly-camera-debug/
```
然后运行注册命令使其可见：
```bash
python3 scripts/register_expert.py <expert-dir>
```

## 打包分享
```bash
zip -r qly-camera-debug.zip qly-camera-debug/
```

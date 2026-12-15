---
name: poe-device-debug
description: PoE供电设备调试知识库：802.3af/at/bt标准与功率等级、功率预算核算公式、海康/大华/TP-Link/锐捷/H3C/华为/Cisco/Ubiquiti各厂家配置、五步排查法与故障树、线缆要求与实测方法
---

# PoE 设备调试技能

本技能覆盖各主流厂家 **PoE 交换机 / PoE 注入器 / 光电复用设备** 的供电调试与排障，供专家在摄像头、无线 AP、IP 电话、门禁等受电端（PD）出现"不供电 / 晚上集体掉线 / 单口无 PoE / 反复重启"时调用。

## 资料
- `references/poe-vendor-debug.md`：PoE 标准与功率等级、功率预算核算公式、各厂家 Web/CLI 配置命令对照（海康、大华、TP-Link、锐捷、H3C、华为、Cisco、Ubiquiti）、五步定位法、故障树、线缆要求、实测方法。

## 使用方式
- 现象为"摄像头不供电 / 夜间整批掉线 / 单口无 PoE / 反复重启 / 分级失败" → 用本技能逐条核对。
- 需要具体厂家命令（如 `display poe interface` 还是 `show power inline`）→ 查 references 中各厂商小节。
- 供电正常但设备"连不上平台 / 注册不上" → 转 `network-diag` / `camera-debug-general`。
- 涉及交换机 VLAN/Trunk/STP/镜像等配置 → 转 `network-device-debug`。
- **自动读取（插网线直连交换机后）**：配套工具 `tools/poe_diag.py` 可 SSH 进交换机自动执行各厂家 PoE 状态命令、解析输出并生成调摄报告。

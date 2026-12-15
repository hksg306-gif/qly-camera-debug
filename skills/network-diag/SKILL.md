---
name: network-diag
description: 摄像头联网与网络排障知识库：IP/DHCP/静态、NAT会话超时、防火墙UDP放行、PoE供电、心跳与SIP域、抓包定位
---

# 摄像头联网与网络排障技能

本技能处理摄像头"连不上平台/反复掉线/流拉不通"等**网络层**问题，供专家在信令与媒体不通时调用。

## 资料
- `references/network-troubleshooting.md`：连通性排查顺序、GB28181 端口（SIP 5060 / RTP 段）、NAT 会话超时高发故障、PoE 功率、心跳/SIP 域、注册 401 锁定时长、抓包与模拟器定位法。

## 使用方式
- 现象为"注册不上线 / 在线但流离线 / 反复掉线 / 能 ping 通但收不到流" → 用本技能逐条核对。
- 配合 `camera-debug-general` 的故障树与 `qly-platform` 的平台侧步骤综合定位。

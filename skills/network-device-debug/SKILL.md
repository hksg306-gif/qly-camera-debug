---
name: network-device-debug
description: 成熟网络设备(交换机/路由器)调试知识库：Console登录与密码恢复、VLAN/Trunk/Access/Hybrid、STP/RSTP/MSTP与环路、端口镜像、链路聚合、三层路由/ACL/DHCP、常见故障树与华为/H3C/锐捷/Cisco命令对照
---

# 网络设备调试技能

本技能覆盖**成熟网络设备（企业交换机、路由器、三层交换机）**的通用调试与排障，供专家在摄像头/设备"联网配置、跨网段不通、环路、镜像抓包、端口协商异常"等场景调用。与具体摄像头平台无关，是网络层的通用能力底座。

## 资料
- `references/network-device-debug.md`：Console 登录与密码恢复、VLAN/Trunk/Access/Hybrid 配置、STP/RSTP/MSTP 与环路定位、端口镜像（本地/远程，二层目的口必配 stp disable + undo mac-learning）、链路聚合 LACP、三层路由/ACL/DHCP、常见故障树与各厂家命令对照。

## 使用方式
- 现象为"跨 VLAN 不通 / Trunk 配错 / 环路广播风暴 / 端口反复 UP-DOWN / 要抓包镜像 / 协商成百兆" → 用本技能。
- 涉及 PoE 供电本身 → 转 `poe-device-debug`；涉及摄像头注册/流拉不通 → 转 `network-diag` / `camera-debug-general`。
- 命令默认给出华为/H3C（Comware）与 Cisco（IOS）对照，锐捷接近 Cisco，TP-Link/Ubiquiti 见对应小节。

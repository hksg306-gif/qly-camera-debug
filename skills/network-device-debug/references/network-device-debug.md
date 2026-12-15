# 网络设备调试 · 交换机/路由器实战手册

> 面向企业交换机、路由器、三层交换机的通用调试。厂商命令对照：华为/H3C 用 Comware（display / system-view），Cisco/锐捷用 IOS-like（show / configure terminal），TP-Link/Ubiquiti 见末节。

---

## 一、Console 登录与密码恢复

- **Console 登录**：USB 转串口（9600 8N1，无流控）→ 超时进用户视图；首次须设 `super password` / `enable password`。
- **忘记密码**：
  - 华为/H3C：重启按 `Ctrl+B` 进 BootROM → 跳过当前配置启动（Skip）→ 起后 `save` 前先 `[Sys] super password cipher xxx` 重置；或 `reset saved-configuration` 清空（会丢配置，慎用）。
  - Cisco：重启按 `Ctrl+Break` 进 ROMMON → `confreg 0x2142` → `reset` → 启动后 `copy start run` 改密码再 `config-register 0x2102`。
- **固件升级**：先 `dir` 确认空间，`backup` 配置，`ftp/tftp` 传 `.bin` → `boot-loader file ...`(H3C) / `copy ... flash:`(Cisco) → 设下次启动 → 重启验证。

---

## 二、VLAN / Trunk / Access / Hybrid

### 华为/H3C（Comware）
```
vlan 10                                  # 创建
interface GigabitEthernet0/0/1
 port link-type access
 port default vlan 10                    # Access 口
# Trunk：
 port link-type trunk
 port trunk pvid vlan 1
 port trunk permit vlan 10 20 100        # 或 permit vlan all
# Hybrid（可同时带 tag/untag，摄像头管理常用）：
 port link-type hybrid
 port hybrid pvid vlan 10
 port hybrid vlan 10 100 untagged
```

### Cisco / 锐捷（IOS-like）
```
vlan 10
 name CAM
interface gigabitethernet0/1
 switchport mode access
 switchport access vlan 10
# Trunk：
 switchport mode trunk
 switchport trunk native vlan 1
 switchport trunk allowed vlan 10,20,100   # 或 allow vlan all
```

### 避坑
- Trunk **两端允许 VLAN 必须一致**：避免一端 permit all、另一端只放行业务 VLAN，否则对端 VLAN 流量被丢弃。
- 不要一端 Trunk、另一端 Access 连不同设备，导致 VLAN 不通。
- VLAN 1 环路：确认不需要 VLAN 1 通过的端口取消其通过；VLAN 1 默认允许易引发隐性环路。

---

## 三、STP / RSTP / MSTP 与环路定位

- **查看状态（H3C/Cisco 通用思路）**：
  ```
  display stp                                 # 根桥/角色
  display stp brief                           # 各端口 STP 状态(ROOT/DESI/ALTE/BLK)
  display stp vlan 4081                       # 指定 VLAN 生成树
  ```
- **边缘端口**：接 PC/终端的口配 `stp edged-port enable`（H3C）/`spanning-tree portfast`（Cisco），避免终端 UP/DOWN 触发拓扑重算；连不支持 STP 设备的口建议关闭 STP。
- **稳定性**：`stp timer-factor 5~7`（H3C）增强稳定性。
- **PVST+ 互通**：H3C 跑 MSTP/RSTP 与 Cisco 私有 PVST+ 互通易异常 → 建议改为**三层互连**规避。
- **环路定位**：`display mac-address` 看是否某 MAC 在多个口出现（典型环路特征）；`display interface brief` 看端口错误计数/广播风暴；限速抑制：`broadcast-suppression 5`（百分比）。

---

## 四、端口镜像（抓包定位摄像头流/信令必备）

> **关键铁律**：二层镜像**目的口必须** `stp disable` + `undo mac-address learning`，否则 STP 把口推到 forwarding 与"只进不出"硬件冲突 → `local fault` → 物理口反复 UP/DOWN 振荡，且镜像 VLAN 可能被 STP block 导致抓不到包。

### 本地镜像（H3C/华为）
```
observe-port 1 interface GigabitEthernet0/0/24     # 目的口
interface GigabitEthernet0/0/1
 port-mirroring to observe-port 1 both             # 源口双向
# 目的口规范配置：
interface GigabitEthernet0/0/24
 stp disable
 undo mac-address learning
 port access vlan 999
```

### 远程二层镜像（跨交换机，H3C 标准）
```
# 源设备
vlan 999
 mac-address learning disable                      # 镜像专用 VLAN 关学习
interface Ten-GigabitEthernet1/0/1
 port link-type trunk
 port trunk permit vlan 999
 undo stp enable                                   # 只透传镜像VLAN，无环路风险
 port trunk pvid vlan 4094                         # 用无效PVID防漏帧
mirroring-group 1 remote-source
mirroring-group 1 mirroring-port G1/0/2 both
mirroring-group 1 remote-probe vlan 999
# 目的设备
mirroring-group 1 remote-destination
interface G2/0/18
 stp disable
 undo mac-address learning
 mirroring-group 1 monitor-port
```

### 锐捷（IOS-like）
```
monitor session 1 source interface gigabitethernet 0/1 both
monitor session 1 destination interface gigabitethernet 0/2
# 远程：
vlan 7
 remote-span
monitor session 1 source remote vlan 7
monitor session 1 destination remote vlan 7 interface gigabitethernet 0/2 switch
```
- 验证：`display mirroring configuration`(H3C) / `show monitor`(锐捷/Cisco)；`display mirroring statistics` 看镜像计数。

---

## 五、链路聚合（LACP，上联带宽/冗余）

### 华为/H3C
```
interface Eth-Trunk 1
 mode lacp
 trunkport GigabitEthernet0/0/1
 trunkport GigabitEthernet0/0/2
 port link-type trunk
 port trunk permit vlan all
```
### Cisco
```
interface Port-channel 1
 switchport mode trunk
 channel-group 1 mode active        # LACP active
```

---

## 六、三层路由 / ACL / DHCP（跨网段摄像头管理）

- **SVI/网关**：`interface Vlanif10`(H3C) / `interface vlan 10`(Cisco) → `ip address 192.168.10.1 24`；`ip routing` 开启三层。
- **静态路由**：`ip route-static 0.0.0.0 0 192.168.1.1`(H3C) / `ip route 0.0.0.0 0.0.0.0 192.168.1.1`(Cisco)。
- **DHCP（摄像头自动获取）**：
  ```
  dhcp enable
  ip pool cam
   network 192.168.10.0 mask 24
   gateway-list 192.168.10.1
   dns-list 223.5.5.5
   option 66 ip-address 192.168.10.100     # 可选：IPC 国标/ONVIF 发现服务器
  interface Vlanif10
   dhcp select global
  ```
- **ACL（限制摄像头出网/放通平台端口）**：
  ```
  acl number 3000
   rule 5 permit ip destination 10.0.0.0 0.0.0.255
   rule 10 deny ip
  interface Vlanif10
   traffic-filter inbound acl 3000
  ```

---

## 七、常见故障树（成熟网络排障）

| 现象 | 可能原因 | 处置 |
|---|---|---|
| 跨 VLAN 不通 | Trunk 两端允许 VLAN 不一致 / SVI 未配 IP / 未 `ip routing` | 对齐 permit vlan；配网关；开路由 |
| 广播风暴 / 环路 | 冗余链路未跑 STP / 镜像 VLAN 混入业务 | `display mac-address` 定位；启 STP；隔离镜像 VLAN |
| 端口反复 UP/DOWN | 二层镜像目的口未 `stp disable` / 双工不匹配 / 网线劣质 | 关 STP+关MAC学习；`speed/duplex` 强制；换线 |
| 协商成百兆 | 网线 4 芯 / 残存线对 / 端口限速 | 8 芯全通 Cat5e+；`speed 1000` 强制 |
| 端口 err-disabled | PoE 静态上限低于 PD 最小 / BPDU Guard | `shutdown/no shutdown`；调 PoE 上限；`errdisable recovery` |
| 丢包/延迟大 | 拥塞无 QoS / 环路微暴 | 配 QoS 优先 IPC 流；查 STP 拓扑 |
| 远程镜像抓不到包 | 镜像 VLAN 被 STP block / 未关学习 | 镜像 VLAN `undo stp enable` + `mac-address learning disable` |

---

## 八、其他厂家速记

- **TP-Link（企业级）**：Web 为主，CLI 类 Cisco-lite；VLAN/Trunk/镜像在「二层交换」菜单；PoE 见 poe-device-debug。
- **Ubiquiti UniFi**：Controller GUI 配 VLAN/Port Profile/Port Mirror（Mirror 在端口高级）；CLI `show interfaces`, `show stp`；EdgeSwitch 走类 Cisco CLI。
- **Huawei CloudEngine(CE) / 数通老款**：Comware 风格同 H3C；CE 系用 `interface 10GE1/0/1` + `commit`。

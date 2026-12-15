# PoE 设备调试 · 各厂家实战手册

> 适用对象：PoE 交换机 / 注入器（PSE）给摄像头、无线 AP、IP 电话、门禁（PD）供电时的调试与排障。
> 核心逻辑：**供电端(PSE) → 传输介质(网线) → 受电端(PD)**，逐层定位。

---

## 一、PoE 标准与功率等级（先认标准，别碰非标）

| 标准 | 别名 | 单口最大(实际给PD) | 典型应用 |
|---|---|---|---|
| IEEE 802.3af | PoE | 15.4W(标称)/12.95W(到PD) | 普通半球、低功耗 IPC |
| IEEE 802.3at | PoE+ | 30W(标称)/25.5W(到PD) | 4MP~8MP IPC、带 IR/加热球机 |
| IEEE 802.3bt Type 3 | PoE++ | 60W(到PD) | 高功率球机、PTZ |
| IEEE 802.3bt Type 4 | PoE++ | 90W(到PD) | 90W 设备、小型基站 |

- **分级(Class)**：PD 上电握手时通过 25kΩ 特征电阻向 PSE 声明功率等级（Class 0~8）。PSE 据此分配预算。
- **识别非标 PoE**：规格书只写"PoE 供电"不标 IEEE 标准、插上就直接输出高压的，多半是非标。**非标 PoE 无检测环节，插到非 PoE 设备(普通电脑网口)会直接灌 48V，轻则烧端口、重则烧毁主板**。认准明确标注 802.3af/at/bt 的标准设备。

---

## 二、功率预算核算（供电算错一个数，夜里集体掉线）

- **整机可接数量公式**：`可接台数 = 交换机总PoE预算(W) × 0.85 ÷ 单台摄像头峰值功耗(W)`
  - 乘 0.85 = 预留 15% 功率冗余，防止夜间红外开启瞬时峰值触发过载保护。
  - 例：370W 总预算 24 口交换机，接峰值 22.8W 的 AI 摄像机 → `370×0.85÷22.8≈13.8` → **建议上限 14 台，不是 24 台**。
- **冗余原则**：整机负载超过 85% 即危险，超过 90% 交换机会切断端口；建议总预算打八五折 + 至少 20% 余量。
- **过载保护后果**：总功耗逼近上限时，交换机会随机切断部分端口或导致所有设备供电不足 → 表现为"夜里集体掉线 / 时好时坏"。处置：关掉非关键端口 PoE，或将高功耗设备挪到独立小功率交换机 / PoE++ 交换机。

---

## 三、各厂家配置命令对照（Web 与 CLI）

> 通用排障口诀：**一查配置（端口是否 Enable）、二查功率余量、三查线缆、四查协议兼容、五看日志**。

### 1. 华为 / H3C（Comware 风格）
- 整机/端口状态：
  ```
  display poe pse summary        # 整机 PSE 总功率余量
  display poe interface GigabitEthernet 0/0/1   # 单端口 Admin/Oper/Pow-Class/Fault
  display poe power              # 各端口 CURPW 与整机总能力
  display poe information        # 已用功率是否超阈值(通常90%)
  display poe system             # 全局 PoE 是否开启
  ```
- 开启/调上限（接口视图）：
  ```
  system-view
  interface GigabitEthernet 0/0/1
  poe enable                    # 手动开启端口 PoE（部分机型默认关闭）
  poe max-power 30000           # 单口上限(毫瓦)，pd 请求超限显示 power-deny 时调大
  quit
  poe bt enable                 # 启用 802.3bt Type4 全能力(协商降级时)
  ```
- 兼容老设备：`undo poe legacy disable`（部分老 PD 需放开非标准检测）。
- 判定：`Admin State=Enable`、`Oper State=Up`、`Delivering Power` 稳定在标称±8%；`Fault Reason` 含 `pd-class-mismatch` 多为分级失败。

### 2. 新华三（同 Comware，命令同上）+ 小贝系列自检
- 小贝通用故障手册要点：
  - Trunk 两端允许 VLAN 须一致（避免一端 permit all、另一端没配）。
  - 边缘端口：`stp edged-port enable`（接 PC 的口）；连不支持 STP 的设备时关闭该口 STP，避免 UP/DOWN 干扰生成树。
  - STP 稳定性：`stp timer-factor 5~7`。
  - H3C 与 Cisco 互通建议三层互连，避免 MSTP/RSTP 与 Cisco 私有 PVST+ 互通异常。

### 3. 锐捷（Ruijie，IOS-like）
- 状态/配置：
  ```
  show power inline                          # PoE 总预算与端口状态
  show power inline interface gigabitethernet 0/1
  configure terminal
  interface gigabitethernet 0/1
  power inline auto                          # auto/static/never；never=禁用检测并不供电
  power inline consumption 15400             # 手动覆盖 IEEE 分级(毫瓦)，回收被多算的预算
  ```
- 镜像配置（见 network-device-debug）：`monitor session 1 source ...`、`monitor session 1 destination ...`。

### 4. Cisco（IOS / IOS-XE）
- 状态/配置：
  ```
  show power inline                          # 端口 Admin/Oper/Power(W)/Device/Class/Max
  show power inline detail                   # 详细
  show power inline consumption              # 手动预算覆盖后的实际
  configure terminal
  interface gigabitethernet1/0/1
  power inline auto                          # auto/static/never
  power inline consumption 7000              # 已知 PD 实际功耗时覆盖，防预算被虚耗
  power inline static max 5000               # 绝对上限，超限则 ILPOWER_POWER_DENY
  ```
- 关键点：Cisco PD 用 CDP 上报真实功耗并自动调整预算；第三方 IEEE PD 按 Class 预算（Class 0/3 默认算 15.4W）。预算超订 ≤20% 降可靠性，>20% 短路保护关闭交换机。
- 错误态：`err-disabled`（静态上限低于 PD 最小需求）→ `shutdown` / `no shutdown` 清除。

### 5. 海康（Hikvision PoE 交换机 / NVR 内置 PoE）
- Web：设备管理 → PoE 设置 → 勾选端口「启用 PoE」；部分机型支持按端口限功率。
- 常见坑：海康部分 PoE 交换机**默认关闭端口 PoE**，必须逐个 Enable；日志出现 `PoE power-off due to overcurrent` / `classification failed` 指向过载或分级失败。

### 6. 大华（Dahua PoE 交换机）
- Web/CLI：检查全局 PoE 开关 + 端口 PoE 开关（部分机型有全局开关）。
- 单口无 PoE 但其他正常：①配置被关 → 开启；②该口曾接超限设备触发保护 → 移除后重启交换机恢复；③交叉验证同线同终端换口正常 → 端口硬件损坏送修。

### 7. TP-Link（通用/安防 PoE 交换机）
- Web：PoE → PoE 配置 → 端口启用 / 优先级（High/Medium/Low）。优先级低的端口在预算不足时先被断电。
- 同样存在默认关闭 PoE 的型号，需手动开启。

### 8. Ubiquiti（UniFi / EdgeSwitch）
- UniFi：Controller → Devices → 交换机 → Ports → PoE 开关（Auto/Off/24V Passive）；注意 UniFi 有 **24V Passive（非标准）** 与 802.3af/at 两档，接标准 PD 须选 802.3 模式，否则不兼容。
- EdgeSwitch（CLI，类 Cisco）：`show poe status`、`poe opmode <auto|static>`。

---

## 四、五步定位法（现场口诀）

1. **查配置**：`display poe interface` / `show power inline`，确认目标端口 `Admin=Enable`、`Oper=Up`；显示 Disabled 则 `poe enable` 打开。
2. **查功率余量**：`display poe power` / `show power inline`，整机已用是否 >85%；超了先关非关键端口 PoE。
3. **查线缆**：必须 **8 芯全通、超五类(Cat5e)及以上无氧铜、长度 ≤80~100m**。4 芯线 / 铜包铝(CCA) 压降大，握手阶段即失败；水晶头氧化、墙内"鬼线"是常犯。
4. **查协议兼容**：终端标的是 `IEEE 802.3af/at` 而非 `12V DC` 或模糊"PoE 兼容"；状态长期 `searching/fault` 多为标准不匹配（老设备试 `undo poe legacy disable` 或切换 A/B 线序供电模式）。
5. **看日志**：筛 `class fail` / `overload` / `thermal` / `power-deny` / `pd-class-mismatch`；频繁 `class fail` 多需升级固件。

---

## 五、典型故障树

| 现象 | 可能原因 | 处置 |
|---|---|---|
| 端口灯亮但终端不启动 | 端口 PoE 关 / 全局开关关 / 分级失败 | 开 PoE；查 `classification failed` 升固件 |
| 单口无 PoE，其他正常 | 端口被关 / 该口过载保护 / 端口硬件坏 | 开启；移除超限设备重启；交叉验证判硬件损坏 |
| 整批/夜间集体掉线 | 总功率超 85% / IR 夜间峰值触发过载 | 关非关键端口；换更大总预算交换机；降 IR 亮度 |
| 终端反复重启 | 网线虚接 / 单口过载(启动电流大) / 终端电源坏 / 过热保护 | 重做水晶头；查端口上限；换终端；改善散热 |
| 供电不稳电压低 | 线过长(>80m) / 线径细(非 Cat5e) / 接触电阻大 | 换优质屏蔽线重做头；超 100m 用 PoE 中继器或光纤+本地供电 |
| 分级失败(class fail) | 固件旧 / 端口芯片异常 / 非标 PD | 升固件；`undo poe legacy disable`；换标准 PD |
| 非标 PoE 烧设备 | 用了只写"PoE"不标标准的交换机 | 立即停用非标；标准设备认准 af/at/bt |

---

## 六、线缆与实测要求

- **线材**：8 芯全通、超五类(Cat5e)或六类(Cat6)无氧铜；超五类 ≤80m，六类 ≤100m；避免铜包铝(CCA)。
- **电压实测**：用数字万用表直流档测 RJ45 的 1-2 脚(正极)/3-6 脚(负极)压差，合格范围 **44V~57V**（af/at）；低于 44V 多为超长/线细/接触电阻大。
- **PoE 检测仪**：Fluke LinkIQ 或国产 PoE 测试仪可模拟 PD，直观看 Class(0-4) 识别与输出电压是否稳在 44-57V，并触发负载测试看交换机稳定性。万用表静态测量无法捕获 PD 检测阶段的 2~10V 脉冲。
- **环境**：弱电井湿度 ≤80%；避开变频器/大功率电机；网线与强电桥架平行段 ≤0.8m，否则用 STP Cat6 屏蔽线并单端接地。
- **散热**：满载 15 分钟后外壳测温 ≤54℃ 为正常；风扇负载达 60% 应线性提速，无间歇停转/啸叫。

---

## 七、72 小时可靠性验证（关键点位上线前）

接入 8 台 IPC，统一开启 H.265+ 智能分析 + 音频，每 2 小时 iPerf3 打 60s TCP 吞吐：平均速率 ≥935Mbps、RTSP 中断次数=0、CPU 峰值 ≤65%；导出日志筛 `poepowerfail` / `thermal-shutdown`，连续 72 小时零告警方可认定系统级可靠。

# PCB 布局规则索引（定位用，不是规则正文）

> 由 `tools/validate_skill.py` 从规则标题自动生成，不手改。用于按 ID/前缀定位分册与 P0 速查；不代替规则正文。判定前必须回读对应分册规则卡的 `适用/规则/边界/验证`。
> 规则分册均在 `references/rules/`；每条规则的等级与全文以分册为准。

## 分册索引

| 前缀 | 分册 | 规则数 | 等级分布 | 本册 ID |
|---|---|---:|---|---|
| ANA | analog-mixed-signal.md | 10 | P0 0 / P1 10 / P2 0 | 01–10 |
| DFA | assembly-testability.md | 6 | P0 1 / P1 5 / P2 0 | 01–06 |
| DFT | assembly-testability.md | 5 | P0 1 / P1 4 / P2 0 | 01–05 |
| CASE | cases-coaching.md | 8 | P0 0 / P1 8 / P2 0 | 01–08 |
| CKT | circuit-triggers.md | 11 | P0 3 / P1 8 / P2 0 | 01–11 |
| CLK | clocks-crystals.md | 10 | P0 0 / P1 9 / P2 1 | 01–10 |
| CUR | current-vias.md | 10 | P0 1 / P1 9 / P2 0 | 01–10 |
| PDN | decoupling-pdn.md | 10 | P0 0 / P1 9 / P2 1 | 01–10 |
| DFM | dfm-fabrication.md | 11 | P0 1 / P1 10 / P2 0 | 01–11 |
| PKG | footprints-packages.md | 9 | P0 4 / P1 5 / P2 0 | 01–09 |
| EMC | grounding-emc.md | 9 | P0 0 / P1 9 / P2 0 | 01–09 |
| HSI | highspeed-differential.md | 10 | P0 1 / P1 9 / P2 0 | 01–04, 06–07, 09–12 |
| EMC | io-esd-emi.md | 10 | P0 2 / P1 7 / P2 1 | 10–19 |
| MEC | mechanical-connectors.md | 11 | P0 4 / P1 6 / P2 1 | 01–11 |
| MYTH | myths-redteam.md | 11 | P0 1 / P1 10 / P2 0 | 01–11 |
| PLC | placement.md | 10 | P0 2 / P1 8 / P2 0 | 01–10 |
| PWR | power-converters.md | 11 | P0 2 / P1 9 / P2 0 | 01–11 |
| GEN | priority-conflicts.md | 10 | P0 4 / P1 6 / P2 0 | 01–10 |
| RF | rf-layout.md | 11 | P0 2 / P1 8 / P2 1 | 01–11 |
| RTG | routing-basics.md | 9 | P0 1 / P1 8 / P2 0 | 01–09 |
| ISO | safety-isolation.md | 10 | P0 3 / P1 7 / P2 0 | 01–10 |
| STK | stackup-return.md | 11 | P0 1 / P1 10 / P2 0 | 01–11 |
| THM | thermal-layout.md | 9 | P0 1 / P1 7 / P2 1 | 01–09 |
| VER | verification-review.md | 8 | P0 2 / P1 6 / P2 0 | 01–08 |

## P0 红线速查（仅标题；正文判定规则以分册为准）

- `DFA-01` 先冻结装配路线与能力，再定封装/孔盘/拼板/测试（assembly-testability.md）
- `DFT-01` DFT 前置：架构阶段定测试平台、覆盖目标与“缺陷—测试阶段”责任（assembly-testability.md）
- `CKT-01` 电源入口保护靠连接器：保险/TVS 在前，滤波与 IC 在后（circuit-triggers.md）
- `CKT-02` 载流按实际电流、铜厚与温升核算，不靠电流密度或熔断电流（circuit-triggers.md）
- `CKT-03` 反馈、电流采样与远端 Sense：Kelvin 取样点和回流落在布局上（circuit-triggers.md）
- `CUR-10` 不把走线/过孔当保险丝；熔断过的板按破坏性失效报废，不得修复回用（current-vias.md）
- `DFM-01` 板厂能力与规则未冻结，不得判“可制造”（dfm-fabrication.md）
- `PKG-01` 封装/焊盘先核一手资料，Pin 1/逐脚映射一致（footprints-packages.md）
- `PKG-03` 0.4 mm 级 QFN/QFP：pitch 是工艺门，先确认 SMT 能力再选（footprints-packages.md）
- `PKG-04` BGA/WLCSP 扇出由 pitch 定；盘中孔须填孔+盖帽/电镀盖帽或等效（footprints-packages.md）
- `PKG-05` E-Pad：先确认网络与是否必须焊，再谈钢网分格、热过孔与填塞（footprints-packages.md）
- `HSI-03` 高速/差分全程参考连续：P/N 同层同参考；禁跨分割；换层成对且对称回流（highspeed-differential.md）
- `EMC-17` 隔离栅/可接触金属的 ESD/Surge 边界：不得跨栅加 TVS/MOV/普通电容/缝合；两侧各自泄放；拼接电容须厂商+安规批准（io-esd-emi.md）
- `EMC-18` 市电/高压/危险能量端口的 Surge/EFT：多级保护能量协调+认证器件+失效模式；资质人员与认可实验室；不 DIY 高压（io-esd-emi.md）
- `MEC-01` 机械基准与结构约束先于布局（mechanical-connectors.md）
- `MEC-02` 安装孔、螺柱、螺钉头与工具空间设 keepout（mechanical-connectors.md）
- `MEC-04` 连接器靠边朝外，方向/开口/pin1/防呆对齐（mechanical-connectors.md）
- `MEC-09` 安全隔离与危险能量的结构间距由标准/合格人员给，AI 不自估（mechanical-connectors.md）
- `MYTH-07` “查一张 A/mm² 或 mil/A 表就能定线宽；电流密度是独立变量”（myths-redteam.md）
- `PLC-01` 先锚点、接口与功率流，再摆核心 IC（placement.md）
- `PLC-02` 外部接口的防护/滤波器件贴连接器，先于 PHY/后级（placement.md）
- `PWR-03` Boost 不得当 load switch；输入/输出两侧热回路与 Buck 不同（power-converters.md）
- `PWR-10` 入口保护分层并按器件曲线选型；热插拔/反接/浪涌/安规高风险必须升级（power-converters.md）
- `GEN-02` 无来源、无条件、无验证方式的断言不能当规则（priority-conflicts.md）
- `GEN-03` 硬对硬：先扩可行域，再改需求或停止；禁止折中（priority-conflicts.md）
- `GEN-04` 默认优先阶梯（安全/法规不可交易）（priority-conflicts.md）
- `GEN-10` 何时停止/升级；AI 不签核、不豁免、不称"已验证"（priority-conflicts.md）
- `RF-01` 没有天线/RF IC 参考设计与 keepout，不冻结 RF 布局（rf-layout.md）
- `RF-02` 天线净空覆盖所有层与结构件，并在最终外壳内验证（rf-layout.md）
- `RTG-08` 丝印、装配标注与极性"四统一"：装配后可见，装配图为准（routing-basics.md）
- `ISO-01` 安全间距与合规结论不由 AI 估算或放行（safety-isolation.md）
- `ISO-02` 隔离带必须全层成立；只允许认证桥接件跨带，器件下清空（safety-isolation.md）
- `ISO-03` 保护链完整：PE、保险丝与安全保护器件不得为 EMC/成本切断或旁路（safety-isolation.md）
- `STK-04` 高速/时钟/差分/源同步网络不得跨参考平面分割、长槽、空洞或平面边缘（stackup-return.md）
- `THM-03` 任何工况不得超器件绝对最大结温/温度；正常最坏工况还要留降额裕量，OTP 不是设计工作点（thermal-layout.md）
- `VER-01` 没有量化判据与证据等级，不得写“已验证”（verification-review.md）
- `VER-03` DRC/ERC/仿真不是签核：必须列出“工具没证明什么”（verification-review.md）

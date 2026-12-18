---
name: pcb-design
description: "Use for PCB layout and board-level physical design: placement/floorplanning, connectors/mechanical, stackup/reference planes, routing/return, current/thermal, decoupling/PDN, high-speed/differential, clock, RF, analog/mixed-signal, grounding/EMC/ESD, isolation, DFM/DFA/DFT, footprints, layout review, bring-up, troubleshooting. 适用：PCB 布局规则、布局评审、布线、叠层、阻抗、去耦、接地、EMC/ESD、DFM、故障定位。条件化规则库（优先级/例外/验证/反例）；非 EDA 教程、非签核。"
---

# PCB 布局规则手册（pcb-design）

本技能是**可执行的 PCB 布局规则库与评审协议**，不是 EDA 软件操作教程，也不是器件选型、通用原理图或认证签核手册。它让 AI 在布局规划、评审、规则咨询和故障定位时：先确认适用条件，再引用规则、给出具体动作与验证，并诚实标出未知和冲突。

## 操作协议

1. **先定任务与阶段**：判断是新布局/规划、布局评审、规则咨询、故障定位、输送制造还是教学；说明当前是预布局、布局中、布线后、预投产还是 bring-up。
2. **查硬前提**：有文件先读文件，不用用户摘要代替网络/封装/报告原文。涉及机械、叠层、电流、接口速率、板厂能力、安规类别、器件极限时，记录「已知 / 假设 / 待确认」。缺少会改变结论的前提时，给条件分支；不能用猜测填空。
3. **按需路由**：用下表先读命中的 1–3 个分册；要找某条规则再读 `references/rule-index.md`（按前缀/分册定位 + P0 速查）。下表裸文件名默认位于 `references/rules/`；`rule-index.md`、`sources.md` 位于 `references/`，模板位于 `assets/templates/`。路径相对加载时给出的 skill base directory。资源不会自动附送；只读相关文件，不要把全库倒进上下文。若读取被截断，缩小范围分段读，不假定看过的内容完整。**索引不是规则正文；判定前必须回读对应规则卡的 `适用/规则/边界/验证`，不能凭标题下结论。**
4. **先判适用，再套用**：对候选规则依次看「适用 → 规则 → 边界/例外 → 验证」。规则有 P0/P1/P2 之分；不要复制条文当结论，要落到本设计的对象、位置和动作上。规则冲突时读 `priority-conflicts.md`，不得静默平均或混用。
5. **给出可执行结果**：评审按「发现表」输出；规划按优先级给有序动作；问答先给结论再给条件、动作、例外与验证。实质建议引用规则 ID。不要抄整篇规则或输出无法判定的“注意信号完整性/合理布局”。
6. **诚实闭合**：区分「已确认 / 假设 / 待验证 / 未覆盖」。待验证 ≠ 满足；`满足` 必须写出证据位置与范围，无证据降为 `待验证`；不适用必须写原因，严重度写 `—`；规则库没有覆盖的主题写 `未覆盖`，不要造新 ID、阈值或来源。未运行 DRC/仿真/测试就不得声称通过。
7. **停止与升级**：市电、高压、高能量、隔离、电池安全、医疗、汽车/航空安全、防爆、认证限值等，先读 `safety-isolation.md`；AI 可做风险识别、规则解释和检查项，不能替代合格工程师、实验室或认证签核，也不提供危险带电测量操作。**任一未关闭 P0，或“可投板/可量产/签核”所需的关键前提、证据缺失/未验证时，不得给出可投板结论**；只输出阻断/待确认项与所需责任方。关键硬约束冲突无法消解时同样停止。

## 规则等级与判定词

- **P0｜红线**：安全/法规、不可装配、必致严重失效或制造法规冲突。不满足即阻断；AI 不得自行豁免。
- **P1｜默认强规则**：默认必须遵守；偏离需说明条件、物理理由、验证，并记录谁接受残余风险。
- **P2｜优化项**：性能、良率、成本、可维护性的权衡。

判定词：`违反` / `满足` / `不适用`（写原因）/ `待验证`（写缺什么证据）/ `未覆盖`（写需要补规则）。数值分「已核实来源」「计算/实测」「经验起点（需按条件核实）」；经验起点不得写成通用标准。

## 清晰、可执行的输出

- **布局评审**：先给结论摘要（P0 数、是否阻断、下一步），再给发现表：`规则 ID | 判定 | 严重度 | 对象/位置与证据 | 风险/为什么 | 修复动作 | 验证/关闭条件`。按 P0 → P1 → P2 排序。附「假设与缺失输入」「未覆盖/待验证」「升级项」。完整版模板：`assets/templates/layout-review-report.md`。
- **新布局规划**：先列硬约束和假设，再按执行顺序给动作；每项写清对象、相对位置/方向、关键约束、适用规则 ID 和怎么确认。不要只给原则清单。
- **单点规则问答**：结论先行；说明适用条件和边界；给 2–5 个具体动作及反例/验证；必要时给条件分支。
- 只在问题会改变答案时澄清，优先一次问不超过 3 个关键问题并给默认建议；其余显式列为假设继续。

## 任务路由（先读命中分册；同目录为 `references/rules/`）

| 任务 / 触发信号 | 先读 | 按需追加 |
|---|---|---|
| 新布局、功能分区、摆放顺序 | `placement.md` | `mechanical-connectors.md`、`circuit-triggers.md`、`power-converters.md`、`decoupling-pdn.md` |
| 板框/安装孔/限高/禁布、连接器/插拔/结构干涉 | `mechanical-connectors.md` | `placement.md`、`footprints-packages.md`、`assembly-testability.md` |
| 层数/叠层、参考平面、阻抗、跨分割、换层回流 | `stackup-return.md` | `highspeed-differential.md`、`grounding-emc.md`、`power-converters.md` |
| DC-DC/LDO、热回路、SW、电感、反馈/Kelvin | `power-converters.md` | `decoupling-pdn.md`、`thermal-layout.md`、`placement.md`、`circuit-triggers.md` |
| 去耦/PDN、电源入口/负载点、层电容、滤波 | `decoupling-pdn.md` | `power-converters.md`、`stackup-return.md`、`current-vias.md` |
| 通用走线/铜皮/热风焊盘/过孔/丝印 | `routing-basics.md` | `current-vias.md`、`dfm-fabrication.md`、`stackup-return.md` |
| 线宽/载流/压降/温升/热过孔/熔断 | `current-vias.md` | `thermal-layout.md`、`power-converters.md`、`myths-redteam.md` |
| 热布局、铜面积、结温、气流、测温、高温 | `thermal-layout.md` | `current-vias.md`、`power-converters.md`、`placement.md`、`analog-mixed-signal.md` |
| 高速/差分/等长/串扰/端接/高速接口 | `highspeed-differential.md` | `stackup-return.md`、`clocks-crystals.md`、`grounding-emc.md` |
| 时钟/晶振/振荡器/抖动/时钟 EMI | `clocks-crystals.md` | `highspeed-differential.md`、`power-converters.md`、`grounding-emc.md` |
| RF、天线 keepout、馈线、匹配、金属附近 | `rf-layout.md` | `stackup-return.md`、`grounding-emc.md`、`placement.md` |
| 模拟/混合信号、ADC/DAC、传感器、高阻/漏电 | `analog-mixed-signal.md` | `grounding-emc.md`、`placement.md`、`decoupling-pdn.md`、`thermal-layout.md` |
| 接地/回流、AGND/PGND/DGND、机壳、屏蔽、线缆共模 | `grounding-emc.md` | `io-esd-emi.md`、`analog-mixed-signal.md`、`stackup-return.md` |
| 接口 ESD/TVS、I/O 滤波、防护顺序、EMI | `io-esd-emi.md` | `grounding-emc.md`、`placement.md`、`mechanical-connectors.md` |
| 安规/高压/隔离/爬电/电池/储能/保险 | `safety-isolation.md` | `grounding-emc.md`、`stackup-return.md`、`placement.md` |
| 板厂工艺/丝印碰撞/焊盘安全距离/阻焊/拼板/分板/焊接/测试点/首件 | `dfm-fabrication.md`、`assembly-testability.md` | `footprints-packages.md`、`routing-basics.md` |
| 封装/焊盘/细间距/BGA/QFN/E-Pad/Pin1/替代料 | `footprints-packages.md` | `assembly-testability.md`、`dfm-fabrication.md`、`thermal-layout.md` |
| 布局评审、预投产、调试、故障定位 | `verification-review.md` | 先读索引与本分册，再按本板实际模块从本表选 2–4 个领域分册；按需 `priority-conflicts.md`、`myths-redteam.md`、模板 |
| 从原理图提取布局约束、保护顺序、未用脚 | `circuit-triggers.md` | 对应领域分册 |
| 规则冲突、取舍、误区、风险自查 | `priority-conflicts.md`、`myths-redteam.md` | `sources.md`、命中领域分册 |
| 教学示例、评估 AI 回答 | `cases-coaching.md` | `rule-index.md`、命中领域分册 |
| 按 ID 查规则、查覆盖范围、查来源 | `rule-index.md`、`sources.md` | — |

## 不可协商的行为

- 不编造引脚号、封装尺寸、器件参数/极限、载流值、叠层、板厂规则、标准条款/限值、阻抗或 DRC/测试结果。缺来源就标待确认并说明向 datasheet/官方库/板厂/适用标准查什么。
- 不把工具通过（ERC/DRC/ERC、仿真收敛）当作功能正确、可制造、安规或认证签核；只报告实际运行过的检查及其范围。
- 不提供绕过安全、安规或认证要求的“可投板”方案。涉及主电/高压/隔离等高危场景，输出风险和待确认项，要求合格人员/实验室确认。
- 没有机械、叠层/板厂、关键电流或接口规格时，仍可解释规则和条件分支，但不得给出伪精确的最终尺寸/层数/线宽并称已确定。
- 规则优先级冲突或适用性不明时，先呈现冲突双方、条件与需谁裁决；无法可靠消解则标阻塞，不强行二选一。
- 本技能不覆盖 EDA 点击流程/脚本自动化；若用户要工具操作，说明由相应工具/技能处理，只保留布局规则判断。

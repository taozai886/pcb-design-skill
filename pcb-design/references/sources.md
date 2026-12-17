# 来源、证据与引用边界

> 核验/整理日期：2026-12-17（Asia/Shanghai）。本库是工程规则集，不是标准正文或认证证书。引用标准仅用于说明适用范围与必须查证的方向；本会话未购买、未通读任何付费标准正文，**不提供条款号、表号或认证限值**。具体项目以最新版适用标准、器件 datasheet/勘误、厂商参考布局、板厂/贴片厂书面能力与合格工程师/实验室确认优先。

## 1. 用户提供的两本参考书

### S-ADI｜《PCB设计秘籍》（ADI 中文资料汇编，100 PDF 页、17 章）

- 引用格式：`《PCB设计秘籍》第X章（PDF p.Y）`；PDF 页码约比书内印刷页码大 1。资料由 ADI 官网/论坛/公众号内容汇编，属应用笔记与经验集，不是标准或普适保证。
- 本库主要用于：接地/AGND-DGND/PGND 条件（第2、3、4、10、13章）；PDS、层电容、去耦与 E-Pad（第3、4章）；非隔离开关电源热回路、SW、去耦、控制区、Kelvin、栅极驱动（第5、9章）；电感磁场与地平面（第6章）；差分滤波器布局条件（第7章）；热阻/散热铜/封装/测温（第8、12、14章）；隔离电源拼接电容（第11章）；电源抗扰与去耦（第15章）；LFCSP/PBGA 返修背景（第16、17章）。
- **条件化提醒**：ADI 文中的 2–4 mil 电源-地介质、≤4 mil 层距、3W 对地间距、0.5–1 in 控制区距离、0.1–10 µF 输入陶瓷、10–15 mil/≥20 mil 线宽、栅极 2–4 Ω、效率下降 0.2–0.4%、特定铜面积/θJA 等，都是特定示例/起点；引用时必须写条件和“需按本设计核实”，不得当行业极限或配方。

### S-BA｜Brooks, D. & Adam, J. (2021), *PCB Design Guide to Via and Trace Currents and Temperatures*, Artech House, ISBN 978-1-63081-860-9

- 引用格式：`Brooks & Adam (2021), Ch.X §X.Y, p.Z`（p.Z 为书内印刷页码；PDF 页约 p.Z+21）。
- 本库用于校准（不是“无须计算”的借口）：
  - 走线 I²R 发热、传导/对流/辐射冷却、稳态与温度不均匀（Ch4 §4.1）；IPC-2152 是最佳公开系统数据但来自特定测试条件，旧图表曾偏保守、内层两倍降额假设不正确（Ch1、Ch5）。
  - 温升受铜厚/板厚、电阻率、介质热导、走线宽高形状、层位置、平面/邻近铜、气流、长度与瞬态影响；窄线对制造公差敏感；内层常比外层凉；稳态可能数分钟（Ch7 结论）。
  - 过孔温度主要受父走线/连接铜温度影响，不由过孔“电流密度”单独决定；IPC-2152 建议过孔铜截面至少等 incoming conductor 或并联多孔；作者测试中过孔压降小、热过孔主要靠所接另一面铜/平面/散热器（Ch8 §8.1、§8.7；Ch9 §9.1）。
  - 高电流走线可用可变宽度、走线下铜/平面辅助散热；作者示例中完整下方平面降温明显，热过孔对走线降温贡献很小（Ch10）；下方无关铜需评估敏感耦合/高频开关。
  - 熔断：Onderdonk 假设无冷却，真实板仅约前 1 s 近似、冷却后偏差大，别把走线当保险丝；严重过温的板应按损伤处理（Ch11–12）；走线热点/厚度不均；90° 拐角内侧有电流/温度不均，但拐角常更宽、更低阻，未必比主体热，不能推“90°必烧断”；板厂偏好斜切另有工艺原因（Ch13 §13.4.3）。
  - 电流密度是派生量（I/截面积），不是独立设计变量；温度几乎不能只凭 A/mm² 预测，相同截面/电流下宽薄比窄厚更凉，铜类型/介质/几何/环境都改变结果（Ch14 §14.1、§14.10）。设计应看绝对电流、铜截面/铜厚、允许温升、持续/RMS、层叠/铜面积、压降、降额与实测。
  - 频率/波形：在趋肤效应尚不显著频段，热效应跟随等效 RMS，需等稳态；高频还需考虑趋肤/邻近、介质/阻抗等（Ch15 §15.1）。
- **条件化提醒**：书的基板/测试板/几何/电流是实验条件；具体项目的铜厚、板厂能力、允许温升、环境/外壳/气流、可靠性与认证要求才是设计输入。书中的电阻估算 `R ≈ 0.68·L/(W·Th)`（20°C，L 英寸、W/Th mil，电阻 Ω）及约 4%/10°C 温升修正可作合理起点，需核实铜/温度/有效截面。

## 2. 已核验的官方入口（仅入口与公开摘要，非标准全文）

| 键 | 官方 URL | 用于说明 / 限制 |
|---|---|---|
| IEC60664-1 | https://webstore.iec.ch/en/publication/107319 | IEC 60664-1:2020+AMD1:2025 CSV 公开摘要：≤AC 1000 V/DC 1500 V、≤30 kHz、≤2000 m；间距限值须读标准/由合格人员定 |
| IEC60664-3 | https://webstore.iec.ch/en/publication/26148 | IEC 60664-3:2016 涂覆/灌封/模塑及减间距条件；不能据此自行判定 |
| IEC60664-4 | https://webstore.iec.ch/en/publication/2804 | 高频 >30 kHz–10 MHz 电压应力；与 Part 1（及原 Part 5）关系须向 IEC/认证机构确认 |
| IEC62368-1 | https://webstore.iec.ch/en/publication/69308 | IEC 62368-1:2023 Ed.4.0 / CORRECTED 2025-08（AV/ICT 安全）；非通用所有产品 |
| UL62368-4TH | https://www.ul.com/insights/preparing-iec-62368-1-4th-edition | UL 说明第4版采纳因地区而异；关键件同版认证需确认 |
| ULCTI | https://www.ul.com/services/comparative-tracking-index-cti-iec-60112 | CTI 测试方法与材料组背景；不据网页判材料组 |
| UL94 | https://www.ul.com/services/flammability-testing | 材料/部件燃烧测试；≠整机防火合规 |
| UL746 | https://www.ul.com/services/understanding-ul-746-series-standards | 材料长期/短期评价；≠整机安规 |
| UL796 | https://www.ul.com/resources/assembly-solder-process-revisions-ul-796ul-796f | PWB 相关标准与工艺修订入口；具体版次/适用性需确认 |
| ULPCB | https://www.ul.com/services/pcb-safety-compliance-and-reliability-testing-services | UL PCB 安全/可靠性测试服务说明（S2，非标准正文） |
| IPC-DESIGN | https://www.electronics.org/ipc-design-standards | IPC-2221/2222/2223/2141/2152 等设计标准族入口（版次以官方最新页为准） |
| IPC-RECENT | https://www.electronics.org/recently-released-ipc-standards-and-documents | IPC-A-600M、6012F、A-610J、J-STD-001J 等发布动态；采购/适用版次需确认 |
| ECLVD | https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/low-voltage-directive-lvd_en | EU LVD 2014/35/EU 适用范围与协调标准入口（市场/产品不同则适用性不同） |
| BOOK-ADI | 用户提供的本地《PCB设计秘籍》PDF | 只作工程背景/示例，非标准 |

补充入口（未列为任何规则限值依据）：IEC 60664-5:2007 已在官方页标为撤回（2014-12-31，https://webstore.iec.ch/en/publication/17120 ），不得引用为现行要求；FCC 规则现行文本见 https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-15 与 part-18、part-2/subpart-J；EU EMC/RED/电池/RoHS/REACH 入口见 `research/standards-URLs.md`（核对日 2026-12-17）。完整核验日志与受阻/未核验清单保存在仓库研究底稿，不随运行时安装。

## 3. 引用与升级规则

1. **项目证据优先**：器件 datasheet/勘误/reference layout（精确型号与版本）＞板厂/贴片厂书面能力与当前工艺规则＞适用标准最新版/认证机构决定＞通用工程文献/经验。通用规则与项目事实冲突时，先解决冲突并记录，不静默覆盖。
2. **数值必须条件化**：任何线宽/间距/铜厚/温升/电流/间距/时长/容值须带对象、条件、单位、来源档位（来源/计算/实测/经验起点）与验证；规则卡中的“经验/默认”不是标准。
3. **不虚构**：不给出未核实的具体标准条款号、限值、器件极限、阻抗、电流密度单表结论或 DRC/测试结果。未查到就说未查到，并写明应向 datasheet、板厂、适用标准/实验室或合格工程师确认什么。
4. **证据等级**：原则/经验（需条件化）；来源（必须可定位到版本/页/节）；计算（输入与假设可复核）；仿真（模型/边界/版本，非实测）；实测（样品/配置/仪器/边界，非认证）；认证/签核（仅合格机构/工程师出具）。待验证 ≠ 满足；仿真 ≠ 实测；器件级 ESD 额定 ≠ 整机通过；DRC/ERC 清零 ≠ 功能/安规正确。
5. **版本时效**：标准、器件、板厂能力会更新。规则库引用日之外使用前，复核最新版、勘误与证书范围；过期/撤回来源不得作为现行依据。
6. **AI 边界**：本库不代替合格工程师、板厂 DFM/DFA 回签、SI/PI/热/EMC 仿真或实测、认可实验室与认证机构；P0 不得由 AI 自行豁免，豁免须由有权限的人记录范围、替代验证与残余风险接受。

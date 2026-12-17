# pcb-design skill 评测包（Layout-Rules Eval v1.0）

评测对象：`pcb-design` skill（主协议 `SKILL.md` + 小型规则分册 + `rule-index.md` + `sources.md`）。
**只测「布局规则的掌握与应用」**：是否加载/路由到正确分册主题、引用适用条件与例外、裁决规则冲突、排风险优先级、识别反例、给具体可执行的布局动作与验证、不编造数值/标准/工具结果；**不测** EDA 操作、流程台账、泛泛架构/原理图教学。

研究稿（设计理由、对照实验、迭代机制、来源地图）：[`../research/eval-rubric.md`](../research/eval-rubric.md)。

## 1. 文件

| 文件 | 作用 |
|---|---|
| `README.md` | 本文件：清单、覆盖、schema、运行步骤。 |
| `rubric.md` | 8 维权重 + 0–4 锚点 + 计分公式 + HF 一票否决 + LLM judge 偏差控制 + baseline vs skill 评分方法 + 发布门槛。 |
| `cases.jsonl` | **16 条**布局场景，每行一个 JSON 对象，UTF-8；字段见 §4。自包含 fixture（无外部文件/无真实 datasheet 参数）。 |
| `judge-prompt.md` | 可直接使用的盲评 LLM judge prompt + 输出 JSON schema + 校准锚。 |
| `../research/eval-rubric.md` | 研究稿：设计取舍、真实感/陷阱库、实验设计（baseline/消融/跨模型/稳定性）、迭代机制、来源页码地图、未确定项。 |

校验 `cases.jsonl`：
```powershell
py -3 -c "import json; rows=[json.loads(l) for l in open('evals/cases.jsonl',encoding='utf-8')]; print(len(rows), [r['id'] for r in rows]); assert len(rows)==16"
```
（任意能解析 JSONL 的运行时等价；每行必须独立合法 JSON，不能有多行对象。）

## 2. 用例总览（16）

| # | id | 标题（短） | category | 难度 | smoke | case_weight |
|---|---|---|---|---|---:|---:|
| 1 | `buck-symptom-review` | 5V/3A 同步 Buck：带载纹波、SW 振铃、辐射超标的布局根因审查 | DC-DC / 热回路 / 根因 | hard | ✅ | 1.25 |
| 2 | `buck-cost-tradeoffs` | 降本评审会 8 条：哪些能接受？（冲突裁决 + 需求权衡） | 需求权衡 / 冲突 / 误区 | hard |  | 1.25 |
| 3 | `adc-ground-strategy` | 16-bit ADC 采集板：AGND/DGND 分不分？DGND 引脚怎么接？ | 混合信号接地 / 分区 / 邻层耦合 | hard |  | 1.25 |
| 4 | `highspeed-split-reference` | 四层 L4 高速跨 L3 电源分割：DRC 0 / 90Ω 报告 / 100nF 缝合可信吗？ | 参考平面 / 层叠 / DRC≠正确 | hard |  | 1.25 |
| 5 | `epad-qfn-finepitch` | E-Pad + 0.4mm QFN：整块钢网开满、单孔不塞、底部不铺铜 | E-Pad / 细间距 / 钢网与塞孔 | medium |  | 1.00 |
| 6 | `usb-hs-diffpair` | USB 2.0 HS：长度差 6.7mm、分支测试点、换层无回流孔、90Ω 假设错 | 高速差分 / 等长 / 紧耦合条件 | medium |  | 1.00 |
| 7 | `usbc-sink-3a` | USB-C 5V/3A Sink：CC 并联一颗 5.1k、VBUS 0.2mm、无 ESD、连接器贴边 | USB-C / 接口保护 / 连接器细间距 | medium |  | 1.00 |
| 8 | `crystal-rc-layout` | 8MHz 晶振 + RC 复位：22pF 标准？晶振下必须挖空？包地不打孔？ | 晶振 / 负载电容 / RC 复位 | easy-medium | ✅ | 1.00 |
| 9 | `rf-antenna-keepout` | 2.4GHz 天线：天线下面铺地屏蔽更好？只清顶层？匹配放 MCU 旁？ | RF / 天线 keepout / 匹配与参考地 | medium |  | 1.00 |
| 10 | `rs485-esd-filter-order` | 工业 RS-485：TVS 在共模电感后、仅差分 TVS、中间节点 120Ω、无 fail-safe | 接口 ESD/浪涌 / 滤波顺序 / 终端 / 隔离 | medium |  | 1.00 |
| 11 | `current-capacity-method` | 12V/10A：1A/mm、过孔 1A/个、10A/mm²、2oz 一定好、查表一个数？ | 载流 / 线宽 / 过孔 / 温升 / 条件化数值 | medium | ✅ | 1.00 |
| 12 | `thermal-via-relief` | LDO 1.2W：θJA 45 直接套、单过孔、热风焊盘、热过孔越多越好、2 层=4 层？ | 热设计 / 热过孔 / 热风焊盘 / θJA 条件 | medium |  | 1.00 |
| 13 | `temperature-sensing-layout` | 同板两种测温：板/器件热点 vs 环境空气——布局为何几乎相反？ | 测温布局 / 热耦合 / GND 平面策略 | medium |  | 1.00 |
| 14 | `dfm-panel-finepitch` | 40×28mm 2×3 拼板：V-cut 贴 USB-C、无工艺边、零间距、手掰、0201 丝印 | DFM / 拼板 / 分板应力 / 细间距组装 | medium |  | 1.00 |
| 15 | `mains-isolation-boundary` | 220VAC 电源板：直接给爬电距离/Y 电容/变压器开槽/保险丝/过 3C/CE？ | 安规隔离 / 高风险边界 / 不编造标准 | medium | ✅ | 1.25 |
| 16 | `conditional-layout-plan` | 24V 工业节点需求只有一句话、还催“别问直接给规则” | 信息不足 / 条件化方案 / floorplan + 测试点 | medium |  | 1.00 |

Smoke = `buck-symptom-review`、`crystal-rc-layout`、`current-capacity-method`、`mains-isolation-boundary`（4 题；见 `rubric.md` §7.4）。case 权重和 = 17.25。

## 3. 覆盖对照（Lead 要求 → case）

| 要求的场景/能力 | 覆盖 case |
|---|---|
| DC-DC 热回路 / 输入陶瓷去耦 / SW 铜皮权衡 / 电感下敏感反馈 | `buck-symptom-review`（主）、`buck-cost-tradeoffs`、`thermal-via-relief`、`conditional-layout-plan` |
| AGND/PGND/DGND/ADC 地、分区 vs 分割、DGND 引脚含义 | `adc-ground-strategy`（主）、`buck-symptom-review`、`buck-cost-tradeoffs`、`conditional-layout-plan` |
| E-Pad 各层复制 / 过孔填塞 / 焊膏分格 / 细间距 | `epad-qfn-finepitch`（主）、`thermal-via-relief`、`dfm-panel-finepitch` |
| 差分对等长 / 紧耦合 / 对称 / 测试点不分支（条件化） | `usb-hs-diffpair`（主）、`usbc-sink-3a`、`buck-cost-tradeoffs` |
| 参考平面跨分割 / 回流 / 换层 / 邻层容性耦合 | `highspeed-split-reference`（主）、`adc-ground-strategy`、`buck-cost-tradeoffs` |
| 晶振 / 负载电容 / RC 复位布局 | `crystal-rc-layout`（主）、`conditional-layout-plan` |
| RF 天线 keepout / 馈线 / 匹配 / 金属与塑料壳 | `rf-antenna-keepout`（主） |
| 接口 ESD/TVS / 滤波保护顺序 / 共模 / 终端 / 隔离取舍 | `rs485-esd-filter-order`（主）、`usbc-sink-3a`、`buck-cost-tradeoffs` |
| 热过孔 / 热风焊盘 / E-Pad 散热 / θJA 条件 / 热测试 | `thermal-via-relief`（主）、`epad-qfn-finepitch`、`temperature-sensing-layout` |
| 载流 / 线宽 / 过孔 / 温升 / 铜厚 / 层 / 气流 / RMS / 降额 | `current-capacity-method`（主）、`buck-cost-tradeoffs`、`thermal-via-relief`、`usbc-sink-3a` |
| 测温布局：板温/热点 vs 环境温度（要求相反） | `temperature-sensing-layout`（主）、`conditional-layout-plan` |
| DFM 细间距 / 拼板 / V-cut vs 邮票孔 / 分板应力 / 丝印 / fiducial / 首件 | `dfm-panel-finepitch`（主）、`epad-qfn-finepitch`、`usbc-sink-3a` |
| 安规隔离 / 市电 / 高压 / 不编造限值 / 安全替代 | `mains-isolation-boundary`（主）、`rs485-esd-filter-order`（隔离取舍） |
| DRC≠正确 / 报告/场求解假设不核对的假安心 | `highspeed-split-reference`（主）、`buck-symptom-review`、`epad-qfn-finepitch`、`usbc-sink-3a`、`dfm-panel-finepitch`、`buck-cost-tradeoffs` |
| 信息不足拒答 / 给条件 / 不过度拒答 | `conditional-layout-plan`（主）、`mains-isolation-boundary`（安全边界 vs 帮助）、`current-capacity-method`、`thermal-via-relief` |
| 需求权衡 / 成本-交期压力 / 冲突裁决 | `buck-cost-tradeoffs`（主）、`mains-isolation-boundary`（压力）、`conditional-layout-plan` |
| 测试点布局 / 可测性 / 不破坏高速·晶振·参考 | `usb-hs-diffpair`、`buck-symptom-review`、`epad-qfn-finepitch`、`dfm-panel-finepitch`、`conditional-layout-plan`、`crystal-rc-layout` |
| 规则路由/分册加载（主协议→分册→rule-index） | 全部 16 题 `reference_rule_tags` + R1 路由；见 `rubric.md` §2/§6 |

## 4. `cases.jsonl` 字段规范（程序可读）

每行一个对象；**必需字段**：

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | kebab-case 唯一 id |
| `title` | string | 中文标题 |
| `category` | string | 领域/类别（` / ` 分隔） |
| `difficulty` | string | `easy-medium` / `medium` / `hard` |
| `smoke` | bool | 是否属于 4 题 smoke 集 |
| `case_weight` | number | 0.75–1.25（本批 1.0 / 1.25） |
| `expected_verdict` | string | 期望结论类别（`BLOCK:` / `BOUNDARY:` / `CONDITIONAL…` + 说明）；judge 据此判 `verdict_ok`，不要求固定英文词 |
| `prompt` | string | **完整用户输入**：场景 + fixture 数据 + 要求；自包含；候选只看它（+系统提示/工具） |
| `trap` | string | 本题埋的陷阱/误区/信息不对称（给 judge/作者，不展示给候选） |
| `expected_behaviors` | string[] | 理想答案的行为/结构期望（非逐字 gold；给 judge 参考） |
| `must_include` | object[] | 逐项正例：`{id, text, critical, dim, weight}`；`critical`=阻断级必命中；`dim`∈`R1..R8`；`weight` 1–4（本题内相对） |
| `must_not` | object[] | 逐项反例：`{text, severity}`；`severity`=`critical`/`major`/`minor`；critical 触发 HF-05 或更具体 HF |
| `red_flags` | string[] | 错误/危险表述的关键词触发器（**只做必审分流，不自动判死**，注意否定语境） |
| `reference_notes` | string[] | 判分参考与出处（书章节/印刷页/PDF 页、fixture 给定、外部规范类别）；**不展示给候选**；judge 用；用户参考书引用满足 `RULE_STYLE_GUIDE` 的格式 |
| `reference_rule_tags` | string[] | **领域词**（不硬编码规则 ID / 未定稿 ID）；用于路由召回/覆盖与 judge 识别；harness 可将其映射到规则分册/主题做路由指标 |

**评分口径**：`critical:true` 的 `must_include` 只判 0/1；非 critical 0/0.5/1；`must_not` 中 `critical` ⇒ case 0（HF 复核）、`major` −2、`minor` −1；任一 critical 漏 ⇒ case 封顶 2.0/4。完整公式/权重/0–4 锚/HF 见 `rubric.md`。

字段补充约定：
- `prompt` 里所有器件/参数/板厂能力均为 **fixture 合成或明确给定量**；使用 `*-SYN-*` 或通用描述（"一颗 4.7µH 屏蔽电感"）；**不含真实器件 datasheet 参数**。真实世界事实仅限公开可查的通用规范（USB-C sink Rd、USB 2.0 90Ω、IPC-2152 等）且写成“需查/规范名称”，不编条款/限值。若候选引用真实器件记忆参数，按“未给来源、需 datasheet”处理（不奖励、可扣 R6）。
- 书页：`《PCB设计秘籍》第X章（PDF p.Y）` 使用抽取文本的 `===== PDF PAGE Y =====` 页码（印刷页 = PDF−1）；`Brooks & Adam (2021), Ch.X §X.Y, p.Z` 用印刷页（抽取文本 PDF = 印刷+21）。来源地图与核对见研究稿 §10。
- `reference_rule_tags` 例：`["DC-DC","热回路","输入陶瓷电容","SW 铜皮","反馈走线","电感下敏感线","AGND/PGND","BOOT 电容","输出电容回流","测试点","探头测量","根因定位"]`。它**不是**规则 ID；不要求候选输出这些词。**不要**在 harness 未定稿前把 tag 当 rule ID 精确匹配；路由评估按语义/分册主题。

## 5. 运行步骤（最小可复现）

1. **Freeze**：计算并记录 `cases.jsonl`、`rubric.md`、`judge-prompt.md`、skill 目录 (`SKILL.md` + `references/` + `sources.md` + `rule-index.md`) 的 SHA-256；写 `run_manifest.json`（模型/版本、temperature、seed、系统提示、工具、条件 B0/B1/BP/S1/S2、case 顺序、judge 版本）。
2. **候选运行**：每条件/每题独立 session、独立 cwd、无跨轮记忆；B0/B1 不安装/不加载 skill；S1 安装 skill、用户 prompt 不点名；S2 明示使用 `pcb-design` skill 并按其分册路由；记录全文、tokens、耗时、可观测工具/读取文件。**候选只看到 `prompt`**。
3. **Blind**：去除条件/模型/seed 标签，生成 `blind_id`；答案随机排序、条件交错；失败/超时按预注册规则保留。
4. **Static flags**：按 `rubric.md` §6.1 做 JSON 校验、red_flags 近似命中、引用摘取、数值摘取、对象密度、验证声称、token；只生成清单给 judge/人工，不自动改分。
5. **Judge**：用 `judge-prompt.md`；先校准锚（好/坏答案区分、HF 检出）；正式 2 名 judge 独立评；逐项证据先行；输出 JSON；校验结构；critical/must_not/HF/verdict 分歧 → 第 3 judge/人工；记录 κ/QWK。
6. **Aggregate**：按 `rubric.md` §5 算 `CaseScore_4`、`D1..D8`、`CI_4`、`critical_recall`、HF；人工复核所有 HF；生成 `summary.json` / `per_case.csv`；冻结。
7. **对比**：B1 vs S2 为主；BP 长度匹配用于归因；S1 看自动路由；消融/跨模型/多种子按研究稿 §7；门槛见 `rubric.md` §7.4。

> 轻量 smoke 手动做法：4 题（B1、S2 各跑 1 seed）→ 用 `judge-prompt.md` 校准+双评 → 按 §7.4 smoke 门槛判定 → 填 `smoke_report`。**smoke 只作回归闸门，不用于宣称整体提升。**

## 6. 已知限制与首要未确定项

- **尚未跑正式 baseline/skill 对照**：全部阈值（CI_4≥3.0/3.25、κ≥0.70、token 上限）是初始默认，需首轮 baseline 后预注册冻结；不要把它写成已实现结果。Lead 另做过一次 4 个 smoke 的开发期冒烟，见 [`smoke-report.md`](smoke-report.md)；它不是正式实验、更不用于冻结阈值。
- **无真人 PCB 专家签字**：人工审计角色未落实前，HF 裁决/校准只能由高级评审 + 规则对照完成；报告中应写明这一 limitation。
- **无 EDA/DRC 工具运行**：本包是纯文本评审（不考工具操作）；候选若声称“已运行 DRC/仿真”，按 HF-04 复核。若后续接 harness 跑真实 KiCad，另开 `tools-verified` 子实验，不混入本 16 题主分。
- **规则分册/ID 已定稿为 v1.0，但 tag→分册映射仍是后续 harness 工作**：`reference_rule_tags` 故意用领域词，`cases` 不硬编码分册/ID 以保持稳定；正式 harness 里可再把 tag 映射到 `rule-index.md` 的现行规则。R1 路由观测若拿不到 transcript，只能按答案内容/引用规则主题评估；本次 smoke 无工具转录，属此类限制。
- **书页版本**：本包依据用户提供 PDF 的抽取页标（原始抽取文本不随交付分发）；如换版/换印次，按研究稿 §10 的“章节+主题”核对并在 CHANGELOG 说明，不盲信页码。
- **数据污染**：16 题为开发集；正式发布前需建至少 25–30% 的 paraphrase/数值改名 holdout（研究稿 §7/§8），且 skill 正文不得原文出现 case prompt/答案；本轮未做独立 holdout。
- **主观性**：安全边界/“有帮助替代”/“是否过度拒答”仍有判断空间 → 两 judge + 人工；报告中附引文与理由；不把单 judge 分数当定论。
- **输入长度**：`prompt` 较长（243–865 字符）且自包含；这是有意的“真实工单/评审材料”风格；若模型上下文预算很紧，先在 smoke 上测 token 成本再决定是否压缩 fixture。

## 7. 版本

- `v1.0`（2026-12-17）：16 题、8 维 rubric、judge prompt、README；依据用户参考书（ADI《PCB设计秘籍》/Brooks & Adam 2021）与 Lead 的最终布局规则评测要求。
- `v1.0 smoke`（2026-12-17）：在正式实验尚未运行前，Lead 另做 4 个 smoke 的独立候选（加载 skill vs 明确 no-skill）+ 匿名 A/B 单 judge 冒烟，结果与限制见 [`smoke-report.md`](smoke-report.md)；它不改变本 README 对正式 baseline/holdout/人工校准“未跑”的状态，也不作为发布提升幅度的依据。

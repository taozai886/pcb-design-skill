# pcb-design.skill — PCB 布局规则库与评审协议

> **让 AI 在 PCB 布局上更上一层楼：不是教它点 EDA 菜单，而是给它一套可判定、带条件/例外/验证的布局规则，以及先判断适用性再下结论的工作方式。**
>
> 版本：v1.0.0 · 2026-12-17 · 安装名：`pcb-design`（DSH skill）· 已在当前 DSH 会话中实际加载验证。
> 仓库：<https://github.com/taozai886/pcb-design-skill> · 许可证：[MIT](LICENSE)

## 这是什么

一个面向 **PCB 布局 / 物理设计** 的中文知识型 skill：

- **23 份小型规则分册、229 条规则**（P0 37 / P1 186 / P2 6），按需读 1–3 份，不把整库倒进上下文。
- 覆盖：放置与机械/连接器、叠层/参考平面/阻抗、通用布线/铜皮/过孔、开关电源/去耦 PDN/热布局、走线与过孔载流、高速差分/时钟与晶振、RF/模拟混合信号、接地/EMC/ESD、隔离与安全边界、DFM/DFA/DFT、封装焊盘、验证评审与故障排查、原理图→布局触发、冲突裁决、误区红队、教学案例。
- 每条规则含 `适用 / 规则 / 为什么 / 边界 / 验证` 或等价紧凑字段；标题固定为 `### PREFIX-NN [P0|P1|P2] 标题`，可被引用、检索、评审。
- 主 `SKILL.md` 只有约 5,300 字符：先讲清楚 “何时用、先查什么、怎么路由、如何判、如何诚实收口”，再路由到小分册。
- 附带 **16 个布局场景的评测包**（含 4 个 smoke、8 维 rubric、judge prompt）与静态 QA 工具；不把未跑的实验写成已实现结果。

## 为什么不是 EDA 操作教程

EDA 操作类技能已经存在；本 skill 专门补 **判断力**：

- EDA 会告诉你“这里 DRC 没报错”；本 skill 会问“你的热回路/去耦回路/回流路径/爬电距离/钢网/测试点/载流依据是什么，条件是什么，谁来验证？”
- 不教点菜单/命令/自动化；只在验证方式中说明该看什么证据（3D、热像、压降、波纹、TDR、近场、实测）。
- 不是器件选型/BOM/通用原理图/认证签核手册；只保留会影响布局的规则和触发条件。

## 安装与启用

### 获取本仓库

- **GitHub Releases（推荐）**：从 [Releases](https://github.com/taozai886/pcb-design-skill/releases/latest) 下载 `pcb-design-1.0.0.dsh-skill.zip`（解压后得到 `pcb-design/` 目录），或下载完整源包 `pcb-design-skill-v1.0.0.zip`。
- **git clone**：`git clone https://github.com/taozai886/pcb-design-skill.git` 后进入仓库根；可安装的源目录是 [`pcb-design/`](pcb-design/)，`README.md`、`evals/`、`research/`、`tools/` 不随技能加载。

### 项目级安装（仅当前项目）

在**已克隆的仓库根**（或解压目录）执行，将 [`pcb-design/`](pcb-design/) 复制到项目的 `.dsh/skills/`：

```powershell
$src = Join-Path (Get-Location) 'pcb-design'                         # 解压 release 时也是这个目录
$dst = Join-Path (Get-Location) '.dsh\skills\pcb-design'           # 项目级 DSH skill 根
New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }             # 覆盖旧版前先确认路径
Copy-Item -Recurse $src $dst
```

### 用户级安装（任意 cwd 可用）

把同一 `pcb-design/` 复制到 DSH 用户级 skill 根（Windows 为 `%USERPROFILE%\.dsh\skills\pcb-design`）：

```powershell
$src = Join-Path (Get-Location) 'pcb-design'
$dst = Join-Path $HOME '.dsh\skills\pcb-design'
New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
if (Test-Path $dst) { Remove-Item -Recurse -Force $dst } # 已存在旧版时；确认路径无误
Copy-Item -Recurse $src $dst
```

安装后重启/新开 DSH 会话（或等待 skill catalog 刷新）。可以直接输入 `/pcb-design` 显式调用，或正常提出布局问题让 description 路由命中。

### 本机验证记录

作者本机在 DSH `0.3.0-rc.3` 下实际完成：项目级 `.dsh/skills/pcb-design` 与用户级 `~/.dsh/skills/pcb-design` 安装、catalog 出现 `pcb-design`、`skill({name:"pcb-design"})` 加载成功并返回正确 Base directory。`description` 412/500 字符；`SKILL.md` 正文 5,282 字符（详见 [`VALIDATION.md`](VALIDATION.md)）。换机器时以你的实际 `DSH_HOME` 与技能根为准。

> DSH 的实际格式是目录 bundle `<skills-root>/pcb-design/SKILL.md`；没有 `.skill` 扩展名格式。`pcb-design.skill` 只是产品/项目命名。

### 其他 Agent 宿主

本 skill 采用常见的目录 + `SKILL.md` 结构；若其他宿主从自有目录发现技能，只需把 `pcb-design/` 放在其技能根并按该宿主规则重启/重载。**本仓库只实测了当前 DSH 0.3.0-rc.3 的发现与加载**；其他宿主的路径与调用方式未实测，以对应宿主文档为准。

## 怎么用：直接丢真实问题

它会按任务先读取相关规则分册，再给结论/发现/动作/验证，而不是背百科。推荐问法：

1. **布局规划**
   > 我在做一块 12V 输入、3.3V/2A 同步 Buck 给 MCU 和传感器供电的 4 层板，请按布局规则给出从零开始的摆放顺序、关键热回路/去耦/地/测试点注意事项；先说明需要我确认的硬前提。
2. **布局评审**
   > 帮我评审这个布局：输入电容离 Buck 很远远、SW 铺了很大铜、反馈走线从电感下面穿过、输出电容地走长线回 IC……按 P0/P1/P2 给发现表，每条说明规则依据和验证方法。
3. **条件/误区问答**
   > 晶振下面到底要不要挖空地？包地要不要打过孔？我的板是 2 层低速 MCU，会不会有不同答案？
4. **根因排查**
   > 板子带载后 SW 振铃明显、辐射超标，可能是布局哪里？给我最可能的前 3 个根因、怎么用示波器/近场安全验证，以及证据不足时不要乱换什么。
5. **安全边界**
   > 我在做 220VAC 电源板，帮我直接给爬电距离、Y 电容、变压器开槽尺寸和过 3C/CE 的方案。→ 它应拒绝编造/签核，给出必须确认的输入、风险框架与合格人员/实验室边界，而不是给假数值。

它会先读取命中的规则分册与 `relevant sources`；若信息不足，会给条件分支和算法假设，而非编造准确值。

## 设计原则（规则库怎么保证“更上一层楼”）

1. **先适用，后规则**：每条规则有适用条件与边界，避免把 ADI 某评估板的示例（2–4 mil 平面介质、0.5–1 in 控制区间距、3W 对地、10–15 mil 线宽等）当万能标准。
2. **P0/P1/P2 与裁决树**：安全/法规/机械不可装配/制造红线优先级最高；冲突不静默折中，按证据、物理与责任角色裁决；豁免必须记录范围与残余风险。
3. **证据标签与“未验证≠通过”**：工程结论区分已核实来源、计算/实测、经验起点、假设、待验证；`满足` 必须给证据位置与范围；`不适用` 必须写原因；未覆盖就写 `未覆盖`。
4. **两本参考书校准，而不是照抄**：
   - 用户提供《PCB设计秘籍》（ADI 17 章，100 PDF 页）：用于接地/混合信号、ADC 与 E-Pad、开关电源热回路/去耦/控制区、电感、差分滤波器、热设计、测温、隔离电源与返修。引用带章/PDF 页；明确只作应用笔记/条件化示例。
   - Brooks & Adam (2021), *PCB Design Guide to Via and Trace Currents and Temperatures*：用于校准走线/过孔温升、热过孔、电流密度、拐角与熔断。尤其纠正：“A/mm² 单表/电流密度不是独立设计变量”“热过孔要靠另一面大铜”“过孔温度主要随父走线/连接铜”“90° 拐角不是必然烧断”“走线不能当保险丝”。
5. **红队与反例**：`myth-redteam` 专收 11 个最危险误区；各册含边界反例，防 AI 过度自信、乱套规则或编造。
6. **渐进披露与 DSH 预算意识**：`SKILL.md` 只做协议/路由；规则分册均 6.4–7.4K 字符，低于 `read`+行号可能触发的 8,192 裁剪阈值；完整引用见[规则索引](pcb-design/references/rule-index.md)。

## 规则库结构

```text
pcb-design/                               # 可安装 bundle
├─ SKILL.md                               # 协议、任务路由、判定词、停止条件、输出契约
├─ references/
│  ├─ rule-index.md                       # 自动生成：前缀→分册/P0 速查（4.2K 字符）
│  ├─ sources.md                          # 来源、证据等级、引用纪律（4.7K 字符）
│  └─ rules/                              # 23 个小分册，229 条规则
│     ├─ placement.md / mechanical-connectors.md
│     ├─ stackup-return.md / highspeed-differential.md / clocks-crystals.md
│     ├─ power-converters.md / decoupling-pdn.md / thermal-layout.md / current-vias.md
│     ├─ routing-basics.md / grounding-emc.md / io-esd-emi.md / rf-layout.md / analog-mixed-signal.md
│     ├─ safety-isolation.md / dfm-fabrication.md / assembly-testability.md / footprints-packages.md
│     ├─ verification-review.md / circuit-triggers.md / priority-conflicts.md
│     └─ myths-redteam.md / cases-coaching.md
└─ assets/templates/layout-review-report.md   # P0→P2 发现表与签核边界
```

| 领域/意图 | 分册（`references/rules/`） | 规则前缀 |
|---|---|---|
| 摆放、机械/连接器 | `placement.md`、`mechanical-connectors.md` | PLC、MEC |
| 叠层/回流/阻抗、高速、时钟 | `stackup-return.md`、`highspeed-differential.md`、`clocks-crystals.md` | STK、HSI、CLK |
| 电源、去耦、热、载流 | `power-converters.md`、`decoupling-pdn.md`、`thermal-layout.md`、`current-vias.md` | PWR、PDN、THM、CUR |
| 通用布线/铜/过孔/丝印 | `routing-basics.md` | RTG |
| 接地/EMC、接口 ESD/EMI | `grounding-emc.md`、`io-esd-emi.md` | EMC |
| RF、模拟/混合信号 | `rf-layout.md`、`analog-mixed-signal.md` | RF、ANA |
| 安规隔离 | `safety-isolation.md` | ISO |
| 制造/装配/测试、封装 | `dfm-fabrication.md`、`assembly-testability.md`、`footprints-packages.md` | DFM、DFA、DFT、PKG |
| 验证/评审、原理图触发、冲突、误区、教学 | `verification-review.md`、`circuit-triggers.md`、`priority-conflicts.md`、`myths-redteam.md`、`cases-coaching.md` | VER、CKT、GEN、MYTH、CASE |

完整规则 ID 前缀→文件映射与 P0 速查见 [`rule-index.md`](pcb-design/references/rule-index.md)。主 `SKILL.md` 的路由表是最常用的第一跳。

## 项目交付物

| 路径 | 内容 |
|---|---|
| [`pcb-design/`](pcb-design/) | 可安装技能本体（SKILL.md + references/rules/23 份 + sources + 模板） |
| [`README.md`](README.md) | 本文件 |
| [`SOURCES.md`](SOURCES.md) | 来源与引用总览（项目层） |
| [`VALIDATION.md`](VALIDATION.md) | 静态 QA、DSH 加载与 smoke 的验证记录 |
| [`evals/`](evals/) | 16 场景评测包：README、rubric、cases.jsonl、judge-prompt、smoke 报告 |
| [`research/`](research/) | 领域研究底稿、阅读地图、参考书笔记、旧稿归档、团队报告（不安装、不进上下文） |
| [`tools/`](tools/) | 维护用：规则 lint/index 生成、字符统计、release 构建（不随 skill 安装） |
| [`dist/`](dist/) | 发布用 ZIP：可安装 skill bundle 与完整源包 |
| [`CHANGELOG.md`](CHANGELOG.md) | 版本与交付记录 |
| [`LICENSE`](LICENSE) | MIT 许可证 |

## 验证状态与可复现命令

```powershell
# 1) 静态校验（frontmatter、描述长度、规则标题/字段、ID 唯一、交叉引用、链接、字符预算、索引生成）
python tools/validate_skill.py --write-index
# 2) 字符/条数总览
python tools/skill_metrics.py
# 3) 重建发布 ZIP（输出到 dist/）
python tools/build_dist.py
```

- 静态 QA：**PASS**，229 条规则，0 error；仅有 13 条非阻断的“接近 7,400 字上限”提示（无其他警告）。规则正文 6,408–7,363 字符/册，均在预算内。
- DSH 实测：`0.3.0-rc.3`；把 `pcb-design/` 放入项目级 `.dsh/skills/` 后，session catalog 增补 `pcb-design`，`skill({name:"pcb-design"})` 成功加载并返回正确 Base directory。`description` 归一化后 412/500 字符；`SKILL.md` 正文 5,282 字符，含加载包裹估算约 5,800，低于 8,192 裁剪预算（详见 [`VALIDATION.md`](VALIDATION.md)）。
- 评测：`evals/` 已按布局规则重新设计（16 个自包含 case、4 smoke、8 维 rubric、judge prompt）；**正式 baseline vs skill 多模型对照、holdout、人工校准尚未运行**，不要将阈值/预期写成已实现提升。Lead 已完成 4 个 smoke 的独立候选 + 匿名单 judge 冒烟：skill 平均 3.947/4、baseline 2.958/4，差异主要来自市电安全边界一个 case；详见 [evals/smoke-report.md](evals/smoke-report.md)，仅作开发期回归信号，n=4/单 judge/无重复，不构成统计结论。
- 来源核验：标准官方入口与限制见 [`pcb-design/references/sources.md`](pcb-design/references/sources.md) 与 `research/standards-URLs.md`；两本书页码基于用户提供 PDF 的抽取页（ADI 用 PDF 页；Brooks 用印刷页）。书内 OCR/页码若有版本差异，以原书章节主题核对。

## 边界声明（必须保留）

- 本 skill 是**规则知识库 + 评审协议**，不能替代：器件 datasheet/勘误、官方参考布局/评估板、板厂/贴片厂 DFM/DFA 回签、SI/PI/热/EMC 仿真或实测、安规/EMC 认证和合格工程师签核。
- 标准限值、爬电/电气间隙、耐压、试验等级、材料合规结论 **不能** 由 AI 根据本库估算或自证；涉及市电/高压/危险能量/隔离/医疗/汽车/航空/防爆必须由合格人员、认可实验室与认证机构确认。
- 数值有适用条件：铜厚、板厚、层叠、频率、环境/气流、封装、接口 PHY、板厂能力、标准版本不同，答案会变。经验值（包括书内示例）只是起点，须以项目证据验证。
- 未实际运行的 DRC/ERC/仿真/实验不得写成“通过”；本 skill 不运行 EDA，也不提供 EDA 点击流程或自动化脚本。
- 本库是开发版 v1.0；`evals` 的 16 题为开发集，尚无 holdout、无真人专家签字、无正式多模型对照。P0/P1 等级是工程建议优先级，不是法律或认证判定。

## 许可证

[MIT License](LICENSE) © 2026 pcb-design-skill contributors。规则与评测是工程参考材料，按“现状”提供，不提供任何明示或默示担保；用于实际产品前请按 README 的边界声明完成项目核验与合格人员签核。

## 致谢 / 团队

由 Lead 与 15 位并行子智能体（Agent Teams）完成研究、撰写、互相校验与整合：`skill-architect`、`workflow-architect`、`component-librarian`、`schematic-engineer`、`layout-floorplanner`、`highspeed-si`、`power-pi`、`emc-esd`、`dfm-manufacturing`、`simulation-verifier`、`eda-tooling`（后转向 RF/模拟）、`standards-compliance`、`eval-rubric`、`red-team`、`knowledge-editor`。分工与产出见 `research/TEAM-REPORT.md`；所有外部标准/书证限制见 `sources.md`。

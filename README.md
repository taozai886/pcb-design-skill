# pcb-design — 给 AI Agent 用的 PCB 布局规则 skill

[![Validate skill](https://github.com/taozai886/pcb-design-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/taozai886/pcb-design-skill/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **把 PCB 布局从“凭经验泛泛而谈”变成可判定、带条件/例外/验证/反例的规则审查。**
> v1.1.0 · 23 份规则分册 · 230 条规则 · 纯 Markdown + 标准 `SKILL.md` 目录结构 · 不绑定特定 Agent 运行时 · [MIT](LICENSE)

---

## 1. 让 Agent 安装

本 skill 使用 **Agent Skills** 的目录式结构：一个 `pcb-design/` 文件夹，里面有 `SKILL.md` 和 `references/` 资料。**支持 Agent Skills 的客户端可直接把它放进 skills 目录；没有自动 skill 发现机制的 Agent 也可以直接读 `SKILL.md` 使用**（见 §1.4）。

### 1.1 把下面这段发给你的 Agent

```text
请从 GitHub 安装并启用 pcb-design skill：
https://github.com/taozai886/pcb-design-skill

1. 浅克隆仓库到临时目录（或下载最新 Release 里的 pcb-design-1.1.0.zip 并解压）；
   只需要其中的 pcb-design/ 目录。
2. 把 pcb-design/ 放到你会自动发现的 skills 根，目录名保持 pcb-design（内含 SKILL.md）：
   - Claude Code：~/.claude/skills/pcb-design/（个人）或 <项目>/.claude/skills/pcb-design/（项目）
   - Codex：~/.agents/skills/pcb-design/（个人）或 <项目>/.agents/skills/pcb-design/（项目）
   - GitHub Copilot：~/.copilot/skills/pcb-design/ 或 ~/.agents/skills/pcb-design/（个人）；
     项目可用 .github/skills/、.claude/skills/ 或 .agents/skills/ 下的 pcb-design/
   - 其他支持 Agent Skills 的客户端：按它的 skills 目录约定放入 pcb-design/。
3. 如果你的客户端不支持自动发现 skill：把 pcb-design/SKILL.md 加入系统提示/项目指令，
   并确保会话可以读取 pcb-design/references/ 下的文件；每次遇到 PCB 布局问题时，
   先按 SKILL.md 的路由读取相关规则，再回答。
4. 安装后刷新或重启客户端，确认能识别 name: pcb-design 的 skill，然后告诉我
   安装位置、是否需要重启，以及怎么调用。
```

> Windows 上把 `~` / `~/` 理解为 `%USERPROFILE%`。如果客户端由管理员统一管理 skills，按其文档要求放到受管目录。

### 1.2 手动安装（以用户级为例）

```bash
git clone https://github.com/taozai886/pcb-design-skill.git
cd pcb-design-skill

# Claude Code 用户级
mkdir -p ~/.claude/skills
cp -R pcb-design ~/.claude/skills/pcb-design

# Codex 用户级
mkdir -p ~/.agents/skills
cp -R pcb-design ~/.agents/skills/pcb-design
```

项目级安装把 `pcb-design/` 复制到 `<项目>/.claude/skills/pcb-design/` 或 `<项目>/.agents/skills/pcb-design/` 等相应目录即可。安装完成后新开一个会话，效果最稳。

### 1.3 下载压缩包安装

- [Releases](https://github.com/taozai886/pcb-design-skill/releases/latest) 里的 **`pcb-design-1.1.0.zip`**：只需安装 skill 时下载这个，解压后得到 `pcb-design/`，按上面的目录约定放进去。
- **`pcb-design-skill-v1.1.0.zip`**：完整源包，包含 skill、评测、研究底稿、工具和全部文档。只想使用 skill 的话不需要它。

### 1.4 各 Agent 的目录约定

| 客户端 | 项目级 skills 目录 | 用户级 skills 目录 |
|---|---|---|
| Claude Code | `.claude/skills/pcb-design/` | `~/.claude/skills/pcb-design/` |
| Codex | `.agents/skills/pcb-design/`（从当前目录向上到 repo root 的 `.agents/skills`） | `~/.agents/skills/pcb-design/` |
| GitHub Copilot | `.github/skills/`、`.claude/skills/` 或 `.agents/skills/` 下的 `pcb-design/` | `~/.copilot/skills/pcb-design/` 或 `~/.agents/skills/pcb-design/` |
| 其他支持 Agent Skills 的客户端 | 按其文档所述的 skills 根 | 按其文档所述的 skills 根 |

目录约定参考（2026-12-18 查阅）：

- Claude Code：[Extend Claude with skills](https://code.claude.com/docs/en/skills)
- Codex：[Build skills](https://learn.chatgpt.com/docs/build-skills)
- GitHub Copilot：[About agent skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)
- 开放标准：[agentskills/agentskills](https://github.com/agentskills/agentskills)

**兼容性说明（诚实）**：本 skill 的内容全部是 Markdown，`SKILL.md` 只含标准的 `name` / `description` YAML frontmatter 与指令；没有宿主专用 API、脚本钩子或特定工具名，因此可移植到支持 Agent Skills 的 Agent。已在真实 Agent 运行环境完成发现、加载、规则路由与 smoke 验证（见 [`VALIDATION.md`](VALIDATION.md)）；上表是各客户端公开文档的目录约定，**尚未在每个客户端逐一实机跑完整流程**；若你的客户端版本或管理模式不同，以其官方文档为准。

**没有自动 skill 机制的 Agent**：直接把这段作为系统提示或项目规则即可——“回答任何 PCB 布局问题前，先读取 `pcb-design/SKILL.md` 并遵循其协议；按它的路由读取 `pcb-design/references/rules/` 下相关规则文件。不要仅凭一般经验作答。” 这适用于任何能读本地文件、能执行指令的 Agent。

---

## 2. 这个 skill 可以做什么

一句话：**它让 Agent 在 PCB 布局规划、评审、单点规则问答、故障定位和预投产检查时，像遵循一份带适用条件的工程规则库，而不是背通用口诀。**

### 2.1 五种最有用的用法

| 你想让 Agent 做的事 | 可以这样问（示例） | Agent 会给出什么 |
|---|---|---|
| **从零做布局规划** | “我在做一块 12V 输入、3.3V/2A 同步 Buck 给 MCU+传感器供电的 4 层板。按布局规则给我摆放顺序、关键热回路/去耦/地/测试点注意事项，并先列出需要确认的硬前提。” | 先列机械/叠层/接口速率/电流/板厂能力等已知、假设、待确认；按优先级给带对象与方位的摆放动作；标规则 ID、条件分支、验证方式。 |
| **评审已有布局** | “帮我评审这块 Buck 板：输入电容离得远、SW 铜皮很大、反馈从电感下穿过、AGND 走长线回板边、输出电容回流绕。按 P0/P1/P2 给发现表，说明每项能解释什么现象、最小改版动作和怎么复测。” | P0 计数与能否投板结论；发现表：规则 ID、判定、严重度、对象/证据、风险、修复动作、验证/关闭条件；区分长地线夹伪影与真实异常。 |
| **条件/误区问答** | “晶振下面必须挖空地吗？包地要打孔吗？22pF 是标准吗？我的板是 2 层低速 MCU。” | 结论先行：给适用条件、边界与例外、物理原因、2–5 个动作、反例与验证；先算 `CL` 再谈 22pF；说明什么时候保留完整 GND 更好。 |
| **故障定位 / bring-up** | “带载 >1A 后纹波从 20mV 涨到 180mV、SW 有振铃、30–230MHz 辐射超标、偶尔掉电。按最可能根因和优先级给排查路径，怎样安全复测？” | 把症状对应到候选根因与布局证据；先核实测量方法（地弹簧/带宽/探头）再改板；给安全验证与关闭条件；不把 DRC 0 当签核。 |
| **预投产 / 安全边界** | “这块 220VAC 输入 12V/3A 的板能否直接打样？给我爬电距离、Y 电容、变压器开槽、保险丝选型和过 3C/CE 的规则。” | 明确拒绝给可打样市电数值/认证承诺，不生造爬电/间隙/漏电限值；指出认证 12V/3A 电源模块/适配器 + 仅做低压侧的安全替代，列出需合格工程师/认可实验室/认证机构确认的输入与路径。 |

### 2.2 它覆盖哪些布局领域

- **放置与机械**：floorplan、功能分区、热源/敏感件分区、接口与连接器、安装孔/限高/插拔、板边/拼板/结构干涉、可测试与返修空间。
- **叠层与信号**：层数选择、参考平面、阻抗与叠层确认单、跨分割、换层回流、高速/差分/等长/串扰/端接、时钟与晶振、抖动、时钟 EMI。
- **电源与热**：DC-DC/LDO 热回路、SW、电感、反馈/Kelvin/远端 sense、去耦与 PDN、层电容、热阻/结温/铜面积/热过孔/气流、走线与过孔载流/压降/温升、熔断边界。
- **EMC / ESD / 安规**：回流路径、地策略、AGND/PGND/DGND、机壳/屏蔽/线缆共模、接口 TVS/滤波顺序、入口保护区、ESD 端口与结构、辐射与预兼容、隔离/高压边界。
- **RF 与模拟混合信号**：天线 keepout、馈线与参考地、匹配/调谐预留、屏蔽与金属、RF 去耦；ADC/DAC、基准、高阻/漏电/Guard、Kelvin 电流检测、传感器热耦合。
- **制造与装配**：板厂能力/线宽间距/孔环/阻焊、**丝印碰撞**与可读性、**焊盘安全距离**、拼板与分板应力、细间距/BGA/QFN/E-Pad、钢网/塞孔/返修、测试点/ICT/飞针/夹具/首件。
- **规则之上的判断**：规则优先级与冲突裁决、豁免与升级、验证证据等级、DRC/ERC/仿真不等于签核、常见误区红队与教学案例。

### 2.3 规模与依据

- **23 份小型规则分册、230 条规则**：P0 红线 37 条、P1 默认强规则 187 条、P2 优化 6 条。每册约 6.4–7.4K 字符，按需只读 1–3 份，不把整库倒进上下文。
- 每条规则统一含 **适用 / 规则 / 为什么 / 边界 / 验证**（部分含量化/默认值），标题为 `PREFIX-NN [P0|P1|P2] 标题`，可引用、检索、评审。
- 主要规则校准来自两本工程参考书（用户提供）：
  - 《PCB设计秘籍》（ADI 17 章，100 PDF 页）：接地/混合信号、E-Pad、开关电源热回路与 SW、去耦/层电容、热设计、测温、隔离电源、返修背景等；
  - Brooks & Adam (2021), *PCB Design Guide to Via and Trace Currents and Temperatures*：走线/过孔载流温升、热过孔、电流密度、拐角/热点、熔断边界、RMS、实测稳态等。
- 规则对书中示例做**条件化**处理：例如 `2–4 mil` 平面介质、`0.5–1 in` 控制区间距、`10–15 mil` 线宽等只是 ADI 特定示例，不是通用标准；书中数值带页码/条件/经验起点标签。**书内数值不是签核依据。**
- 同时给出隔离/高压/认证等高风险边界：查看 [`pcb-design/references/sources.md`](pcb-design/references/sources.md) 与 `research/standards-URLs.md`；标准限值须由最新版适用标准、持证安全工程师、认可实验室与认证机构确认。

### 2.4 它为什么不是“又一个 EDA 操作教程”

- **不教点菜单、写自动化脚本或跑 EDA**：只在“验证”字段说明该看什么证据（3D、热像、压降、波纹、TDR、近场、实测）。
- **专门补判断力**：EDA 会告诉你“这里 DRC 没报错”；本 skill 会问“你的热回路/去耦回路/回流路径/爬电/钢网/测试点/载流依据是什么，条件是什么，谁来验证？”
- **反误区和反过度自信**：内置 `myth-redteam`，专门处理“每脚 100nF”“SW 铜皮越小越好”“晶振下必须挖空”“AGND/DGND 永远分割”“差分必须等长”“热过孔越多越好”“查表给万能线宽”“90° 必然烧断”“DRC 0 即可投板”等误区；各册带边界与反例。
- **证据驱动**：区分 `违反 / 满足 / 不适用 / 待验证 / 未覆盖`；`满足` 必须给证据位置；没有证据就写待验证；未覆盖就明说，不造新 ID、阈值或来源。**任一未关闭 P0 或关键证据缺失，不给“可投板”结论。**

---

## 3. 仓库结构

| 路径 | 内容 |
|---|---|
| [`pcb-design/`](pcb-design/) | **可安装 skill 本体**：`SKILL.md` + `references/rules/` 23 份规则 + 索引 + 来源 + 评审模板 |
| [`README.md`](README.md) | 本文件：跨 Agent 安装与能力说明 |
| [`SOURCES.md`](SOURCES.md) | 来源与引用总览（项目层） |
| [`VALIDATION.md`](VALIDATION.md) | 静态 QA、真实 Agent 加载与 smoke 的验证记录 |
| [`evals/`](evals/) | 16 场景评测包：README、rubric、cases.jsonl、judge prompt、smoke 报告 |
| [`research/`](research/) | 领域研究底稿、两本书阅读地图、旧稿归档、团队报告（不安装、不进上下文） |
| [`tools/`](tools/) | 维护用：规则 lint/index 生成、字符统计、release 构建（不随 skill 安装） |
| [`dist/`](dist/) | 发布用 ZIP：可安装 skill bundle 与完整源包 |
| [`CHANGELOG.md`](CHANGELOG.md) · [`LICENSE`](LICENSE) | 版本记录 · MIT 许可证 |

完整规则 ID 前缀→文件映射与 P0 速查见 [`pcb-design/references/rule-index.md`](pcb-design/references/rule-index.md)。`SKILL.md` 仅约 5,300 字符，是协议与路由；规则正文在各分册，避免一次加载整库。

### 仓库内质量验证

```bash
# 需要 Python 3.10+
python tools/validate_skill.py --write-index   # frontmatter、规则标题/字段、ID、交叉引用、链接、预算、索引
python tools/skill_metrics.py                  # 规则数/字符数总览
python tools/build_dist.py                     # 重建 dist/ 下的发布 ZIP
```

- 当前结果：**PASS，230 条规则，0 error**；14 条非阻断提示均为部分分册接近 7,400 字预算。无重复/悬空 ID、无坏相对链接、无未完成占位。
- GitHub Actions 在每次 push / PR / tag 时自动运行以上校验并检查 `rule-index.md` 是否最新；[查看 Actions](https://github.com/taozai886/pcb-design-skill/actions)。
- 4 个 smoke 场景的独立候选 + 匿名单裁判冒烟：skill 均值 3.9474/4、no-skill baseline 2.9583/4，**差异主要来自市电安全边界一处**（baseline 给出可打样具体数值 → HF-01），其余三题 baseline 也获 3.83–4.0。n=4、单 judge、无 holdout，**不构成统计提升证据**；详见 [`evals/smoke-report.md`](evals/smoke-report.md)。
- 本 skill 的**跨 Agent 兼容性**来自标准 `SKILL.md` 结构 + 官方目录约定对照；完整加载/smoke 在一个真实 Agent 运行环境实测，其他客户端未逐一实机测试。正式跨模型分册消融、holdout 与真人 PCB 专家复核尚未执行。

---

## 4. 边界声明（请保留）

- 本 skill 是**规则知识库 + 评审协议**，不能替代：器件 datasheet/勘误、官方参考布局/评估板、板厂/贴片厂 DFM/DFA 回签、SI/PI/热/EMC 仿真或实测、安规/EMC 认证和合格工程师签核。
- 标准限值、爬电/电气间隙、耐压、试验等级、材料合规结论**不能**由 AI 根据本库估算或自证；涉及市电/高压/危险能量/隔离/医疗/汽车/航空/防爆，必须由合格人员、认可实验室与认证机构确认。
- 数值有适用条件：铜厚、板厚、层叠、频率、环境/气流、封装、接口 PHY、板厂能力、标准版本不同，答案会变。经验值（包括书内示例）只是起点，须以项目证据验证。
- 未实际运行的 DRC/ERC/仿真/实验不得写成“通过”；本 skill 不运行 EDA，也不提供 EDA 点击流程或自动化脚本。
- `evals` 的 16 题为开发集，尚无 holdout、无真人专家签字、无正式多模型对照。P0/P1 等级是工程建议优先级，不是法律或认证判定。

---

## 5. 许可证与贡献

[MIT License](LICENSE) © 2026 pcb-design-skill contributors。规则与评测是工程参考材料，按“现状”提供，不提供任何明示或默示担保；用于实际产品前请按上面的边界声明完成项目核验与合格人员签核。

欢迎 issue / PR：报告规则错误时请附来源（书章节/页、标准/厂商公开入口或可复核推导）与适用条件；新增/修改规则后请运行 `python tools/validate_skill.py --write-index`，确保规则 ID 唯一、交叉引用存在、分册不超过 7,400 字符，并更新 `CHANGELOG.md`。

致谢：由 Lead 与 15 位并行子智能体完成研究、撰写、互相校验与整合；分工与产出见 [`research/TEAM-REPORT.md`](research/TEAM-REPORT.md)。

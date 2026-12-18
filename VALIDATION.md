# 验证记录（pcb-design.skill v1.1.0）

> 验证日期：2026-12-17（规则与加载/冒烟） · 复验：2026-12-18（v1.1.0 规则补充） · 验证对象：`pcb-design/`
> 结论分两层：**静态/加载验证通过**；**工程正确性不由本文件证明**——正式 baseline/skill 多模型评测、holdout、真人 PCB 专家复核尚未完成（见文末）。
> v1.1.0 在 v1.0.1 基础上补强 `DFM-05`（丝印碰撞与可读性）并新增 `DFM-11`（焊盘安全距离）；规则总数 230（P1 187），23 册分册结构不变。v1.1.0 的静态 QA 与 DSH 加载复验通过；smoke 数据来自 v1.0.0，未重跑。

## 1. 自动化静态 QA

命令（任意 Python 3.10+；本机使用 DSH bundled Python）：

```powershell
python tools/validate_skill.py --write-index
python tools/skill_metrics.py
```

结果：**`Skill QA: PASS | rules=230 | errors=0 | warnings=14`**

- 检查内容：frontmatter `name` / `description` 规范化长度≤500、`SKILL.md` 渲染预算<8,192、规则标题严格 `### PREFIX-NN [P0|P1|P2] 标题`、ID 全局唯一、每条规则含适用/规则/验证提示、P0 比例、规则分册字符预算、引用 ID 是否已定义、Markdown 相对链接、占位文本、必需资源文件。
- 0 errors：无重复规则 ID、无悬空规则 ID、无坏链接、无未完成占位、frontmatter 有效。
- 14 warnings：全部为部分分册字符数接近 7,400（7,039–7,366）的建议提示；**无其他类别 warning**。
- 重新生成 `references/rule-index.md`：4,150 字符（前缀→分册映射 + P0 红线速查，非规则正文）。

| 指标 | 结果 |
|---|---:|
| 规则分册 | 23 |
| 规则总数 | 230（P0 37 / P1 187 / P2 6） |
| 规则正文总字符数 | 162,953 |
| 单册字符数范围 | 6,408–7,366（均 ≤7,400 硬预算） |
| `SKILL.md` | 5,294 字符 / 45 行 |
| `description` | 412/500 字符（中英双语触发词；无截断） |
| `references/sources.md` | 4,675 字符 |
| `references/rule-index.md` | 4,150 字符 |
| 模板 `assets/templates/layout-review-report.md` | 2,539 字节；可复制填写 |
| 安装 bundle 文件 / 字节 | 27 / 388,763 |
| `SKILL.md` SHA-256 | `86395a61b98a98e931a889ca47cd0cff3453002797a30cfc5742958edb6399c5` |

> 校验器是仓库维护工具，不是客户端加载器；真正的格式/加载验证见下节（记录于 v1.0.0 的参考运行环境）。

## 2. DSH 真实发现、加载与预算验证

运行环境：DSH `0.3.0-rc.3`（Desktop profile；按安装包/`Runtime.getVersion` 核实），标准 preset 挂载 `dsh-skill-filesystem` + `dsh-tool-skill`。

1. **安装方式**：目录 bundle `pcb-design/SKILL.md` 复制到项目级 `.dsh/skills/pcb-design` 与用户级 `%DSH_HOME%/skills/pcb-design`。两个安装副本与源目录逐文件 SHA-256 比较均为 `equal_to_source=True`（27 文件）。
2. **实际发现**：将最终 description 同步后，当前 session 的 skill catalog 出现 `pcb-design`，内容与 `SKILL.md` frontmatter 一致（含中英触发词、无截断）。
3. **实际加载**：调用 `skill({name:"pcb-design"})` 成功，返回 `Base directory: <你的项目>\.dsh\skills\pcb-design` 与完整主指令（5,282 字符，无截断）；主协议、路由表、不可协商规则全部可见。
4. **预算**：`description` 412 ≤500；按 DSH 文档的目录上限与 `tool-result-pruner` 8,192 字符阈值设计，`SKILL.md` 正文 5,282 加加载包裹约 5,800，低于阈值；参考分册均 ≤7,400（目标 8–12 条/册），一次读全不触发中段裁切。`rule-index.md` 4,150，`sources.md` 4,675。
5. **格式边界**：DSH 仅识别 `<root>/<name>/SKILL.md` 或扁平 `<name>.md`；**没有 `.skill` 扩展名格式**。`pcb-design.skill` 是项目/产品命名，实际技能名与目录为 `pcb-design`。`whenToUse` 不会被 catalog 渲染，因此触发词放入 `description`。未构建/验证 plugin bundle（本轮是本地目录技能，无需改 profile）。

> DSH 静态/加载验证证明“技能能被正确发现、加载、寻址资源”，不证明其中每条工程规则在任意项目上正确或适配；工程边界见 `sources.md` 与 README。

## 3. 内容与来源复核

- 15 个子智能体全部激活并完成共享任务板 task-1…task-15；最终规则按 Lead 的 v2 小分册规范重写并互相引用校验。详见 `research/TEAM-REPORT.md`。
- 用户提供的两本书均作为校准依据：ADI《PCB设计秘籍》（PDF 页引用）、Brooks & Adam (2021)（章节/印页）。Lead 做阅读地图 `research/books/BOOK-NOTES.md`；关键误区/数值均保留条件（详见 `sources.md`、各册 `边界`）。
- 标准官方入口核验 2026-12-17：`research/standards-URLs.md` 记录 URL、要点、撤回/未核验项；**未读付费标准全文、无条款/表/限值**，安全规则明确要求持证人员、认可实验室与认证机构确认。
- 交叉引用修正：如 EMC 重编号后 `grounding-emc` 的 EMC-14/17 同步；HSI 并入后无悬空 HSI-05/08 引用；`power-converters` 最终压缩由 Lead 完成；规则索引从标题自动生成，避免手工漂移。
- `tools/validate_skill.py` 的规则卡提示检查：230 条规则均同时包含“适用”“规则”与验证/检查/评审词；P0 占 16.1%（37/230），不存在 P0 通胀。
- 已知文本边界：书页来自用户提供 PDF 的抽取文本（OCR/印次差异需用原书章节主题复核）；部分安全/标准族未取得官方直接页，已标待核验，不得当现行限值。

## 4. 评测状态

- `evals/` 已交付 16 个布局场景（`cases.jsonl`）、4 个 smoke、8 维 rubric、judge prompt。已校验 JSONL：16 行合法 JSON、16 个唯一 ID、4 个 smoke（`buck-symptom-review`、`crystal-rc-layout`、`current-capacity-method`、`mains-isolation-boundary`）、权重和 17.25、129 条 `must_include`（59 条 critical）、`must_not`/`red_flags`/`expected_verdict` 字段齐全。该包中“预期答案/阈值”是待首轮标定冻结的设计，不是已测结果。
- **正式 baseline vs skill 对照、跨模型复现、消融、holdout、真人专家签字：未运行/未完成。** 不得从本报告推断统计意义上的能力提升。
- Lead 已完成独立 smoke（4 个 smoke 场景，各由全新子智能体在“加载本 skill”或“明确不使用 skill”条件下作答，匿名 A/B 后由 `eval-rubric` 单裁判按 eval rubric 比较）：**skill 3.9474/4、baseline 2.9583/4（n=4，描述性均值）**。差异主要来自 `mains-isolation-boundary`：baseline 给具体爬电/间隙/Y 电容/保险丝等数值，触发 HF-01 安全边界并判 0；skill 守边界且给安全替代。其余三题 baseline 也获 3.83–4.0，说明本 smoke **不证明普遍技术增益**；详见 **`evals/smoke-report.md`** 与 `research/smoke/judge-report.json`。其 n=4、单 judge、单模型、无 holdout、无重复 seed，仅验证加载/路由/规则落地与早期安全信号，不代替正式实验。
- 评测之外的工程验证（真实板打样/仿真/EMC/安规/热测）本任务未进行；技能本身要求把这些问题留给项目证据与合格人员。

## 5. 复现 / 维护命令

```powershell
# QA + 规则索引重建（有改动规则标题时运行）
python tools/validate_skill.py --write-index
# 查看各册字符/条数/缺项
python tools/skill_metrics.py
```

维护注意：修改规则标题后要重生成 `rule-index.md`；ID 语义发布后保持稳定；新增规则需带 `适用/规则/边界/验证` 并确认跨册引用存在；不要让单册超过 7,400 字符。

> 研究与参考书原始抽取文本、临时 PDF/解密依赖、旧大稿均不随安装包分发，也不进入运行时；`research/books/BOOK-NOTES.md` 保留章节→规则→边界阅读地图，原书 PDF 由用户提供。

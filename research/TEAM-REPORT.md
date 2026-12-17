# Agent Teams 工作报告（pcb-design.skill v1.0.0）

- 日期：2026-12-17
- Lead：root（`lead`）
- 团队：15 位子智能体全部激活并纳入共享任务板（task-1…task-15，最终均 completed）；Lead 负责方向、整合、裁切、验证与交付。
- 总目标：做一个让 AI 在 PCB 布局上“更上一层楼”的 DSH skill，核心是可判定、带条件/例外/验证的布局规则，不是 EDA 操作教程。

## 1. 过程中的方向纠偏

1. **初始研究**：团队按常规假设分头研究知识架构、端到端流程、器件/原理图/布局/电源/高速/EMC/DFM/验证/工具/标准/评测/红队/教学。Lead 一度搭建了可复用的设计台账工具与门禁模板。
2. **用户第一次纠偏**：“我需要的是一个包含 PCB 布局规则的 skill，而不是让 agent 学会操作 EDA 软件，这个 skill 早就有了。”
   - 立即向 15 位成员逐一发送纠偏；停止 EDA 操作/自动化、流程台账、通用选型方向，全部改派为布局规则。
   - `eda-tooling` 改派为 RF/模拟/混合信号/电流检测布局；`workflow-architect` 改为规则优先级/冲突与通用布线；`schematic-engineer` 改为电路事实→布局触发；其余域全部重新聚焦布局规则。
   - 删除早期自建 ledger/门禁脚本草稿，不让它们进入交付；旧的大份研究/草稿移入 `research/archive/old-large-drafts/`。
3. **用户补充两本参考书**：《PCB设计秘籍》（ADI，100 PDF 页）与 Brooks & Adam (2021)（293 PDF 页）。Lead 提取目录/正文做阅读地图（`research/books/BOOK-NOTES.md`），并向电源、热/载流、EMC、器件、DFM、原理图、验证、标准、评测、红队、教学等成员发送逐章校准要点。两书结论在最终规则卡保留章节/页与条件；不抄大段正文，不把示例当普适值。
4. **DSH 架构预检反馈**：`skill-architect` 实测 DSH 0.3.0-rc.3 的 skill 发现/加载/裁切预算（`description` ≤500；`SKILL.md` 本身每次载入；tool result 在 compaction 时按 8,192 字符裁切；dsh-doc 实测参考文件均 <7.5KB）。因此 Lead 再发 v2 规范：不再写大 reference，改为 **23 个 6.4–7.4K 字符小分册**、每册 8–12 条规则卡，`SKILL.md` 只保留协议/路由。所有写手重新按小分册落盘；Lead 逐册做字符裁切与交叉引用修正，并实测目录发现与 `skill` 加载成功。
5. **最终收口**：23 册 / 229 条规则；静态 QA PASS；Lead 另做 4 个 smoke 的加载/不加载对照冒烟与匿名 A/B 单裁判评审（skill 3.9474/4 vs baseline 2.9583/4，差异主要来自市电安全边界；见 `evals/smoke-report.md`；正式 baseline/holdout 未跑）。

## 2. 成员与最终交付映射

| 子智能体（DSH 名） | 角色/改派后任务 | 最终产物（`pcb-design/references/rules/`，除注明外） |
|---|---|---|
| `skill-architect` | DSH skill 规范、渐进披露/预算；对主 SKILL 做只读复核 | `research/skill-architect.md`、`research/assets/skill-architect/`；复核发现的路径/预算/停止条件问题由 Lead 采纳 |
| `workflow-architect` | 规则分级、冲突裁决；通用布线/铜/过孔/丝印 | `priority-conflicts.md`（GEN-01…10，10 条，P0 4）；`routing-basics.md`（RTG-01…09，9 条） |
| `component-librarian` | 面向布局的封装/焊盘/物理库规则 | `footprints-packages.md`（PKG-01…09：E-Pad、QFN/BGA、pin1、替代、返修等；P0 4） |
| `schematic-engineer` | 电路事实→布局约束触发 | `circuit-triggers.md`（CKT-01…11：保护顺序、载流、Kelvin、去耦、热回路、时钟、差分、复位/配置、测试、高阻；P0 3） |
| `layout-floorplanner` | 放置/floorplan 与机械/连接器 | `placement.md`（PLC-01…10，P0 2）；`mechanical-connectors.md`（MEC-01…11，P0 4） |
| `highspeed-si` | 叠层/参考/阻抗、高速差分、时钟 | `stackup-return.md`（STK-01…11，P0 1）；`highspeed-differential.md`（HSI，10 条，P0 1）；`clocks-crystals.md`（CLK-01…10） |
| `power-pi` | 电源变换器、去耦/PDN、热布局 | `power-converters.md`（PWR-01…11，P0 2）；`decoupling-pdn.md`（PDN-01…10）；`thermal-layout.md`（THM-01…09）；Lead 对 PWR 做最终压缩 |
| `emc-esd` | 接地/回流/屏蔽、接口 ESD/EMI | `grounding-emc.md`（EMC-01…09）；`io-esd-emi.md`（EMC-10…19，P0 2）；修正重编号交叉引用 |
| `dfm-manufacturing` | DFM 制造、DFA/DFT 装配测试 | `dfm-fabrication.md`（DFM-01…10）；`assembly-testability.md`（DFA-01…06 + DFT-01…05） |
| `eda-tooling` | 原 EDA 调研取消；改派 RF/模拟混合 | `rf-layout.md`（RF-01…11，P0 2）；`analog-mixed-signal.md`（ANA-01…10） |
| `standards-compliance` | 安全/隔离/高压规则、官方来源核验 | `safety-isolation.md`（ISO-01…10，P0 3）；`research/standards-URLs.md`、`research/standards-compliance.md` |
| `simulation-verifier` | 载流/过孔验证、评审/故障定位、证据等级 | `current-vias.md`（CUR-01…10，P0 1）；`verification-review.md`（VER-01…08，P0 2） |
| `red-team` | 布局误区与红队自查 | `myths-redteam.md`（MYTH-01…11，P0 1；覆盖电流密度/热过孔/地分割/90°/DRC/测温等误区） |
| `eval-rubric` | 布局规则评测包 | `evals/README.md`、`rubric.md`、`cases.jsonl`（16 场景、4 smoke）、`judge-prompt.md`；研究稿 `research/eval-rubric.md` |
| `knowledge-editor` | 规则教学化与两个 micro-case | `cases-coaching.md`（CASE-01…08；同步 Buck 板、MCU+传感器板）；研究稿 `research/knowledge-editor.md` |
| `lead`（root） | 方向/任务、阅读两书、主协议、来源、索引、压缩/交叉修正、验证/安装/冒烟 | `SKILL.md`（5,282 字符，description 412/500）、`references/sources.md`、`rule-index.md`（生成）、`assets/templates/layout-review-report.md`、`README.md`/`SOURCES.md`/`CHANGELOG.md`/`VALIDATION.md`、`tools/`、`BOOK-NOTES.md`、最终整合 |

## 3. 最终库的事实

- 规则分册 23 个：`references/rules/*.md`，总计 229 条，P0 37 / P1 186 / P2 6；各册 6,408–7,363 字符（读取预算内）。
- `SKILL.md`：5,282 字符；`description` 412 字符；`rule-index.md` 4,150 字符；`sources.md` 4,675 字符。
- 静态 QA：`tools/validate_skill.py` PASS；0 error；13 条非阻断提示均为部分分册接近 7,400 上限的小建议。无未定义规则 ID、无坏链接、无未完成占位文本。
- DSH：`0.3.0-rc.3`；项目级 `.dsh/skills/pcb-design` 与用户级 `~/.dsh/skills/pcb-design` 与源逐文件 SHA-256 一致（27 文件）；session catalog 更新显示 `pcb-design`；`skill({name:"pcb-design"})` 成功加载并返回正确 Base directory。
- 参考书：S-ADI（PDF 页引用）与 S-BA（章节/印页），两书关键校准落入 THM/CUR/PWR/PDN/EMC/PKG/DFM/ANA/RF/EVAL 等；标准官方入口核验日 2026-12-17，所有限值/认证均保留人工/实验室确认边界。
- 评测：16 个真实感场景（含 DC-DC 特征、AGND/DGND、跨分割、E-Pad、差分、USB-C、晶振、RF、RS-485、载流、热过孔、测温、拼板、市电隔离、信息不足），4 smoke；Lead 冒烟 skill 3.9474/4 vs baseline 2.9583/4（n=4、单 judge；差异主要来自市电安全边界；baseline 其余三题 3.83–4.0），正式对照尚未跑，不得宣称统计提升。
- 风险/未决：无真人 PCB 专家签字；16 题是开发集、无 holdout；两书页码由抽取文本核对（原书版本/OCR需人工复核）；未对真实板做仿真/实测；标准文本未购买/未通读，不能据此合规。

## 4. 关键团队共识（最终规则所体现）

- 硬约束、器件 datasheet/参考设计、板厂能力、安规与实测证据高于经验口诀；规则先问“是否适用”。
- 反对“每脚 100 nF/容值越多越好”“SW 铜皮越小越好”“电感下必须挖空”“大电流都上热风焊盘”“AGND/DGND 永远分割”“星型接地万能”“差分必须等长/不能换层”“查表/电流密度给出万能线宽”“热过孔越多越好”“90°必烧断”“DRC 0 = 可投板”等简化。
- 有帮助但谨慎：条件化示例、老经验值需标来源/适用；有疑问则给分支、待验证与验证方法，不编造数值/标准/工具结果。
- 安全优先：市电/高压/危险能量/隔离由合格工程师+认证器件+结构+实验室/认证机构确认；AI 不签核、不提供绕过安全来实现“投板”的步骤，同时提供安全替代（如用已认证 12V/3A 适配器/模块，仅做低压侧）。

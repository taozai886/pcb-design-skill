# Changelog

## v1.1.0 — 2026-12-18

规则内容更新：针对“丝印碰撞”和“焊盘安全距离”规则不够明确/缺失的反馈，补强 `dfm-fabrication.md`。

- **`DFM-05` 重写并改名**为“丝印碰撞与可读性：不压焊盘/露铜/孔槽/板边/本体；位号、极性与版本装配后可见”。明确丝印与焊盘、阻焊开窗（含扩张）、测试点、Fiducial、金手指、过孔/孔、槽/V-cut/邮票孔/连接桥、板边、器件本体/屏蔽罩/连接器/线缆插拔包络不得碰撞/被裁切/被遮；丝印间不叠字、不压位号/极性；字高线宽/离障碍间隙取本 fab 与 assembly 最严值；新增丝印 Gerber 与铜/开窗/钻孔/板框叠加、3D 遮挡和首件可读性验证。
- **新增 `DFM-11 [P1]` 焊盘安全距离**：异网 pad↔pad/走线/过孔/铺铜取最严间距；**同网焊盘仍须满足 fab 的焊盘间/阻焊桥/防锡桥最小间距，不得零间隙或叠盘**；pad 到 NPTH/PTH/孔/槽/V-cut/邮票孔/板边、器件本体/courtyard/屏蔽罩/螺钉/散热器/探针/Fiducial keepout 均纳入；高压 pad 回引 safety-isolation；无通用 mm/mil，取 fab/assembly 能力与安规/结构输入；并给 DRC/Gerber 叠图/首件/AOI/X-ray/切片验证。
- `SKILL.md` 路由表加入“丝印碰撞/焊盘安全距离”触发词；`references/rule-index.md` 自动重生成；DFM 分册 11 条规则、7,366 字符。
- 计数：**230 条规则（P0 37 / P1 187 / P2 6）**、规则正文 162,953 字符；静态 QA **PASS，0 error**，14 条非阻断提示均为部分分册接近 7,400 字预算；`SKILL.md` 5,294 字符（SHA-256 `86395a61b98a98e931a889ca47cd0cff3453002797a30cfc5742958edb6399c5`）。
- 新增了规则，但**未新增/修改评测 case，也未重跑 smoke**；`evals/` 的 4 个 smoke 数据仍属 v1.0.0，不能视为对新增两条规则的覆盖证明。
- 发布物：`pcb-design-1.1.0.zip`（可安装 bundle）、`pcb-design-skill-v1.1.0.zip`（完整源包）；GitHub Release `v1.1.0` 为最新。

## v1.0.1 — 2026-12-18

文档与分发修订，**规则内容与 v1.0.0 相同**（23 册、229 条，未改规则 ID/正文）。

- **README 改为 Agent 通用**：先写“让 Agent 安装”（可直接复制给 Agent 的自安装提示、Claude Code / Codex / GitHub Copilot 的官方 skills 目录约定、手动安装与无自动 skill 机制的 fallback），再写“这个 skill 可以做什么”（五类用法、覆盖领域、依据与边界）。不再以特定运行时命名安装方式和入口。
- 新增可与官方文档对照的兼容性说明；诚实标明仅在真实 Agent 运行环境完成过加载/smoke，其他客户端未逐一实机测试。
- 发布物重命名去掉运行时前缀：可安装 bundle 为 `pcb-design-1.0.1.zip`，完整源包为 `pcb-design-skill-v1.0.1.zip`；`tools/build_dist.py` 与 Release 资产同步。旧 v1.0.0 Release 已撤下（tag/commit 历史保留），避免带运行时前缀的旧资产名称继续出现在 Releases 页。
- 没有新增/修改规则、评分或 smoke 数据；`VALIDATION.md` 记录复验结果。

## v1.0.0 — 2026-12-17

初始交付，面向 **PCB 布局规则** 的 DSH skill（`name: pcb-design`）。本版本根据用户中途澄清聚焦布局规则：不做 EDA 软件操作教程/自动化，也不以流程台账替代规则；移除早期 ledger/EDA 方向草稿，仅保留其结构性经验（清晰判定、证据标签、停止条件）。

### 新增

- **主 `SKILL.md`**（5,282 字符，description 412/500 字符）：任务/阶段分诊、硬前提检查、按需路由、P0/P1/P2 与判定词、停止升级、输出契约、完整 23 分册路由表；实际在 DSH 0.3.0-rc.3 中目录发现并成功加载。
- **23 份小型规则分册 / 229 条规则**（P0 37 / P1 186 / P2 6，规则正文 161,995 字符，单册 6,408–7,363 字符）：
  - 放置与结构：`placement.md`（PLC 10）、`mechanical-connectors.md`（MEC 11）。
  - 叠层/信号：`stackup-return.md`（STK 11）、`highspeed-differential.md`（HSI 10）、`clocks-crystals.md`（CLK 10）。
  - 电源/热/载流：`power-converters.md`（PWR 11）、`decoupling-pdn.md`（PDN 10）、`thermal-layout.md`（THM 9）、`current-vias.md`（CUR 10）。
  - 接地/EMC/ESD/隔离：`grounding-emc.md`（EMC 9）、`io-esd-emi.md`（EMC 10）、`safety-isolation.md`（ISO 10）。
  - 走线/模拟/RF：`routing-basics.md`（RTG 9）、`rf-layout.md`（RF 11）、`analog-mixed-signal.md`（ANA 10）。
  - 制造/装配/测试/封装：`dfm-fabrication.md`（DFM 10）、`assembly-testability.md`（DFA 6 + DFT 5）、`footprints-packages.md`（PKG 9）。
  - 触发/协作/教学：`circuit-triggers.md`（CKT 11）、`priority-conflicts.md`（GEN 10）、`verification-review.md`（VER 8）、`myths-redteam.md`（MYTH 11）、`cases-coaching.md`（CASE 8）。
- **规则索引** `references/rule-index.md`：自动生成的前缀→分册映射、等级分布、P0 红线速查（4,150 字符）。
- **来源账本** `references/sources.md`：两本用户参考书的引用格式与条件化校准说明、官方核验入口、证据/升级纪律（4,675 字符）；另有项目级 `SOURCES.md`、`research/books/BOOK-NOTES.md`。
- **评审模板** `assets/templates/layout-review-report.md`：P0→P2 发现表、假设/未验证/升级/签核边界。
- **评测包** `evals/`：16 个自包含布局场景（含 4 个 smoke）、8 维 rubric（R1–R8）、一票否决项、盲评 judge prompt；不把阈值或预期当已实现提升；正式 baseline 尚未跑。
- **维护 QA** `tools/validate_skill.py`、`tools/skill_metrics.py`、`tools/pdf_outline.py`/`pdf_text.py`（仅研究读 PDF 用；不入 skill 安装包）；`tools/validate_skill.py --write-index` 通过：0 error。
- **研究归档** `research/`：15 位子智能体研究与审阅材料、两本书阅读地图、旧稿归档、团队报告（不安装）。
- **安装**：项目级 `.dsh/skills/pcb-design/` 与用户级 `~/.dsh/skills/pcb-design/` 已同步（如路径存在）；已验证当前 DSH catalog 更新及 `skill` 工具加载成功。

### 关键规则校准（节选）

- 开关电源：同步 Buck 热回路 = 输入高频陶瓷 + 上下管/续流（不含电感）；Boost 两侧热回路不同且 EN 不等于输出断开；SW 铜皮在 dv/dt 与载流/散热间权衡；电感下避开敏感反馈/控制线但完整地平面不无依据挖空；控制区、Kelvin、AGND/PGND 按 IC datasheet/EVB，不教条分地。
- 去耦/PDN：按有效容值、回路电感/封装/过孔与目标阻抗设计；不迷信“每脚 100 nF/容值越多越好”；注意并联反谐振与平面/层电容条件。
- E-Pad：复制铜/热通道、分区钢网、热过孔与填塞/可焊性须一起做，不默认裸焊盘一定接 GND；按封装/手册核验。
- 载流/温升：电流密度不是独立变量，不用单张 A/mm² 表或单孔 A 数；按实际电流/RMS、铜厚/截面、层、环境、允许温升、压降与热验证；热过孔价值取决于所接另一面铜/平面/散热器；过孔温度取决于父走线/连接铜；熔断方程有限且走线不当保险丝。
- 接地/EMC：默认连续参考与分区摆放；仅在特定大电流/强噪声/IC 需求下隔离并正确桥接；星型不是万能；高频回流沿最小电感路径；屏蔽罩需周边低感接地；TVS 先于串联滤波、泄放回路短粗；跨隔离栅不得随意加 TVS/普通电容/缝合。
- 安规：AI 不估算/放行爬电、电气间隙、耐压、试验等级或合规结论；只给输入清单、风险与合格人员/实验室边界；隔离带全层成立，仅认证桥接件可跨。
- 高速/时钟/RF/模拟：按边沿/传播/预算而非名词定规则；参考连续与换层回流为先；等长/紧耦合/端接条件化；晶振短回路与负载电容回路；RF 天线 keepout/馈线/匹配/最终外壳验证；Kelvin、Guard、热耦合/环境测温反向布局。
- DFM/DFA/DFT：厂规优先、不编造通用最小值；DRC 通过 ≠ 可制造 ≠ 可装配 ≠ 可测；拼板分板应力、细间距/E-Pad、测试点可达/夹具/首件。
- 冲突/误区/评审：安全/法规/机械/制造硬约束与证据优先；冲突不静默折中；豁免记录范围与残余风险接受；DRC/仿真不签核，未验证≠通过，未覆盖不编规则号。

### 校验与已知限制

- `tools/validate_skill.py --write-index`：**PASS**，229 规则，0 error，13 条非阻断提示（均为部分分册接近 7,400 字预算，无其他警告）。
- 评测包尚未做正式 baseline/skill 多模型对照或 holdout；Lead 完成 4 个 smoke 的独立候选 + 匿名单 judge 冒烟（skill 均值 3.9474/4 vs baseline 2.9583/4；差异主要来自市电安全边界 case，余三题 baseline 也强），详见 `evals/smoke-report.md`，仅作开发期回归信号，不宣称整体提升幅度。
- 所有标准距离/限值/认证与器件/板厂数值均须项目核验；无真人 PCB 专家签字；书页基于用户提供 PDF 抽取，OCR/印次差异以原书章节主题核对。

### GitHub 发布 — 2026-12-17

- 公开仓库：<https://github.com/taozai886/pcb-design-skill>（Public，MIT）。
- 新增 `.github/workflows/validate.yml`：push/PR 时以 Python 3.12 重跑 `tools/validate_skill.py --write-index`、确认 `rule-index.md` 无 diff、打印规则统计。
- 新增 MIT [`LICENSE`](LICENSE)、`.gitignore`、`.gitattributes`；README 的安装/克隆/Releases 链接已改为仓库通用写法；个人本机路径已从公开文档与研究中清理，参考书原始抽取文本和临时解密依赖不随仓库分发。
- GitHub Release `v1.0.0` 曾附带可安装的 `pcb-design-1.0.0.dsh-skill.zip` 与完整源包 `pcb-design-skill-v1.0.0.zip`；v1.0.1 起由通用命名的 Release 取代，v1.0.0 tag 保留为历史。

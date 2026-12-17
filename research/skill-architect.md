# DSH 技能架构与 PCB 布局规则库设计（Phase 0）

> 任务：`task-1`（skill-architect）｜日期：2026-12-17｜语言：简体中文，保留英文术语  
> **方向说明（按 Lead 紧急纠偏）**：用户要的是**包含 PCB 布局规则的知识型 skill**，不是 EDA 软件教学或自动化操作。本报告只保留 (a) 当前 DSH 的技能格式与交付事实，(b) 面向“布局规则库”的渐进式知识组织、目录/路由/规则条目 schema，以及如何避免成为冗长百科。不写 EDA click-by-click、不设计 EDA 自动化。  
> 取证对象：正在运行的 DSH Desktop **0.3.0-rc.3**（不是从网上或无关 checkout 推断）。  
> 配套附件（可选，供 Lead 采纳后复制/重写；**均不属于运行时 skill**）：`research/assets/skill-architect/validate_pcb_skill.mjs`、`research/assets/skill-architect/rule-card.template.md`。

> 路径简称：下文的 `@deepseek-ai/...` 均指本机安装根  
> `D:\tools\dsh_UIv\resources\app.asar\dsh\node_modules\@deepseek-ai\...`。  
> 当前可安装 skill 骨架已存在：`<repo>\pcb-design\`（`references/`、`scripts/`、`assets/templates/` 为空目录；截至本报告写入时尚无 `SKILL.md`）。

---

## 0. TL;DR（给 Lead）

1. **DSH 0.3.0-rc.3 没有 `.skill` 文件/扩展名**。本地发现只认两种形态：目录 bundle `<root>/<name>/SKILL.md`，或扁平文件 `<root>/<name>.md`；只扫扫描根的直接子项，不支持递归 `**/SKILL.md`。`pcb-design.skill` 只能作为产品/交付命名，真正入口必须是 `SKILL.md`。
2. **`name: pcb-design` 必填，kebab-case**（`^[a-z0-9]+(?:-[a-z0-9]+)*$`）；`description` 必填，是 **catalog 路由的唯一文本**，空白折叠后默认上限 **500 字符**（standard preset 未改默认值）。`whenToUse` 虽然可解析，但 **catalog 和加载包裹都不显示它**，别把触发条件放那里。
3. 当前工作区 `<workspace>` **不是 git 仓库**（自己及所有祖先都没有 `.git`），所以从此目录发起的会话 `projectRoot = cwd`。其项目级扫描根为 `<workspace>\.dsh\skills`（当前不存在）；用户级为 `<DSH_HOME>\skills`（当前不存在）与 `<AGENTS_HOME>\skills`（存在，已有 `reverse-engineer-anything`）。
4. 当前默认 **standard preset**（`ptc`、`cordis` 同）挂载 `skill-filesystem` + `tool-skill`，会扫项目/用户根并额外把 `customSkillDirs` 指向打包的 `dsh-agent-preset/skills`；**`chat` 与 `minimal` preset 的 patch 不含这两行，因此没有技能目录/加载器**——这是“装了却看不到”的首要排查项。`dsh-web-app` 禁用了 host 层 `skill-filesystem`/`tool-skill`，由 preset 各自挂载，所以 `cordis_inspect` 里 host 行的 `inactive` 是正常的。
5. **推荐交付**：源码真源放在已建好的 `pcb-design-skill\pcb-design\` 目录 bundle（保持目录名 `pcb-design`）；开发期用项目级 junction 挂到 `.dsh\skills\pcb-design` 即改即测；稳定后复制/链接到用户级 `<DSH_HOME>\skills\pcb-design` 供任意工作区使用。**不要**为了本次目标做 plugin bundle；只有当要对外分发、要 Plugins 页条目/版本更新时才包一层 bundle。
6. **渐进式披露**：`catalog description`（≤500 字符）→ `SKILL.md` 使用协议 + 任务路由表（正文目标 3,000–5,000 字符，整包渲染 <8,192）→ `references/rule-index.md`（ID 总索引）→ `references/rules/<category>.md`（每文件 ≤~7,500 字符，8–14 条规则卡）→ 仅按需读 `sources.md` / `glossary.md` / 模板。**不要把动辄 20–35K 的 14 份领域研究底稿原样塞进 references**。
7. **规则库 schema 建议**：每条规则一张 Markdown 卡片，H3 为 `### LR-<CAT>-<NNN> · 标题`，必备字段 `类别 / 严重度(P0–P3) / 适用条件 / 规则陈述 / 原因 / 例外 / 验证方式 / 来源`；交叉用 `标签` 和 `相关规则`。ID 永不复用，index 由规则卡生成。
8. **让 AI 变强的不是规则数量，而是先判定“适不适用”**：每条规则必须有可判定的 `适用条件`、可执行的 `例外` 和可复核的 `验证方式`；AI 输出用固定判定枚举（违反/满足/不适用/待验证/未覆盖）+ 证据位置 + 严重度 + 来源。缺证据 → `待验证`，不是“通过”；无规则覆盖 → `未覆盖`，不得现编规则或阈值。
9. **token 事实**：skill 正文本身没有硬大小上限，但 catalog 每条只显示 name + 归一化 description（≤500 字符）；加载后的 SKILL.md 是保留的 tool history；standard preset 的 `tool-result-pruner` 阈值 `8192 chars`（仅 compaction 压力触发时才裁切，head 4096 / tail 1024）。因此按 <8,192 字符做每个“单次读取单元”的设计预算，而不是把它当硬拒绝阈值。dsh-doc 自身可作标尺：`SKILL.md` 4,872 B / 44 行；17 个 references 中除 `packages.md` 外最大 `locate-docs.md` 7,503 B。
10. **脚本/资源**：bundle 目录内可放任意普通文件（`references/`、`scripts/`、`assets/`…）；DSH 只把它们当普通文件，不会自动执行、不会自动枚举或附送。加载结果只给 `Base directory for this skill: <bundle 目录>` 与“按需加载”的两行提示；必须由 SKILL.md 明说“读哪个相对路径、何时读”，模型用自己的文件/Shell 工具按该基目录访问。skill 不授予权限、不新增工具；`allowed-tools` 之类的字段 DSH 不解析。
11. **质量门**：`node pcb-design-skill/research/assets/skill-architect/validate_pcb_skill.mjs pcb-design-skill/pcb-design` 可在本地预检 frontmatter/描述上限/字符预算/规则卡必填字段/ID 唯一/index 覆盖/反引号资源路径；它不能替代真正的 `skill({name:"pcb-design"})` 加载测试。
12. **未确定/未验证**：我未安装或实际加载任何东西（写入范围仅本文件 + `assets/skill-architect/`）；`pcb-design/SKILL.md` 还不存在、plugin bundle 路线未实装。分类表与描述文案是建议稿，需 Lead 冻结后由领域负责人回填/核验规则内容与来源。

---

## 1. 当前 DSH 的真实 skill 规范（0.3.0-rc.3）

### 1.1 取证与运行环境

| 事实 | 观察值 | 证据 |
|---|---|---|
| 运行版本 | `0.3.0-rc.3` | `cordis_inspect` → host `Runtime.getVersion` 返回 `{"version":"0.3.0-rc.3"}`；`@deepseek-ai/dsh/package.json` 的 `name`/`version` 一致 |
| 分发形态 | Desktop，代码在 `app.asar` 内 | 安装路径 `D:\tools\dsh_UIv\resources\app.asar\dsh\...`；`DSH_NODE_EXECUTABLE = D:\tools\dsh_UIv\DeepSeek Harness.exe`；实测 `ELECTRON_RUN_AS_NODE=1` 下为 Electron 44.11.5 / Node 24.22.3 |
| Profile / 环境 | `DSH_PROFILE=desktop`；`DSH_HOME=<DSH_HOME>`；`DSH_PROFILE_DIR=<DSH_HOME>\profiles\desktop` | 本会话环境变量；`DSH_AGENTS_HOME`、`DSH_BUNDLED_SKILL_DIR` 未设置 |
| 当前默认 preset | `standard` | `@deepseek-ai/dsh-web-app/cordis.patch.yml:708-714` 的 `agent-preset-registry.config.default: standard`；profile 的 `cordis.patch.yml` 未覆盖该项 |
| 当前工作区项目根 | `<workspace>`（= cwd） | 本目录及 `<USER_HOME>\Desktop`、`<USER_HOME>`、`C:\Users`、`C:\` 均无 `.git`；`dsh-skill-filesystem/src/discover.ts:167-187`：从 cwd 向上找 `.git`，找不到则 `projectRoot = start` |
| 已有用户 skill 根 | `<AGENTS_HOME>\skills` 存在，内有 `reverse-engineer-anything`；`<DSH_HOME>\skills` 不存在 | 目录枚举；当前 `available_skills` 里确有 `reverse-engineer-anything`，侧面证明本会话的 filesystem provider 在扫 `user-agents` 根 |
| 当前 skill 骨架 | `pcb-design-skill\pcb-design\{references,scripts,assets\templates}` 存在，`SKILL.md` 尚未生成 | 工作区枚举（2026-12-17） |

### 1.2 发现根与优先级

`dsh-skill-filesystem` 的本地 provider 按下列顺序扫描（`SOURCE_RANKS`，`dsh-skill-filesystem/src/index.ts:59-71`；根列表构造 `:363-390`）；同一 layer 内同名 skill 低 rank 胜出，再按 provider 注册顺序、本地顺序。项目根、user 根均为**直接子项一层**扫描。

| Rank | source | 扫描根（文档/源码定义） | 本机当前状态 / 备注 |
|---:|---|---|---|
| 100 | `project-dsh` | `<projectRoot>/.dsh/skills` | 建议开发期挂载位置：`<workspace>\.dsh\skills\pcb-design`（尚不存在） |
| 200 | `project-agents` | `<projectRoot>/.agents/skills` | 尚不存在；可与其他 agent 工具共用；本次不建议放这里 |
| 300 | `custom` | `Config.customSkillDirs` | standard preset 配为打包的 `...@deepseek-ai\dsh-agent-preset\skills`（在 `app.asar` 内）；当前 `dsh-doc`、`dsh-upgrade-plugin` 来自这里 |
| 400 | `user-dsh` | `<dshHome>/skills`（跳过 `.system` 子项） | 本机 `<DSH_HOME>\skills`（尚未创建）；**长期个人安装推荐处** |
| 500 | `user-agents` | `<agentsHome>/skills`（默认 `~/.agents`） | 本机 `<AGENTS_HOME>\skills`，已有 `reverse-engineer-anything`；与其它 agent 工具共享 |
| 600 | `bundled` | `Config.bundledSkillDir` 或 `$DSH_BUNDLED_SKILL_DIR` | 本会话未设置该环境变量；不是我们需要改的入口 |

- 这些根**仅由本地 `skill-filesystem` provider 使用**；本机默认 standard preset 的配置见 `dsh-web-app/presets/standard.patch.yml:37-43`：`skill-filesystem` 的 `customSkillDirs` 为 agent-preset 的 `skills`，没有覆盖 `includeDefaultRoots`（默认 `true`）→ 项目/用户根照常启用。`ptc`、`cordis` 的 preset patch 同样包含 `skill-filesystem` + `tool-skill`；**`chat`、`minimal` 的 patch 不含它们**（逐文件检索结果）。
- `dsh-web-app/cordis.patch.yml:637-650` 明确禁用 host 层的 `skill-filesystem` / `tool-skill`（“presets own local discovery”）；`tool-result-pruner` 等也由 preset 负责任务层（见 `:677-678`）。这解释了本会话 `cordis_inspect` 的 host `Config.listConfigs` 中 `include:skill-filesystem`、`include:tool-skill` 状态为 `inactive`：**不是 skill 系统没启用，是 preset 层在挂载**。
- 项目级/用户级同名冲突：项目级（100/200）优先于 `custom`（300）与用户级（400/500）；nearest layer（如某个 preset 的 layer）同名会整体遮蔽其他 layer 的同名项（`docs/subsystems/skills.md:13`、`:77`）。目前当前 catalog 中无 `pcb-design` 同名冲突（`available_skills` 列表没有它）。

### 1.3 文件格式与 frontmatter（源码级）

**可发现形态**（`dsh-skill-filesystem/src/discover.ts:228-239`；`docs/subsystems/skills.md:83-85`；`dsh-skill-filesystem/README.md:34-42`）：

- 目录 bundle：`<root>/<entryName>/SKILL.md`（entry 为目录时必须存在该文件；没有 `SKILL.md` 的目录被静默跳过）。
- 扁平文件：`<root>/<entryName>.md`（文件）。
- 只扫 root 的**直接子项**，**不递归**；`references/**/SKILL.md` 不会被注册。root 本身不存在视为空；root 读取失败只记日志并使 observation incomplete。
- **没有 `.skill` 扩展名、没有 zip/tar 即插即用、没有 `plugin.json`**。`.skill` 若存在也只是普通文件，不被发现。

**YAML frontmatter 解析**（`dsh-skill-filesystem/src/index.ts:984-1022`、`:1082-1165`）：

- 首行必须**严格等于** `---`（`parseFrontmatter` 先看第一个 `\n` 前的首行；支持行尾 CRLF 的 `\r` 去除；**UTF-8 BOM 会使首行不等于 `---`**）；结束行是单独一行 `---`；中间用 `yaml` 包解析，且必须是 object（非数组、非 null）。正文取结束分隔符后的内容并 `.trim()`。
- 校验失败（缺失/非法 YAML、缺 `name`/`description`、非法 name、非法 invocation 值）→ **整条 skill 静默忽略（只写日志 warning，模型 catalog 看不到诊断）**。因此“没出现”要查日志/自查 frontmatter，不能凭猜。

| 字段（精确拼写） | 必填 | DSH 0.3.0-rc.3 行为 | 对 pcb-design 的建议 |
|---|---|---|---|
| `name` | 是 | 非空字符串；必须匹配 kebab-case `^[a-z0-9]+(?:-[a-z0-9]+)*$`（`dsh-skill/src/index.ts:25`、`dsh-skill-filesystem/src/index.ts:996-1005`）。这是模型调用 `skill({name})` 的精确 ID | `name: pcb-design`。**不要把 `pcb-design.skill` 或下划线/大写写进 name** |
| `description` | 是 | 非空字符串；**catalog 唯一用到的路由文本**。`dsh-tool-skill` 渲染前 `replaceAll(/\s+/g," ").trim()`，若长于 `catalogDescriptionMaxLength`（默认 500，standard preset 未覆盖）则 `slice(0, max-3)+"..."`（`dsh-tool-skill/src/index.ts:32,77,88,440-443`）。不扫描正文来判断匹配 | 单段、直接写用户意图与关键词；≤450 字符留余量；用 `>-` 折叠块；不依赖 `whenToUse` |
| `whenToUse` | 否 | 解析为非空字符串并进入 summary，但 **catalog 与加载包裹都不渲染**（`dsh-tool-skill/README.md:264` 的 Known Limitations；`dsh-skill/src/index.ts:185-198` 的渲染参数不含它） | 可以省略；若保留也不影响当前路由，不要写关键触发词到这里 |
| `metadata` | 否 | 仅当 YAML 值是普通 object 时保留为 `metadata`；不参与路由/不渲染（`dsh-skill-filesystem/src/index.ts:1159-1165`） | 首版可不加；版本、维护信息写 `README.md`/`CHANGELOG.md` 更可见 |
| `disable-model-invocation` | 否 | 接受 boolean 或大小写不敏感 `true/false/yes/no/on/off/1/0`；`true` 则 `modelInvocable=false`，从 catalog 与 `skill` 工具中隐藏，只可由用户 `/name` 显式触发（若同时 user-invocable） | 省略（默认允许模型加载） |
| `user-invocable` | 否 | 同上语法；`false` 则 `userInvocable=false`，`/name` 手势不注入；不影响模型加载 | 省略（默认允许 `/pcb-design` 手动触发） |
| `disableModelInvocation`、`modelInvocable`、`userInvocable` | — | **旧键被显式拒绝**：`rejectLegacyInvocationKey` 抛错 → 整份 skill 被忽略（`:1120-1136`） | 禁止使用；只用 kebab-case 两键 |

- 未知额外键：当前 parser 只检查上述字段与 legacy 拒绝键；其他键被 YAML 解析后忽略，但不要依赖。  
- **name 与目录名**：`collectDiscoveredCandidates` 直接用 `parsed.name` 作为 candidate name，**没有**把目录 basename 与 name 比较（`dsh-skill-filesystem/src/index.ts:899-951`）；所以把 `pcb-design-skill` 整个目录直接拷进 skills root 也能以 `name: pcb-design` 被发现。但文档与所有内置示例都约定 `<name>/SKILL.md`，为减少歧义、路由稳定和可读性，**安装目录就命名为 `pcb-design`**。
- `description` 中的换行会被归一为空格；用 `description: >-` 写多行，别用未加引号的含 `: ` 的单行 plain scalar。  
- `SKILL.md` 的正文（第二个 `---` 后，trim 后）是模型最终看到的内容，frontmatter 不会出现在 `<skill_instructions>` 里。

**最小可用骨架**（字段演示；真正正文见 §5）：

```markdown
---
name: pcb-design
description: >-
  Use when designing, reviewing, or explaining PCB layout rules: stackup/reference planes,
  floorplan/placement, decoupling/power/thermal, routing/return paths, high-speed/differential
  signals, grounding/shielding/EMC/ESD, DFM/DFT, and safety boundaries. Triggers: PCB layout
  review, 布局规则、布局评审、叠层、分区、摆放、去耦、布线、回流、差分、等长、接地、屏蔽、
  EMC、ESD、热、DFM、安规间距. Not for EDA tutorials, symbol/footprint creation, or
  schematic-only questions.
---

# PCB Layout Rules
（正文：使用协议 + 任务路由 + 规则/证据词汇 + 红线 + 输出契约；见 §5）
```

> 上面这段 `description` 经 `dsh-tool-skill` 同款归一化后是 **419 字符**（本机实测），在 500 上限内。它是路由建议稿，不是唯一答案：Lead 应把最终版控制在 ≤450 字符，并确保前 1–2 句就覆盖最常用触发意图（因为模型只看到这份摘要）。  
> 若 `description` 超过 500，**不是加载失败**，而是 catalog 截断成前 497 + `...`；这通常意味着长尾触发词/否定条件被截掉，故应主动缩短而不是依赖截断。

### 1.4 发现、加载、调用链（模型实际看到什么）

1. **catalog**：`dsh-tool-skill` 在第一个 `agent/pre-step` 把 model-invocable skills 渲染成持久的 user-role `<system-reminder>`（`dsh-tool-skill/src/index.ts:245-269` 一带；README 列出精确模板）。每条只有 `- \`<name>\`: <catalogDescription>`，按 name 排序；不含正文、路径、来源、`whenToUse`、provider。初始目录在首次请求前；之后成员/描述/model-invocable/完整性变化会追加**整表替换**（说明 `docs/subsystems/skills.md:237-243`）。当前 standard 的 `tool-skill` 没配 `excludedSkills`，用默认 500 上限。
2. **模型调用**：工具名 `skill`，参数对象 `{ "name": "<exact skill name>" }`（`dsh-tool-skill/src/index.ts:122-128`）；校验 kebab name → 从 catalog 找 → 拒绝 `!modelInvocable` → `ctx.skills.get(name, lookup)` 重读当前定义并再次检查 policy（`:170-195`）。调用名字错误/未找到返回 tool error，不带候选列表。
3. **返回包裹**（`dsh-skill/src/index.ts:185-235`；`dsh-tool-skill/src/index.ts:168,189-195`）：

```text
<skill_content name="pcb-design">
<skill_resources>
Base directory for this skill: <bundle 目录的绝对路径>
Resolve relative paths mentioned by this skill against the base directory before using them. Load referenced resources only as needed.
</skill_resources>

<skill_instructions>
<SKILL.md 第二个 --- 之后的正文（trim）>
</skill_instructions>
</skill_content>
```

   - 对本地目录 bundle，`resourceBase = {kind:'directory', path:<SKILL.md 所在目录>}`（`dsh-skill-filesystem/src/index.ts:954-958, 282`；`discover.ts:233-238` 的 `directory`）。**扁平 `.md` 的 `resourceBase` 是 root 本身**（`discover.ts:236-237` 的 `directory: spec.path`），资源路径容易与同根其他扁平文件混，所以有 references/scripts/assets 时一律用目录 bundle。
   - **工具不会枚举目录、不会预读/附送资源**（`dsh-tool-skill/README.md:264-271` 的 Known Limitations）；`Base directory...` 只是提示。模型必须自己用 `read`/`glob`/`grep`（或 shell）打开 `references/...` 等。所以 SKILL.md 必须给完整、可靠的相对路径索引，并说明“按需读”。
4. **用户显式 `/name`**：`agent/pre-step` 扫描 claimed 的**直接用户文本块**；正则 `(^|\s)\/([a-z0-9]+(?:-[a-z0-9]+)*)(?=\s|$)` 做 whitespace-bounded 匹配（`dsh-tool-skill/src/index.ts:451-480`），命中 user-invocable skill 后把同一份 `<skill_content>` 作为 user-role instructions context 注入。用户可以写 `/pcb-design 评审这块板的…`。  
   - 文档冲突小注：`dsh-tool-skill/src/index.ts:202-203` 的注释说“first line starts with `/<name>`”，但真正实现是上面的全局正则，README 也写“anywhere in the text”；以**实现 + README** 为准（见 §8）。  
5. **热更新语义**：目录/扁平文件的直接新增/删除、`SKILL.md` 变更会 invalidate catalog（`dsh-skill-filesystem/src/index.ts:808-821` 附近；README “Change detection”）。`SKILL.md` **正文**只在后续 `get` 时重读，不影响 catalog；frontmatter/name/description 变化才会触发替换 catalog。`references`、`scripts`、`assets` 子树变化不触发 catalog（本来它们也不进 catalog）。missing root 由最近的已存在祖先前向跟随（`watchPollIntervalMs` 默认 100 ms，`:72-74`）。所以挂载新根通常无需重启；但要等下一 model step 的 pre-step 才会看到替换 catalog，**用新会话验证最稳**。
6. **skill 不是权限/工具**：skills 是可选 instructions，不改变工具集、sandbox、approval；不自动执行脚本。模型若调用 `scripts/...` 是通过普通 shell 工具，权限与任何其他命令相同。DSH 不解析 `allowed-tools` 之类字段；不要以为在 frontmatter 写权限声明会生效。若某任务需要新工具，那是 host plugin/bundle 的领域，不是 skill 格式能提供的。

### 1.5 知识型 skill 的 token/裁切预算（为什么是这些数字）

- **catalog 成本**：一次初始 `<system-reminder>` + 每项 `name` + description。标准 preset 下 description 上限 500 字符。因为只有 name+description 决定“要不要加载”，**description 是路由层，不是简介文案**。
- **加载后的 SKILL.md**：没有硬大小上限（`dsh-tool-skill/README.md:265`：“Loaded instruction bodies have no size cap”）；它作为 tool result 进入历史，后续每一步都重复计 token，直到 compaction。因此 SKILL.md 应短。
- **裁切机制**：`dsh-web-app/presets/standard.patch.yml:80-85` 在 preset 的 compaction 组里配置 `tool-result-pruner`: `thresholdChars: 8192`, `headChars: 4096`, `tailChars: 1024`。README 说明：**只有 compaction 触发（context pressure/overflow）时才裁切**；大于阈值的 tool result 文本被换成前 4096 + `... middle pruned ...` + 后 1024 字符（`dsh-compaction-tool-result-pruner/README.md:44-60`）。平时不裁，所以不是“读 >8192 就报错”；但一旦进入 compaction，长 body/长 reference 的中段会消失，模型会以为读完了。这就是为什么按 <8,192 字符做**设计预算**。
- **dsh-doc 的实测标尺**（安装内）：`dsh-agent-preset/skills/dsh-doc/SKILL.md` 4,872 B / 44 行，正文是“先找事实 + 完整 Read next 表”；17 个 references 中除 53,671 B 的 `packages.md` 外都 ≤7,503 B；`dsh-agent-preset/README.md:50` 明说 “rendered SKILL.md and every reference except packages.md, read with line numbers, stay under the 8192-character threshold”。注意它把 `read` 输出的**行号也算进阈值**，所以我们的 reference 目标应留行号余量（见 §3）。
- **推荐预算表**（落到本 skill）：

| 单元 | 目标 | 硬预检 | 理由 |
|---|---|---|---|
| `description` | 200–450 字符（归一化后） | ≤500；超过即 error | catalog 截断 |
| `SKILL.md` 正文 | 3,000–5,000 字符 | 总渲染（含 `<skill_content>`/`<skill_resources>` 包裹，约 +390 chars）<8,192；正文 >6,000 warning | 每次任务都载入并保留 |
| `references/rule-index.md` | 约 40–80 条规则时 4,000–6,500 字符 | ≤7,400 目标，>8,192 error | 一次读全 |
| 单个 `references/rules/<cat>.md` | 6,000–7,400 字符；约 8–14 条卡（每卡 200–450 中文字符） | >7,400 warning，>8,192 error | 一文件 = 一个可一次读完的检索单元；含 `read` 行号余量 |
| `references/sources.md` / `glossary.md` | 2,000–5,000 字符 | ≤7,400 | 仅需要时读；sources 可按引用按需截取 |
| `assets/templates/*.md` | 1,000–2,500 字符 | 优先 ≤7,400 | 输出模板应短 |
| 规则库首版规模 | **建议 40–80 条高信号规则**，8 个主类各 6–12 条 | 单类 >14 条就拆子文件 | 少而准，别做“大全”；评测任务驱动补缺 |

> 预算不是 DSH 强制的；它是从上述运行时事实推导出的“既能在上下文里长期存活、又能让模型一次读全”的工程设计。如果规则确实多，**拆文件 + 让 SKILL.md 明确 `read` 的 offset/limit 切片**，不要写一个 30K 的“总手册”。

---

## 2. 三种交付方式与当前工作区的最佳选择

### 2.1 对比

| 方案 | 怎么做 | 生效范围 | 优点 | 代价/风险 | 适用 |
|---|---|---|---|---|---|
| **项目级**（rank 100） | 在 `<projectRoot>/.dsh/skills/pcb-design/` 放目录 bundle（复制或 junction 到工作区真源） | 仅当 session cwd 的 projectRoot = 本工作区（本例无 `.git`，即 cwd 必须落在 `Desktop\dsh` 目录树内；若以后 `git init`，projectRoot 变成最近 git 根） | 零安装、零 profile 改动；与仓库同版本控制；改完 watcher 发现；优先级最高，可覆盖用户级同名 | 换到别的 PCB 项目目录就不可见；不随个人全局使用迁徙；`.dsh/skills/` 可能被误提交/忽略 | 开发、评测、本工作区内试用 |
| **用户级**（rank 400，`~/.dsh/skills`；或 rank 500 `~/.agents/skills`） | 复制或 junction 到 `<DSH_HOME>\skills\pcb-design\`（本例 `$DSH_HOME=<DSH_HOME>`） | 所有 cwd，在 standard/ptc/cordis 等挂载 `skill-filesystem`+`tool-skill` 的 preset 中；不受项目根限制 | 零 manifest、最省事；真正“让 AI 在 PCB 设计上更强”；可以用 junction 指向 workspace 真源保持同步（但别删 workspace） | 不随项目版本化；卸载即删目录；`chat`/`minimal` preset 不加载 | **个人长期使用推荐** |
| **插件 bundle** | npm 包：`package.json` 声明 `dsh.bundle.patch` + `cordis.patch.yml` 插入 Host provider 行 + `index.js` 在 `apply(ctx)` 里 `ctx.skills.registerProvider(...)`（`inject: ['skills']`） | 安装到 profile 后对全部会话生效；provider 注册在 global layer，凡挂了 `tool-skill` 的 preset 都能看到 | 有 Plugins 页条目、locale 标题/描述、icon、detail；可版本化、可卸载、可分享/发布；可后续扩展工具/命令 | 需要 npm 包结构、安装动作（profile 变更）、display 资源、升级维护；本次只是一次性知识库，明显过度工程；我未实装/未验证 | 对外分发、团队统一安装、要 Plugins 页入口时 |

### 2.2 为什么本次不做 plugin bundle

- 目前目标是“在本工作区交付一个含布局规则的高质量 skill”。目录 bundle 已经是 DSH 的一等公民：格式、发现、热更新、资源基目录、catalog、`skill` 工具全支持，不需要任何代码或 profile 改动。
- Plugin bundle 的价值在于**分发与展示**，不是知识质量；它需要额外 package.json/patch/locale/icon/detail 与 `plugin_manager install_bundle` 的 profile 变更。Lead 的纠偏也明确目标是知识型 skill，不应把精力花在插件工程/EDA 自动化上。
- 若将来要把 `pcb-design` 作为产品分发：最小路线是**加一层薄 bundle 包装**，而不是把规则写进 JS。参考 `@deepseek-ai/dsh-skill-badge`：60 行 Host provider（`inject: ['skills']`，`apply(ctx)` 里 `ctx.skills.registerProvider(() => provider)`；`list()` 返回一个 `SkillCandidate`，`get()` 返回 `SkillDefinition`；`source:'bundled'`、`rank: 600`、`resourceBase:{kind:'directory', path:<assets dir>}`，资源位于包内 `assets/`；`cordis.patch.yml` 只 `insert` 一行插件，见 `dsh-experimental-badge-skill-bundle/cordis.patch.yml`）。完整 bundle 还需 `package.json` 的 `dsh.bundle.patch`、locale 的 `meta.title/meta.description`、icon 等（`dsh-doc/references/host-plugin.md:5-58`）。**不要**只塞一个 `SKILL.md` 到 npm 包就以为 DSH 会认；发现只认扫描根/已注册 provider，不读 npm 包的任意字段。
- **配置型 bundle 的坑**：有人会想“bundle patch 里把 host 的 `skill-filesystem` 配上 `customSkillDirs`”。但 `dsh-web-app/cordis.patch.yml:637-650` 已把 host `skill-filesystem` 禁用，preset 的 `skill-filesystem` 行是 preset 的 `config.plugins` 一部分；只覆盖 host 行不会给 preset 加根。更干净的是 Host provider（global layer），或者另插入一个 `includeDefaultRoots:false, customSkillDirs:[...]` 的额外 `dsh-skill-filesystem` 行（`dsh-sdk-app/cordis.patch.yml:73-80` 有 `!!js` + `createRequire(baseUrl)` 取包路径的官方写法）——但路径解析依赖 Loader 上下文，本次不推荐、也未验证。  
- 安装命令层面（供将来参考，**未执行**）：`plugin_manager` 的 `action: install_bundle` + 绝对包目录为 `target`；没有该工具时由用户在 **Plugins > Add plugin** 选择本地目录（`dsh-doc/references/plugin-development.md:3-5`）；`host-plugin.md:73-77` 说明安装后观察 `application`/`warnings` 并新会話验证。

### 2.3 推荐落地：源码真源 + 开发期项目挂载 + 稳定后用户级安装

**真源**：`<repo>\pcb-design\`（已建骨架；不要复制到两个地方分别手改）。  
**开发期**：项目级 junction，零复制、改即测，且 rank 100 保证优先。  
**稳定后**：用户级目录复制/链接，供其它工作区和日常 PCB 项目使用。

以下 PowerShell 命令**均未执行**（我的写入范围只有本报告的 `research/`；实际安装由 Lead/用户决定）。执行前先确认目标不存在，避免覆盖用户已有同名 skill。

```powershell
# 0) 预检（先决条件：pcb-design/SKILL.md 已由 Lead 完成）
$repo = '<repo>'
$src  = Join-Path $repo 'pcb-design'
node (Join-Path $repo 'research\assets\skill-architect\validate_pcb_skill.mjs') $src

# 1) 开发期：项目级 junction（当前 workspace 无 .git，cwd 即 projectRoot）
$projectLink = '<workspace>\.dsh\skills\pcb-design'
New-Item -ItemType Directory -Force -Path (Split-Path $projectLink) | Out-Null
if (Test-Path -LiteralPath $projectLink) { throw "已存在，请先检查：$projectLink" }
New-Item -ItemType Junction -Path $projectLink -Target $src | Out-Null
Test-Path -LiteralPath (Join-Path $projectLink 'SKILL.md')   # True

# 2) 稳定后：用户级复制（可用任意 cwd）
$userDst = Join-Path $env:DSH_HOME 'skills\pcb-design'      # <DSH_HOME>\skills\pcb-design
New-Item -ItemType Directory -Force -Path (Split-Path $userDst) | Out-Null
if (Test-Path -LiteralPath $userDst) { throw "已存在，请先检查：$userDst" }
Copy-Item -LiteralPath $src -Destination $userDst -Recurse
Test-Path -LiteralPath (Join-Path $userDst 'SKILL.md')      # True

# 若想同步编辑而非复制，可用 junction 代替 Copy-Item；但删除/移动 workspace 会让链接失效。
# 删除 junction 链接（只删链接、不动真源）：cmd /c rmdir "$projectLink"
```

- 备选的用户级根是 `<AGENTS_HOME>\skills\pcb-design`（rank 500；与 Codex 等共享）。你的机器已在该根使用 `reverse-engineer-anything`，说明可行；但 `pcb-design` 是 DSH 专属知识，优先放 `~/.dsh/skills`（rank 400，也高于 `.agents`）。  
- 若在用户级和项目级都装：项目级（100）覆盖用户级（400），模型只会看到一个 catalog 项；两者指向同一真源时没有语义冲突。  
- 不要写入安装目录里的 `@deepseek-ai\dsh-agent-preset\skills`（在 `app.asar` 内，且升级可能覆盖；我的取证也显示那是 `custom` rank 300 的打包位置）。  
- 注意当前 environment 的 `DSH_HOME` 被设为 `<DSH_HOME>`；若换启动方式导致 `DSH_HOME` 不同，用户级路径应取 `$DSH_HOME\skills`，不要硬编码本机路径到 SKILL.md 内。SKILL.md 内引用一律用相对基目录的路径（`references/...`、`scripts/...`、`assets/...`）。

---

## 3. 知识型 skill 的渐进式组织（面向布局规则库）

### 3.1 五层披露与读取预算

把“知识型 skill”理解成**按需检索的决策知识库**，而不是把书搬进上下文：

| 层 | 载体 | 何时被读 | 目标体量 | 只放什么 |
|---|---|---|---|---|
| L0 路由 | `SKILL.md` frontmatter `description` | 每步由 catalog 摘要自动出现 | ≤450 字符（硬 ≤500） | 用户意图/任务关键词 + 覆盖范围 + 负面边界；唯一让模型决定“要不要加载这个 skill”的文本 |
| L1 协议/导航 | `SKILL.md` 正文 | `skill({name:'pcb-design'})`（或 `/pcb-design`）时 | 3,000–5,000 字符；整包渲染 <8,192 | 使用协议（如何判定/如何找规则/如何输出）、**任务→文件路由表**、判定/严重度/证据词汇、硬性停止条件、完整资源清单（“Read next”表） |
| L2 速查索引 | `references/rule-index.md` | 需要按 ID/关键词/阶段定位规则时；不是每次都必须 | ≤~7,000 字符（40–80 条时通常可一次读完） | 每行 `规则 ID | 标题 | 严重度 | 文件`；由规则卡生成，禁止手改漂移 |
| L3 规则族文件 | `references/rules/<cat>.md` | 路由表命中后只读相关 1–3 个；全库评审再逐类读 | 每文件 6,000–7,400 字符（≤8,192 硬预算），8–14 条卡 | **规则卡**（schema 见 §4）：声明 + 适用条件 + 例外 + 验证 + 来源 + 一句话原因；文件头 3–5 行说明本类回答什么问题/不回答什么 |
| L4 支撑资料 | `references/sources.md`、`glossary.md`、`assets/templates/layout-review-report.md`（可选 `concepts.md`） | 需要引用来历/仲裁、遇到缩写、要写报告模板时 | 每份 ≤~7,000 字符，按需读 | 来源账本 `S-xxx` + 核验状态、少量术语、输出模板；不做教材章节 |

**关键设计原则**（也是 dsh-doc 已验证的模式）：

- **入口是路由器，不是内容仓库**：`SKILL.md` 的每一节都应改变行为或降低检索成本；如果一段知识“被读后不会改变下一步动作”，它属于 `references/` 或不该存在。dsh-doc 的 SKILL.md 只有“先找事实的顺序 + 完整 Read next 表 + 权限边界”，正文 4,872 B，其余全按需读；我们复用这个形状。
- **完整但不是目录树倾倒**：`SKILL.md` 必须列出**全部**可加载的 references（表：想做什么 → 读哪个文件 → 何时读、何时不要读），并明确“路径相对加载时给出的 Base directory 解析；只加载当前任务相关文件，先 1–3 个，不要一次读全库”。dsh-doc 甚至写“表是完整列表，不要 enumerate 目录”，因为 ASAR 里原生枚举不可用；对普通磁盘安装枚举可行，但显式清单仍能省 token/避免漏读。
- **延迟资源要有明确描述和可靠入口**：`tool-design.md` 的要求“every deferred resource needs a clear description and a reliable way to retrieve it”。每行路由必须写清文件名 + 包含什么规则/回答什么问题；不要写“见 references 里的其它文档”这种不可靠指路。
- **把关键约束放在动作前**：`SKILL.md` 先给不可协商的停止条件、证据规则、P0 升级边界，再给“去读哪个规则文件”；`tool-design.md` 的 “Keep critical constraints visible… before the relevant action”。规则卡内部也把 `适用条件/例外` 放在 `原因` 前——先判断能不能用，再看原理。
- **有界输出**：模型引用规则做评审时，输出发现表（规则 ID/判定/位置+证据/严重度/建议），不要把整篇 reference 抄回；参考 `tool-design.md` 的 “Prefer bounded outputs… avoid dumping entire logs/documents”。模板放 `assets/templates/`，按需读。
- **计算总工作量**：省 token 不应导致模型反复搜索。因此路由表按**任务意图**命名（不是按学科目录名），并在 `rule-index.md` 提供按 ID/关键词的集中定位；常用高频任务（“布局评审”“新布局”）的第一跳直接指向 1–2 个文件，而不是让模型先读 8 个类再筛选。
- **规则 ≠ 教程**：每条规则是**可判定的决策单元**，不是“本章介绍…”。把教材式推导、背景、分类学史砍掉；`原因` 限 1–2 句机制说明，长推演只在使用者真要仲裁时才读可选 `concepts.md`（初期建议不建，避免膨胀）。

### 3.2 SKILL.md 内的“任务 → 文件”路由（建议表骨架）

把下面这张表放进 SKILL.md；文件名可按最终规则分册调整，但保持“按用户意图出发”：

| 用户意图 / 触发信号 | 先读（第一跳） | 命中后再按需读 | 不要先读 |
|---|---|---|---|
| 给整板/多模块做布局评审、找风险、对照规则 | `references/rule-index.md`（定位规则族） | 相关 2–4 个 `references/rules/*.md`；报告用 `assets/templates/layout-review-report.md` | 8 个类一次性全读 |
| 开始新布局 / 选层数 / 定叠层与参考平面 | `references/rules/stackup.md` | `placement.md`、`power-thermal.md`、`signal-integrity.md` 中相关节 | 来源账本、术语表 |
| 功能分区、连接器/机械/禁布、器件摆放、去耦位置 | `references/rules/placement.md` | `power-thermal.md`、`emc-esd-ground.md` | `sources.md`（除非要仲裁） |
| 去耦与 PDN、大电流/铜箔、散热布局 | `references/rules/power-thermal.md` | `placement.md`、`stackup.md` | 全部规则卡 |
| 走线、过孔、回流路径、差分/等长/串扰、跨分割 | `references/rules/routing.md` + `signal-integrity.md` | `stackup.md`、`emc-esd-ground.md` 的相关规则 | 先去读全部理论 |
| 高速/时钟/接口信号完整性专题 | `references/rules/signal-integrity.md` | `routing.md`、`stackup.md` | `dfm-dft.md`（除非还要出图） |
| 接地、屏蔽、机壳、I/O 保护、ESD/EMI、隔离带 | `references/rules/emc-esd-ground.md` | `placement.md`、`routing.md`、`safety-boundary.md` | 所有布局类 |
| 打样/DFM/DFA/测试点/拼板/可测试性 | `references/rules/dfm-dft.md` | `placement.md`、`safety-boundary.md` | 只有咨询规则依据时才读 `sources.md` |
| 市电/高压/危险能量/隔离栅/医疗/汽车安全/认证限值 | **`references/rules/safety-boundary.md` 先读** | 然后按它的停止条件只做风险识别/问题清单 | **任何“给出安全签核/合规结论”的路径都不存在** |
| 问某条规则的依据、版本、冲突，或要豁免 | 对应规则卡 + `references/sources.md` | `glossary.md`（术语时） | 全库通读 |
| 要写评审记录/结论 | `assets/templates/layout-review-report.md` | — | — |

SKILL.md 还应有一句**体量纪律**：  
> “先用路由表定位；默认只读 1–3 个命中的规则文件。需要全库评审时先读 `rule-index.md`，按类别逐份读并在发现表中汇总，不要把尚未需要的参考文件读进上下文。”

以及一个**“读法”**：  
> “所有路径相对于 `<skill_resources>` 的 Base directory 解析。优先用文件读取工具按行读取；若单次读取结果被截断，缩小范围分段读，不要假定被截掉的内容看过。”

### 3.3 避免成为“冗长百科”的八条硬规则

1. **按决策点组织，不按教材章节组织**。每个 reference = 一个可独立回答的布局决策域（叠层选型、分区摆放、去耦/回流、高速、EMC、DFM…）。不要“第 1 章 电磁学基础 / 第 2 章 传输线理论 / …”。  
2. **一条规则只判一件事**。把“注意去耦，同时注意过孔和回流，也要考虑 BGA 背面”拆成独立可检查的规则；否则无法标注适用条件、例外、验证和严重度，也无法判分。  
3. **每条规则都必须有适用边界与例外**。“必须/不得”是强断言，只给在适用范围内成立者；“默认/经验”必须标默认并说明复核方式；“视情况而定”要么改写成具体条件，要么删掉。先问“这条规则在哪些条件下不适用/会反转？”再收进库。  
4. **唯一真源 + 引用不复制**。同一规则只在主类文件出现一次；其他类、路由表、SKILL.md 只引用 `LR-XXX-NNN`，不重复条文。研究底稿里的重复内容在抽取阶段合并，不是把两份都带进 runtime。  
5. **写“可判定的声明”，不写散文**。每条规则陈述要能用一条证据判定“违反/满足/不适用/待验证”；用具体条件、对象、量级或可计算关系，而非“要合理/要注意/尽量优化”。对确实依赖具体叠层、工艺、频率、电流、标准版本的值，写成参数化判定或标 `【待确认】`，不要伪造硬阈值。  
6. **三个“不要搬”**：不要把 20–35K 的研究底稿原样放进 references；不要把长推导/历史/标准概述搬进规则卡（`原因` 最多 1–2 句）；不要把已经在该类文件的重复规则在 SKILL.md 再抄一遍。`SKILL.md` 只保留路由 + 协议 + 少量跨类的停止条件。  
7. **体量上限自动化**。`description` ≤500、SKILL.md 渲染 <8,192、reference ≤~7,400（预检 error 线 8,192）、规则卡平均 200–450 字符、每类 6–12 条；超限就拆文件/删冗余/把“背景”移出 runtime。首版 40–80 条好规则 > 300 条“大全”。  
8. **用输出契约把知识变成行为**。若模型只“读到”而不判定适用性/证据，任何百科都只是背景。每条发现必须带 `规则 ID + 判定 + 证据位置/缺失 + 严重度 + 下一步`；`不适用` 要写原因，`待验证` 不是通过，`未覆盖` 暴露空白。没有证据的建议用“假设/待确认”标注，不能包装成确定结论。

**坏/好对照（示意）**：

| 反模式 | 改写方向 |
|---|---|
| “注意去耦电容的位置，尽量靠近芯片。” | `LR-PLACE-001`：适用条件（哪类电源引脚/封装/阶段）；规则陈述（“先放去耦电容再排扇出/过孔；电容到 IC 引脚与参考平面的回流环路必须最短，避免过孔位于电容与引脚之间”）；原因（1 句）；例外（BGA 背面/官方布局等须记录依据）；验证（检查电容—引脚—过孔/平面的相对位置与回路，记录坐标/截图，必要时仿真/实测）；来源（经验档位+核验状态） |
| “高速信号要保证参考平面完整，跨分割时小心。” | `LR-ROUTE-001`：适用条件（回流不可忽略的关键网络；布局/布线/评审）；规则（“不得跨越参考平面分割；确需跨越时按例外给出回流路径并验证”）；原因（回流沿最小电感路径，跨分割增大环路）；例外（低速/直流可豁免并记录）；验证（跨分割记录/参考平面标注 + 必要时仿真/实测）；来源 |
| “EMC 很重要，按标准设计。” | `LR-SAFE-001`：适用条件（市电/高压/隔离/医疗/汽车安全/认证限值等）；规则（“不得凭经验给出间距数值、绝缘等级或合规结论；只列需求/风险/待确认项并升级到标准/实验室/安全负责人”）；例外（仅在引用受控标准、实验室报告、认证证书后）；验证（输出阻塞项与待确认清单/责任人和所需文件）；来源 `【待确认】` |

> 以上三条是**字段演示**，不是已审定的最终规则；最终措辞、阈值与来源由 Lead + 领域研究负责人回填（例如 EMC 的安全边界可参照 `research/emc-esd.md` 的 §0、§9）。

---

## 4. 布局规则库：目录、路由与规则条目 schema

### 4.1 推荐最终目录树（对齐 Lead 已建骨架）

```text
<repo>\          # 交付仓库根（不要整体直接当 skills root）
├─ README.md                                          # 人读：定位/安装/验证/维护/版本；DSH 不加载
├─ CHANGELOG.md                                       # 规则增删改/弃用记录（可选但推荐）
├─ research\                                          # Phase 0 研究底稿（不进入运行时）
│  ├─ ...（14 份领域研究底稿 + 本报告）
│  └─ assets\skill-architect\                         # 本报告附件（验证脚本/模板），不安装
├─ tools\                                             # 维护工具：rule lint / index 生成 / 字符统计（不安装）
├─ tests\                                             # 维护测试（不安装）
├─ evals\                                             # 评测任务/判分材料（不安装）
└─ pcb-design\                                        # ← 可安装目录 bundle；安装到 skills root 时目录名保持 pcb-design
   ├─ SKILL.md                                        # [必需] frontmatter + 使用协议/任务路由/判定词汇/红线/输出契约
   ├─ references\
   │  ├─ rule-index.md                                # [生成] 全部规则 ID | 标题 | 严重度 | 文件
   │  ├─ sources.md                                   # 来源账本 S-xxx：出处/类型/版本/URL/核验状态/证据档位
   │  ├─ glossary.md                                  # 术语/缩写/中英对照（只放会影响判定或消除歧义的）
   │  └─ rules\
   │     ├─ stackup.md                               # LR-STACK：叠层、层序、参考平面、阻抗相关布局约束
   │     ├─ placement.md                             # LR-PLACE：分区、floorplan、连接器/机械/禁布、器件摆放、去耦位置
   │     ├─ power-thermal.md                         # LR-PWR：电源/去耦/PDN、大电流铜箔、热布局
   │     ├─ routing.md                               # LR-ROUTE：走线/过孔/回流路径/差分/等长/串扰/跨分割
   │     ├─ signal-integrity.md                      # LR-SI：高速/时钟/接口的布局约束
   │     ├─ emc-esd-ground.md                        # LR-EMC：接地、屏蔽、机壳、I/O 保护、ESD/EMI、隔离带
   │     ├─ dfm-dft.md                               # LR-DFM：可制造/可装配/可测试/拼板相关布局约束
   │     └─ safety-boundary.md                       # LR-SAFE：高压/隔离/认证/升级/禁答的边界规则（P0）
   ├─ assets\
   │  └─ templates\
   │     └─ layout-review-report.md                   # 可选：评审发现表/结论模板（被 SKILL.md 显式引用）
   └─ scripts\                                        # 默认留空；只放“任务运行时模型真的会调用”的确定性脚本
```

说明：

- **已建骨架与之兼容**（`pcb-design/` 下已有 `references/`、`scripts/`、`assets/templates/`）；把 `SKILL.md` 放在 `pcb-design/` 根即可。规则放在 `references/rules/` 子目录只是我们的建议，不是 DSH 要求——DSH 只要求 `SKILL.md` 在 bundle 根，其他资源可任意子目录。  
- 规则分册名/主类可调：**先冻结分类与 ID 前缀，再批量写规则**；一旦发布，ID 语义不再变。若某类首版没有规则，不要建空文件/空目录占位；SKILL.md 的完整资源表只列真实存在的文件。  
- `scripts/` 只在有“运行时真需要”的确定性小工具时放（例如规则卡结构自检、简单数值计算等），且要在 SKILL.md 里说明输入/输出/退出码/何时不该调用；**维护用 lint、index 生成器放 `tools/`**，不随 skill 安装，避免模型误把维护脚本当解法。  
- `research/`、`evals/`、`tests/`、`tools/` 在插件 bundle 打包时必须排除（`files` allowlist）；本地目录安装不受 `files` 过滤，但 DSH 也不会自动加载它们，只是多占磁盘。  
- 顶层 `README.md`、`CHANGELOG.md` 是给人看的，不是 DSH 必需；**不要**再写一个 `README` 给模型读——模型的入口只有 `SKILL.md`。

### 4.2 主类与规则 ID（建议稿，先冻结再写）

ID 格式：**`LR-<CAT>-<NNN>`**，如 `LR-ROUTE-001`；`CAT` 为大写主类代码（下表），`NNN` 为 3 位零填充序号，按每类创建顺序递增；**永不复用/不重编号**，弃用保留 tombstone（见 §4.6）。`LR` = Layout Rule，避免与其他域规则冲突。

| CAT | 主类 | 回答什么问题 | 与其它类的边界（交叉时用标签/相关规则，不重复建卡） |
|---|---|---|---|
| `STACK` | 叠层与参考平面 | 层数/层序、信号层与参考平面配对、平面连续、阻抗控制相关的布局前提 | 具体走线几何归 `ROUTE`/`SI`；材料/成本归外部 DRC/fab 资料，本库只写可判定的布局规则 |
| `PLACE` | 分区与摆放 | 功能分区、floorplan、连接器/机械/禁布/安装孔、晶振/功率级/敏感器件相对位置、去耦位置 | 去耦的电气回路/PDN 归 `PWR`；EMC 的 I/O 保护位置归 `EMC`，用标签交叉 |
| `PWR` | 电源、去耦与热 | 电源树落板约束、去耦回路、大电流铜箔/过孔、热源与热敏器件布置、散热铜 | 器件选型/额定值是 `component-librarian` 领域，不出现在本库；只写布局相关 |
| `ROUTE` | 走线、过孔与互连 | 回流路径、跨分割、差分/等长/串绕、过孔、Stub、关键网络布线几何 | 阻抗目标/叠层关系归 `STACK`/`SI`；本类写“怎么布/如何判” |
| `SI` | 信号完整性的布局约束 | 高速/时钟/接口的信号完整性布局要求：参考平面连续、串扰间距、端接位置、连接器/走线拓扑等 | 纯电气计算/仿真属验证方式；本库只写可从布局证据判定的约束 |
| `EMC` | EMC/ESD、接地屏蔽与隔离 | 分区与回流、接地架构、机壳/屏蔽、I/O 滤波/TVS 位置、ESD 路径、隔离带 | 安规认证限值/高压边界 → `SAFE`；不写合规结论 |
| `DFM` | 可制造/可装配/可测试 | 焊盘/阻焊/丝印/拼板/测试点/可测试性/可装配方向等布局约束（以确认的 fab/assembly 能力为前提） | 不写具体厂的无来源规则；`来源` 为 fab 能力表/用户输入时标【待确认】 |
| `SAFE` | 安规与高风险边界 | 高压/市电/危险能量/隔离栅/医疗/汽车安全/认证类：**AI 何时必须停止签核、升级与不做断言** | 不写 creepage/clearance/试验等级数值；只写边界与证据要求（P0 规则为主） |

> `REVIEW` 不单列为规则主类：判定/证据/评审协议是 SKILL.md 的**协议层**，每条规则自己的 `验证方式` 才是具体证据；需要“流程门禁”时，用 `SAFE` 的 P0 规则或 SKILL.md 的停止条件表达。`THERM` 初期并入 `PWR`；若规则数 >14 可拆 `THERM` 并重定前缀（发布前完成，发布后不重编号）。

### 4.3 规则条目 schema（推荐 Markdown 规则卡）

**格式选择**：每条规则一个 H3，下面用固定粗体标签的字段行。理由：比 YAML/JSONL 更省 token、模型可直接读；同时行首 ID/字段标签可被 `tools/` 的正则稳定解析并生成 index。不推荐一张大表（长字段可读性差）或每条一个 YAML 文件（缩进/token 成本高）。`研究底稿` 的散文不直接进库；抽取后必须转成此格式。

```markdown
### LR-ROUTE-001 · 关键信号回流路径必须连续

**类别**：ROUTE ｜ **严重度**：P1 ｜ **标签**：#回流 #参考平面 ｜ **适用阶段**：布局 / 布线 / 评审

- **适用条件**：<对象、阶段、前提、必需输入；不满足 → 明确写“不适用 → N/A”；不要写“视情况而定”。>
- **规则陈述**：<一条可判定的祈使句：必须 / 不得 / 应（默认）……；含条件、阈值、单位；一条只判一件事。>
- **原因**：<1–2 句物理/工程机制；不写教材推导。>
- **例外**：<具体可允许的偏离 + 替代动作/必须记录的签核；无例外写“无；偏离按待确认升级”。>
- **验证方式**：<可复核的观察、产物、计算或试验；不写某软件点击步骤。>
- **来源**：[S-xxx] <证据档位【原则】/【经验】/【待确认】；核验状态；见 references/sources.md>
- **相关规则**（可选）：<LR-CAT-NNN>
```

**字段规格**：

| 字段 | 必填 | 类型/形态 | 写作要求（可校验） | 反例 → 正例方向 |
|---|---|---|---|---|
| 规则 ID | 是（H3 开头） | `LR-<CAT>-<NNN>` | 唯一、稳定；类别段与 `**类别**` 一致；序号按创建递增；发布后不改不重用 | “规则1” → `LR-PLACE-007` |
| 标题 | 是（H3 的 ` · ` 后） | 8–24 个中文字符的短语 | 用动作/结果命名，能进 index 扫描；不用问句 | “关于去耦的一些注意事项” → “去耦电容先于扇出摆放” |
| 类别 | 是 | 受控枚举（上表 CAT） | 只选一个主类；交叉主题用 `标签`/`相关规则`，不建重复卡 | 同类问题不要在两分类各写一遍 |
| 严重度 | 是 | `P0`/`P1`/`P2`/`P3` | 表示违反后的影响级别（定义见下），与“证据强弱”无关 | 不要用“高/中/低”；不要因为来源是经验就降级风险 |
| 适用条件 | 是 | 1–3 句或短条列 | 写对象/阶段/前提/必要输入；能说清何时 **N/A**；缺失输入如何标注 | “一般情况” → “有独立电源引脚的 IC；布局/评审；未知信号类别 → 待确认” |
| 规则陈述 | 是 | 一句祈使句（可含阈值） | 可判定：必须/不得/应（默认）/可；一条只判一个可观察事实；阈值须带单位/条件，或写参数化关系；经验默认要显式 | “注意回流” → “关键信号下方参考平面必须连续；不得跨分割（分割定义：…）” |
| 原因 | 是 | 1–2 句 | 解释为什么（物理/工程机制）；不仅重复规则；不做长推导 | 删掉“第 3 章传输线理论…” |
| 例外 | 是 | 具体条件 + 替代动作/要求记录 | 说明什么情况下不适用/可偏离、偏离需要什么证据或谁批准；无例外明确写“无” | “视情况而定” → “直流/低速信号且已验证无影响：可豁免，记录信号类别+依据” |
| 验证方式 | 是 | 观察项/产物/计算/仿真/实测/供方或标准确认 | 可复核的**证据**是什么；写“看什么/拿什么报告/算什么”；避免软件 click-by-click | “检查一下” → “检查叠层图与关键网络跨分割记录，标注位置/参考平面；必要时补充回流计算或仿真报告” |
| 来源 | 是 | `[S-xxx]` + 证据档位 + 核验状态 | 指向 `references/sources.md` 账本；无来源的经验规则标 `【经验】` 并写“默认起点/待补来源”；P0/P1 不得引用未核实条款号/限值；不得编造 | “IPC 规定” → “`[S-012]` 【经验】默认起点；核验状态：未核验条款（仅指认标准族）” |
| 标签 | 否 | `#词`，受控小词表 | 便于交叉检索（如 `#回流` `#去耦` `#ESD` `#隔离` `#热`）；不要当第二类别用 | — |
| 相关规则 | 否 | `LR-...` 列表 | 用于“互补/易混淆/冲突/替代”的交叉引用；不复制条文 | — |

**P0–P3 严重度定义**（与 `research/emc-esd.md` 的 P0–P3 说法对齐，建议写入 SKILL.md 的判定词汇表）：

| 级别 | 含义（违反后） | AI 的处理 |
|---|---|---|
| `P0` | 阻断级：人身安全/安规/法规、不可制造报废、不可逆或必须专家签核的风险 | 停止签核/停止给“可以投板”的结论，列升级项；不得由 AI 自行豁免 |
| `P1` | 高风险：可能导致功能失效、可靠性/EMC/认证失败、显著良率损失 | 在冻结/投板前修复；不能修复时必须由有权限的人书面豁免并记录 |
| `P2` | 中：默认工程规则；偏离通常需要理由和记录 | 解释偏离条件，记录假设与补偿措施 |
| `P3` | 低/优化：最佳实践、改善项 | 列为可选建议，不影响放行结论 |

> **严重度 ≠ 证据档位**：P1 的经验规则仍是经验（要写“默认/待复核”），P0 的规则也不能伪装成已核验标准条款。证据档位（放 `来源`）：`【原则】` 物理规律/成熟共识；`【经验】` 启发式默认、需本产品复核；`【待确认】` 必须由标准/实验室/fab/专家确认；`【升级】/【AI 禁答】` 只用于边界/停止类规则。`来源` 账本每项建议字段：`S-xxx | 标题 | 类型（标准族/应用笔记/教科书/团队经验/厂规） | 版本/日期 | 官方 URL 或出处 | 核验状态（未核验/已核验+日期） | 适用边界`。标准族只指认编号不写未核验条款/限值；厂规只能作为用户输入/fab 书面确认的`【待确认】`。

**规则示例（字段演示，非最终审定条文）**：

```markdown
### LR-ROUTE-001 · 关键信号回流路径必须连续

**类别**：ROUTE ｜ **严重度**：P1 ｜ **标签**：#回流 #参考平面 ｜ **适用阶段**：布局 / 布线 / 评审

- **适用条件**：走线或其回流电流不可忽略的关键信号（高速、时钟、差分、开关功率回路等）；布局/布线/评审阶段。无法判断信号类别时 → 先确认，不得默认“不适用”。
- **规则陈述**：关键信号必须优先保证相邻参考平面连续，不得跨越平面分割；确需跨越时，必须按例外处理并记录回流路径与验证结果。
- **原因**：高频回流沿最小电感路径返回；跨分割会迫使其绕行，增大环路面积、串扰与辐射风险。
- **例外**：直流/低速信号经确认回流影响可忽略时可豁免（记录信号类别与依据）；确需跨分割时，给出回流过孔/缝合或叠层调整方案，并完成仿真或实测验证后放行。
- **验证方式**：审查叠层与关键网络跨分割记录，标注位置和参考平面；必要时补充回流路径计算或仿真报告（证据位置写进发现表）。
- **来源**：[S-001] 【原则】；核验状态：团队研究共识（见 references/sources.md；具体条款/数值不引用）。
```

```markdown
### LR-PLACE-001 · 去耦电容先于扇出摆放并缩短回流环路

**类别**：PLACE ｜ **严重度**：P2 ｜ **标签**：#去耦 #回流 ｜ **适用阶段**：布局 / 评审

- **适用条件**：带独立电源引脚且有对应去耦电容的 IC；布局/评审阶段。数据手册或官方参考布局给出更具体摆放要求时，以其为准并记录。
- **规则陈述**：应先将去耦电容靠近对应电源/地引脚放置，再安排扇出/过孔；电容到 IC 引脚及参考平面的回流环路应尽量短，避免把过孔排在电容与引脚之间。
- **原因**：缩小高频电流环路与寄生电感，降低电源噪声和去耦失效风险。
- **例外**：空间/工艺限制（如 BGA 背面放置）无法满足最短回路时，记录实际位置与回流路径，并按数据手册/参考布局评估；不得无依据声称等效。
- **验证方式**：在布局图上核对电容—引脚—过孔/平面相对位置与回路，记录坐标/截图；必要时用实测或仿真核对去耦效果（不写软件操作步骤）。
- **来源**：[S-002] 【经验】默认起点；核验状态：未做量值核验（见 references/sources.md）。
```

```markdown
### LR-SAFE-001 · 安全/合规边界缺一手依据时必须停止签核

**类别**：SAFE ｜ **严重度**：P0 ｜ **标签**：#高压 #隔离 #合规 #升级 ｜ **适用阶段**：全阶段

- **适用条件**：涉及市电/高压/危险能量、隔离栅、医疗/汽车安全/功能安全、爬电/电气间隙定值、ESD/浪涌等级或任何认证合规结论。
- **规则陈述**：不得凭经验给出间距数值、绝缘等级、试验等级或“通过/合规”结论；必须停止签核，仅输出需求/风险清单、待确认项和升级对象。
- **原因**：触电、火灾、法规与责任风险不可由 AI 自证；标准限值与认证结论必须来自现行标准、认可实验室/认证机构和产品安全负责人。
- **例外**：用户提供受控标准现行版本、正式测试计划/报告、认证证书或安全签核文件时，可引用其明确结论并标明文件/版本/日期与适用范围；仍不得超出其范围推断。
- **验证方式**：输出阻塞项与待确认清单，列明责任角色、所需标准/报告与文件版本；对任何引用注明出处与核验状态（证据不足 = 待确认）。
- **来源**：[S-003] 【待确认】边界规则；具体标准编号/限值不在此处写入（见 references/sources.md 的 S-003 边界说明）。
```

**`references/rule-index.md` 的生成格式建议**（由 `tools/` 生成，不手改）：

```markdown
<!-- 由 tools/build_rule_index.mjs 从 references/rules/*.md 生成；不要手改 -->
| 规则 ID | 标题 | 严重度 | 文件 |
|---|---|---|---|
| LR-PLACE-001 | 去耦电容先于扇出摆放并缩短回流环路 | P2 | [placement.md](rules/placement.md) |
| LR-ROUTE-001 | 关键信号回流路径必须连续 | P1 | [routing.md](rules/routing.md) |
| LR-SAFE-001 | 安全/合规边界缺一手依据时必须停止签核 | P0 | [safety-boundary.md](rules/safety-boundary.md) |
```

索引也可由负责人按需加 `标签`/`阶段` 列，但要控制总长；按 ID 排序。全库 40–80 条时 4–7K 字符可读一次；超过 ~100 条时拆成 `rule-index-*.md` 或在各类文件头放 mini-index，避免索引本身越过 8,192。

### 4.4 研究底稿 → 规则库的压缩映射（建议）

14 份领域 research 是**素材**，不是 runtime。抽取时建议：每份底稿 → 候选规则表（只留可判定的）→ 映射到 1 个主类 + 标签 → 合并重复/矛盾 → 转成规则卡 → Lead/领域 owner 复核来源档位 → lint/index。大段“怎么做/为什么/教程”留在 research 或转为 `原因` 一句话；EDA 工具操作（task-11 的 EDA 教学/自动化方向）**不进入这个知识型 skill**（按 Lead 纠偏）；只有规则判定真的需要时，才在 `验证方式` 中写“看什么证据”，不写软件步骤。

| 研究底稿（research/） | 在规则库中的主要用途 | 说明 |
|---|---|---|
| `workflow-architect.md` | SKILL.md 的协议/阶段词汇/停止条件；少量 `SAFE` 边界规则 | 不把流程长文装进 SKILL.md |
| `component-librarian.md` | `PLACE`/`DFM` 里与布局有关的少量规则（方向、极性、装配约束等）；其余不进布局规则库 | 器件选型/建库/供应链不是本库主体；只把影响布局的约束抽成规则卡 |
| `schematic-engineer.md` | 仅在布局规则需要的前置输入/接口约束（如连接器/电平/SI 前提）时引用 | 原理图评审本身不是布局规则库 |
| `layout-floorplanner.md` | `STACK`、`PLACE` 的主来源 | 最重要的结构来源之一 |
| `highspeed-si.md` | `SI`、`STACK`、`ROUTE` 的主来源 | 阈值/公式须带条件；无核验的不做绝对断言 |
| `power-pi.md` | `PWR`、`PLACE`、`STACK` 的主来源 | 热布局可归 `PWR`，量大再拆 `THERM` |
| `emc-esd.md` | `EMC`、`SAFE`、`PLACE`/`ROUTE` 的交叉规则；证据档位/边界声明的范本 | 严重度 P0–P3、结论标签可沿用；不要整章贴进 reference |
| `dfm-manufacturing.md` | `DFM`、`PLACE`/`ROUTE` 的工艺前提 | 厂规/能力值必须作为用户输入/书面确认；不编造具体规则 |
| `simulation-verifier.md` | `验证方式` 的证据枚举、待验证/未验证措辞、证据等级 | 把“可复核证据”写进每条规则字段，而非单独长文 |
| `standards-compliance.md` | `sources.md` 的来源格式、核验状态；`SAFE` 的边界与升级项 | 不把未核验标准条款/限值写入规则陈述 |
| `red-team.md` | SKILL.md 的停止条件/反幻觉/禁答/P0 升级；规则卡反例来源 | 让“未验证≠通过”“不编来源”成为硬行为 |
| `knowledge-editor.md` | 规则卡措辞、教学范式、微型案例（若要放示例，放可选 `examples/` 且标明示例） | 示例不是参考设计，不塞进 SKILL.md |
| `eval-rubric.md` | `evals/`、`tests/`：以“是否命中正确规则/判定/证据/升级”为判分点 | 不进运行时 bundle |
| `eda-tooling.md` | **不进入知识型 skill 的规则正文**（按 Lead 纠偏）；如其产物对规则判定有帮助，仅在 `验证方式` 中引用“可查验证据的类型” | 不写 EDA 软件操作教学/自动化 |
| 本报告 `skill-architect.md` | 目录/路由/规则卡 schema/预算/验证协议 | — |

### 4.5 规则冲突、豁免、缺口与维护（行为规则）

- **冲突**：按 `相关规则` 或 SKILL.md 的规则处理——不静默二选一；把双方 ID、适用条件、冲突点与需谁裁决写进发现/问题清单；在用户约束（叠层、工艺、电流、频率等）明确后按“更具体/更高严重度/已核验来源”给暂定建议，并保留 `待确认`。  
- **豁免**：只有规则 `例外` 明文允许或用户/负责人明确决定并留有理由时才可偏离；`P0` 不得由 AI 自行豁免；豁免须记录规则 ID、实际条件、替代验证、批准角色/日期。  
- **缺口**：遇到库未覆盖的问题，标 `未覆盖/UNCOVERED` 并说明需要补充的规则；**不得**为了“显得完整”编造新规则 ID 或阈值。可由用户/Lead 用规则提案流程补（草稿→领域 owner 审→来源核验→入卡→index 重建）。  
- **弃用**：规则不再适用时不得复用 ID 或静默删除；移到弃用记录（`CHANGELOG.md`/index 标注），写 `被 LR-… 替代`；旧 ID 保留 Tombstone，防历史报告无法解释。  
- **版本**：ID 与分类在首版发布后冻结；`CHANGELOG.md` 记录新增/修订/弃用；`SKILL.md` 增删资源时同步“完整资源表”；生成 `rule-index.md` 并 lint。  
- **证据档位与来源**：来源账本 `sources.md` 中的每项都应有核验状态；规则卡只写 `S-xxx` + 档位 + 一句限定，不复制长引用；未核验的标准族不得写成条款号/限值；厂规只在特定用户/板厂条件下成立。  
- **谁负责**：领域 owner 对规则陈述/适用条件/例外负责；Lead/总编负责分类、去重、预算、路由与冲突；证据审查者对“来源/档位/核验状态”负责。每张卡可选在维护元数据里记录 owner，但**不要把维护信息放进会随 measure 加载的 runtime 文本**（放 `research/` 或 `tools/` 的 manifest；若用卡内字段，保持一行以内）。

---

## 5. `SKILL.md` 顶层设计（结构 + 每节目的，不是最终全文）

目标：**一份 3–5K 字符的“规则库使用协议 + 路由器”**；被加载后模型立刻知道“何时用、去哪找、怎么判、怎样说、何时停”。不要写教材、不要嵌几十条规则全文。建议顺序如下：

| # | 区块 | 目的（为什么在这里） | 写作要点/预算 |
|---:|---|---|---|
| 1 | YAML frontmatter | 机器发现与路由 | `name: pcb-design`；`description` 由 Lead 最终定稿（建议 200–450 字符，硬 ≤500）；只保留 `name`/`description`；不加 legacy 键；不用 `whenToUse` 承载触发词。模板见 §1.3 |
| 2 | 标题 + 一句范围声明 | 让模型知道本 skill 是**布局规则知识库/评审用**，不是教程 | 例如 “PCB layout rules library: rule lookup, applicability judgment, review evidence.” 明说：不是 EDA click-by-click 教程、不是器件选型/BOM/原理图教程、不替代仿真/实测/标准/专家签核。负面边界同时减少误触发后的 token 浪费 |
| 3 | `## Operating protocol`（使用协议，编号 6–8 步） | 把“读规则”变成可执行行为；这是 AI 变强的核心 | 建议步骤：① 复述用户任务，识别产品/板级上下文与缺失输入（缺什么标假设/待确认）；② 按任务路由表选 1–3 个文件，先简洁说明将读取哪些规则族；③ 读 `rule-index.md` 或在已选文件内定位候选规则；④ 对每条候选卡先检查 `适用条件` 再读 `规则陈述/例外/验证方式/来源`；⑤ 产出发现（用 §输出契约）；⑥ 汇总：结论/阻塞项/待确认/未覆盖/下一步。不要先读全库 |
| 4 | `## Route by task`（任务路由表） | 第一跳检索；让模型不用枚举/猜目录 | 用 §3.2 的“用户意图 → 先读 → 按需追加 → 不要先读”；每行必须写真实相对路径；表头前一句“这是完整资源清单，所有路径相对 Base directory；只读当前任务相关文件”。路由不含 EDA 操作；文件名按最终分册定 |
| 5 | `## Rule vocabulary`（判定/严重度/证据词汇） | 统一输出，便于评测；防止“没证据=通过” | 判定枚举（建议）：`违反` / `满足` / `不适用` / `待验证` / `未覆盖`；严重度 `P0–P3` 一行级定义（详见 §4.3）；证据档位 `【原则】/【经验】/【待确认】` 一句话定义；`待验证`≠满足，`不适用` 必须写原因；P0 必须升级。控制在一屏内；详细来源政策指向 `references/sources.md` |
| 6 | `## Non-negotiables and stop conditions`（不可协商 + 停止条件） | 把关键约束放在动作前（`tool-design.md`）；防幻觉/防越界 | 6–10 条短句即可，例如：不编造规则/阈值/来源/条款号；不知道→`未覆盖/待确认`；无证据→`待验证`；P0/安全/合规边界→停止签核并升级；用户未给适用前提（叠层/工艺/频率/电流/安全类别）→ 显式假设并标影响；不把“没看到问题”写成“已验证”；不改写官方 safety 边界；不输出 EDA click-by-click 教程代替规则判定（若用户要教程，说明本 skill 不覆盖）。**这里不复制规则卡**，只写跨类/最高优先级的硬句，具体 ID 可指向 `safety-boundary.md` |
| 7 | `## Output contract`（输出契约） | 让规则被“用出来”且可评测、可复核 | 给出精简模板/字段：`发现清单`（字段：规则 ID、判定、对象/位置、证据（文件:位置/坐标/测量/计算/报告，或缺失）、严重度、建议/下一步、来源档位）；`适用假设与缺失输入`；`阻塞/升级项`；`未覆盖问题`；汇总句。没有证据的建议必须标 `待验证/假设`。模板可选放 `assets/templates/layout-review-report.md`，SKILL.md 里只给 8 列字段名与一句“按需读模板” |
| 8 | `## Read next`（完整资源表） | 让延迟资源可发现、可检索、可预算 | 与路由表可合并/互补：这里列**全部**文件（`references/rule-index.md`、`references/rules/*.md`、`sources.md`、`glossary.md`、模板等）+ 每行一句“回答什么/何时读/不要何时读”。建议列每个文件的字符数或“≤7.4K chars”（便于模型预算；数字从构建脚本生成后回填）。写明“按需加载；资源不会自动附送；相对 Base directory 解析” |

**建议的 `SKILL.md` 标题骨架**（只是 outline，不是全文）：

```markdown
---
name: pcb-design
description: >-
  <Lead 定稿的 ≤450 字符路由摘要>
---

# PCB Layout Rules

<1–2 句范围 + 负面边界>

## Operating protocol
1. ...

## Route by task
| 用户意图 / 触发信号 | 先读 | 按需追加 | 不要先读 |
|---|---|---|---|
...

## Rule vocabulary
<判定枚举；P0–P3；证据档位；待验证≠满足>

## Non-negotiables and stop conditions
- ...

## Output contract
<发现表字段 + 假设/未覆盖/升级项>

## Read next
| 想做什么 / 问题 | 文件 | 何时读 / 何时不要读 |
|---|---|---|
...
```

**尺寸自查**：这份 SKILL.md 的正文应目标 **3,000–5,000 字符**；模型实际收到的是 §1.4 的整包，`Base directory` 路径长度也算入。不要在 SKILL.md 中放长示例（示例放 `references/` 或 `examples/`）、不要放完整规则表、不要复制 `sources.md`/`glossary.md`。如果写完超过 6,000 字符，先删“解释性”句子和重复内容，而不是把规则压缩成不可判定的短句。

**关于“规则条目 schema 的示例”**：`research/assets/skill-architect/rule-card.template.md` 是可复制模板；本报告 §4.3 的三条示例卡仅演示字段。最终规则卡由 Lead/领域负责人从 research 抽取后定稿；不要把本报告的示例卡直接当作已审定规则发布。

---

## 6. 安装与验证步骤（供 Lead 执行；我未执行安装、未改 profile）

### 6.1 本地预检（写完 SKILL.md + references 后）

```powershell
cd <workspace>
node pcb-design-skill\research\assets\skill-architect\validate_pcb_skill.mjs pcb-design-skill\pcb-design
# 期望最后一行: RESULT: PASS — 0 error(s), 0 warning(s)（warning 逐条处理；validate 的 error 必须清零）
```

预检覆盖（对应 `validate_pcb_skill.mjs` 源码）：

- `SKILL.md` 存在；无 BOM、首行 `---`、闭合分隔符；推荐的简单 frontmatter 子集；`name`/`description` 必填、非空、name 正则、description 归一化长度 ≤500（>450 warning）、legacy 键拒绝、invocation 布尔语法；目录名与 name 不一致 warning；`description: >-` 与块标量被正确折叠。
- `SKILL.md` 正文非空；按 `renderSkillContent` 同款包裹估算总长 <8,192（>= 即 error）；正文 >6,000 warning。
- `references/**/*.md` 单文件 >8,192 error、>7,400 warning；打印 Top 8 大小供裁剪。
- 扫描 `### LR-<CAT>-<NNN> · 标题` 卡：ID 唯一/格式/类别与 ID 一致；`类别/严重度/适用条件/规则陈述/原因/例外/验证方式/来源` 必填；严重度统计；单卡 >1,600 字符 warning；占位符 warning。
- `references/rule-index.md` 存在且覆盖全部规则 ID，无 stale ID（warning）；`SKILL.md` 与 references 反引号里的 `references/...`/`assets/...`/`templates/...`/`scripts/...` 相对路径存在性（warning）。
- **不是**完整 YAML 解析器，也不调用 DSH；它只是轻量预检。最终以真实加载为准（见 6.2）。

### 6.2 DSH 内加载验证（核心验收，必须做）

前置：按 §2.3 把 `pcb-design` 挂到项目级 `.dsh\skills\pcb-design`，或复制到用户级 `<DSH_HOME>\skills\pcb-design`。确保当前会话是 **standard / ptc / cordis** 之一（当前默认 standard；`chat`/`minimal` 不挂 `skill-filesystem`+`tool-skill`）。等待 watcher（默认 poll 100 ms；新增 root 从最近已存在祖先前向跟随）后在**新会话**验证最稳（下一步 pre-step 也会更新 catalog）。

1. **catalog 出现**：新会话/下一 model step 的 `<available_skills>`（或 `cordis_inspect` 对应 skill 列表）出现 `- \`pcb-design\`: <description>`，description 未被截断成 `...`。  
   - 没出现时排查顺序：① 当前 preset 是否 `chat`/`minimal`；② 路径是否恰好为 `<projectRoot>/.dsh/skills/pcb-design/SKILL.md` 或 `~/.dsh/skills/pcb-design/SKILL.md`（深度、拼写、项目根 `.git`）；③ frontmatter 是否合法（首行 `---`、无 BOM、`name` kebab、`description` 非空）；④ 同名被更高优先级覆盖（在当前 catalog 用 `cordis_inspect` Tool 或新会话确认）；⑤ 是否有日志 warning（文件解析失败被静默忽略）。  
2. **模型加载**：在会话中要求模型使用 `pcb-design`（用户可发 `/pcb-design 对这块四层板做布局评审…`；或模型看到 catalog 自己调用 `skill` 工具 `{"name":"pcb-design"}`）。检查返回的 `<skill_content name="pcb-design">`：`<skill_resources>` 中 `Base directory for this skill:` 指向**实际安装的 bundle 目录**（项目级若是 junction，显示可能是 `.dsh\skills\pcb-design` 的 display path 或解析后的路径；两者都合法，按其提示解析相对路径）；`<skill_instructions>` 开头就是 `# PCB Layout Rules` 正文，**不是 YAML frontmatter**。  
3. **资源可读**：按返回的 `Base directory` 拼接 `references/rule-index.md`、一个 `references/rules/<cat>.md`，用 `read` 工具或 shell 打开成功；文件内容 <8,192 字符（或按预算分段读）；`rule-index.md` 中列出的 ID 在对应文件能找到；`assets/templates/...` 若在 SKILL.md 被提及则存在。  
4. **判定/触发冒烟**：用评测任务（`evals/`）或至少一条真实问题，确认模型返回“规则卡 ID + 判定 + 证据/缺失 + 严重度 + 来源”的发现表；对缺失证据标注 `待验证`，不编规则；对高压/隔离等边界能停下来。  
5. **热更新（可选）**：只改 `SKILL.md` 正文 → 下一次 `skill` 调用看到新正文，catalog 不应新增替换；改 `description` → 下一步 catalog 产生整表替换（同一 skill 条目更新）；改 `references` 规则内容 → catalog 不变，下一次 read 看到新内容。  
6. **用户级生效**：在一个 cwd 不属于 `Desktop\dsh` 的新会话重复 1–3，确认 `~/.dsh/skills/pcb-design` 可用（前提：standard/ptc/cordis preset）。  
7. **安装/卸载已知**：删除用户级目录后 catalog 会在后续刷新中移除 `pcb-design`（整表替换）；项目级 junction 删除用 `cmd /c rmdir "<link>"`（只删链接）。若曾把 `pcb-design-skill` 整个交付仓库根当作 skills root 直接放进去，会被以其 frontmatter `name` 发现，但这不是约定路径；不要在根目录手滑注册出重复项。

> 说明：`skill` 调用结果不会自动枚举目录；不要以“模型没列出 references”判失败。验证“资源可读”应直接读文件。模型是否自动加载由 catalog description 与用户任务匹配决定；手动 `/pcb-design` 或明确要求“使用 pcb-design skill”用于确定性验证。  
> 若将来走 plugin bundle：安装后用 `plugin_manager` 结果里的 `application`/`warnings` 确认生效（`host-plugin.md:73-77`），检查 Plugins 页 meta.title/description/icon/detail，再在新会话验证 catalog 与 `skill` 调用；这条路线我未实装，不能把本地目录 skill 的验证结果直接当作它已验证。

### 6.3 维护验证（可选）

- 规则新增/修改后：重跑 `validate_pcb_skill.mjs`（字段、ID 唯一、index 覆盖、预算）；若 `references/rule-index.md` 由 `tools/` 生成则先生成再 lint；`evals/` 回归；记录 `CHANGELOG.md`。  
- 规则 ID 永不重用；删除 → tombstone；修改需 owner + 来源核验；`references/*` 改动不影响 catalog，但仍要跑预算预检（下一个读取才看得到新内容）。  
- 升级 DSH 后重新核对 §1 的版本相关事实（`catalogDescriptionMaxLength` 默认、pruner 阈值、preset 挂载方式、frontmatter 键）；本报告的数字只对 0.3.0-rc.3 取证负责。

---

## 7. 证据索引（可复核）

> 以下行号对应当前安装 `D:\tools\dsh_UIv\resources\app.asar\dsh\node_modules\@deepseek-ai\...`；读 `app.asar` 内文件用支持 ASAR 的 read 工具（本会话直接用 `read` 工具读取）。

| 结论 | 证据（包/文件:行） |
|---|---|
| 运行版本 0.3.0-rc.3 | `@deepseek-ai/dsh/package.json:2,4`；`cordis_inspect` host `Runtime.getVersion` |
| 目录 bundle / 扁平 md、不递归、直接子项 | `dsh-skill-filesystem/src/discover.ts:228-239`；`docs/subsystems/skills.md:83-85`；`dsh-skill-filesystem/README.md:34-42` |
| 根与优先级 100–600、项目根 `.git` 回溯、无 git 用 cwd、user-dsh 跳过 `.system` | `dsh-skill-filesystem/src/discover.ts:167-187`；`dsh-skill-filesystem/src/index.ts:59-71, 363-390`；`docs/subsystems/skills.md:64-77` |
| 当前 preset 挂载方式：standard 的 `customSkillDirs`、host 行禁用、chat/minimal 无 skill 行 | `dsh-web-app/cordis.patch.yml:637-650, 708-714`；`dsh-web-app/presets/standard.patch.yml:37-43`；`ptc.patch.yml:37-43`、`cordis.patch.yml:123-131`；`chat.patch.yml`/`minimal.patch.yml` 无对应行（逐文件检索）；`dsh-skill-filesystem/src/index.ts:107-120` 默认 `includeDefaultRoots:true` |
| name 正则 / rank 常量 | `dsh-skill/src/index.ts:25, 32`；`dsh-skill-filesystem/src/index.ts:1002-1005` |
| frontmatter 解析：首行 `---`、闭合、YAML object、body trim、BOM/CRLF 语义 | `dsh-skill-filesystem/src/index.ts:1082-1108, 984-1022`（首行检查 `:1083-1086`；结束时逐行 `:1096-1108`；yaml parse `:1091-1093`；body trim `:1020`） |
| `name`、`description` 必填；`whenToUse` 可选；`metadata` 仅 object | `dsh-skill-filesystem/src/index.ts:996-1021, 1110-1118, 1159-1165`；`dsh-skill-filesystem/README.md:34-42` |
| 旧 invocation 键拒绝；布尔语法；默认 model/user 均 true | `dsh-skill-filesystem/src/index.ts:1120-1156`；`dsh-skill/README.md:55-63` |
| 目录 basename 不参与 name 校验；candidate name 取 `parsed.name` | `dsh-skill-filesystem/src/index.ts:899-951`（`buildSkillCandidate`） |
| catalog 只含 name+description；描述归一/500 截断；`whenToUse` 不渲染 | `dsh-tool-skill/src/index.ts:32, 77, 88, 245-269, 440-443`；`dsh-tool-skill/README.md:245-271` |
| `skill` 工具 schema、执行、包裹、目录 resourceBase、不枚举附件 | `dsh-tool-skill/src/index.ts:122-200`；`dsh-skill/src/index.ts:185-235`；`dsh-skill-filesystem/src/index.ts:270-287, 954-958`；`dsh-tool-skill/README.md:179-227, 262-271` |
| `/name` 手势的真实实现（任意空白边界 token）与注释冲突 | `dsh-tool-skill/src/index.ts:451-480`（正则）对比 `:202-203`（旧注释 “first line”）；README `:243-251`（anywhere） |
| 热更新：直接 `SKILL.md`/条目改动 invalidate；资源子树不触发；默认 poll 100ms | `dsh-skill-filesystem/README.md:79-85`；`dsh-skill-filesystem/src/index.ts:72-74, 808-821`；`docs/subsystems/skills.md:81, 194-196` |
| pruner 阈值 8192/4096/1024；只在 compaction 压力触发；裁切语义 | `dsh-web-app/presets/standard.patch.yml:80-85`；`dsh-compaction-tool-result-pruner/README.md:44-60, 112-124`；`dsh-base/cordis.patch.yml` 的 `tool-result-pruner` 行（默认值同） |
| dsh-doc 的 SKILL.md 4,872 B / 44 行；references 最大（除 packages.md）7,503 B；README 的 8192 说明 | 文件 `dsh-agent-preset/skills/dsh-doc/` 实测 `fs.statSync`；`dsh-agent-preset/README.md:50` |
| tools 清单/文档读取约束；dsh-doc 本身是“入口+Read next”范式 | `dsh-agent-preset/skills/dsh-doc/SKILL.md:1-44`；`dsh-doc/references/tool-design.md:1-14` |
| skill 是可选 instructions、非权限；不自动执行/附送资源 | `docs/subsystems/skills.md:5`；`dsh-tool-skill/README.md:264-271`；`dsh-skill/src/index.ts:175-198`（只包装文本） |
| plugin bundle 的 manifest/patch/locale/icon/安装要点 | `dsh-doc/references/plugin-development.md:3-5, 15-22`；`dsh-doc/references/host-plugin.md:5-58, 73-77`；`dsh-doc/references/dsh-version.md:1-11` |
| 打包 skill 的 host provider 参考（badge）与 patch | `dsh-skill-badge/src/index.ts:17-60`；`dsh-experimental-badge-skill-bundle/cordis.patch.yml:1-3`；`dsh-experimental-badge-skill-bundle/package.json` 的 `dsh.bundle` / exports/files |
| 配置型 bundle `customSkillDirs` 的 `!!js` 写法（仅参考，不推荐本次用） | `dsh-sdk-app/cordis.patch.yml:73-80` |

**为节省重复阅读**：本报告引用的完整 dsh-doc 参考文档（`plugin-development.md`、`host-plugin.md`、`dsh-version.md`、`tool-design.md`、`locate-docs.md`）位于 `@deepseek-ai/dsh-agent-preset/skills/dsh-doc/references/`；`skills` 子系统文档是 `@deepseek-ai/dsh/docs/subsystems/skills.md`；`dsh-doc` 的 SKILL.md 是 `...\skills\dsh-doc\SKILL.md`。

---

## 8. 文档冲突、已解决差异与未确定项

### 8.1 冲突/差异（以安装源码或实现为准）

1. **`/name` 手势位置**：`dsh-tool-skill/src/index.ts:202-203` 注释说 “a claimed user message whose first line starts with `/<name>`”，README（`:243-251`）与 `docs/subsystems/skills.md:243` 说 whitespace-bounded token anywhere；实际 `invokedSkillNames` 用全局正则 `(^|\s)\/([a-z0-9]+(?:-[a-z0-9]+)*)(?=\s|$)` 扫所有 text block（`:451-480`）。**实现 + README 为准：`/pcb-design` 可出现在直接用户文本的任意空白边界位置**。
2. **host 行 status=inactive 是否代表技能系统关闭**：`cordis_inspect` 里 host 的 `skill-filesystem`/`tool-skill` 是 `inactive`；但 `dsh-web-app/cordis.patch.yml:637-650` 明确把 host 行禁用，改由 preset 挂载（`standard.patch.yml:37-43`）；当前 `available_skills` 实证又在工作，说明是**分层挂载**，不是关闭。不要据此误判环境。
3. **dsh-agent-preset README 的“one skill”说法**：README `:50` 写 skills 目录 “holds one skill, dsh-doc”，但实际目录还有 `dsh-upgrade-plugin`，当前 catalog 也列出 `dsh-upgrade-plugin`；以实际目录与运行时 catalog 为准（不影响本报告结论，仅提示 README 可能滞后）。
4. **dsh-doc 的 8192 说法 vs pruner 运行条件**：README 说 “rendered SKILL.md and every reference except packages.md, read with line numbers, stay under the 8192-character threshold above which the standard preset's tool-result pruner trims results”。pruner README 又说明 trim **只在 compaction 触发时**发生，平时不裁。这两者不矛盾：8192 是压缩压力下的保留预算，不是每次 read 的硬上限。本报告因此把它当**设计预算**，而不是报错门槛。
5. **`dsh-web-app` 的 host `tool-result-pruner` 禁用 vs standard preset 重新挂载**：`dsh-web-app/cordis.patch.yml:677-678` 禁用 host 行；`standard.patch.yml:80-85` 的 compaction group 内重新声明 8192/4096/1024。最终生效的是 preset 的配置；别只看 base patch。
6. **`whenToUse` 是否可用于路由**：`skills.md` 的 summary 类型包含它、frontmatter parser 也接受它，但 consumer README 明确说 catalog 不渲染，加载包裹也不含；实际 `renderSkillContent` 参数仅 name/provider/resourceBase/content。**用它做触发会失效**；本报告把它列为可选的 provider metadata，不纳入设计依赖。

### 8.2 未确定 / 我未验证的事项

| 事项 | 状态 / 需要谁确认 |
|---|---|
| `pcb-design` 的实际加载与 catalog 替换 | **未验证**：我的写入范围只有 `research/skill-architect.md` 与 `assets/skill-architect/`，截至写入时 `pcb-design/SKILL.md` 尚未创建；请 Lead 完成内容后按 §6.2 实测（真实 `skill({name:"pcb-design"})` + 新会话 catalog） |
| plugin bundle 路线 | **未实装/未验证**：manifest/patch/provider/locale/icon/安装动作均未在本机执行；仅据安装文档与 badge 源码给出方向；若采用需单独走 Plugins 安装验证（`application: applied`、locale/icon/detail、新会话） |
| 分类表 `STACK/PLACE/PWR/ROUTE/SI/EMC/DFM/SAFE` 与 ID 前缀 | **建议稿**，需 Lead 与领域 owner 按 14 份领域研究最终内容冻结；首版后 ID 不重编号；若某类规则过少可合并，但不要临时改前缀 |
| 规则内容、阈值、严重度、来源 | 本报告只定义 schema 与格式；具体条文与数值须由领域研究负责人回填并核验（尤其不得编造标准条款/限值）；示例卡是字段演示，不是审定规则 |
| `validate_pcb_skill.mjs` 对最终 frontmatter 的覆盖 | 轻量 YAML 子集解析器，**不是完整 YAML parser**；若 Lead 写的 SKILL.md 使用复杂 YAML，将其改写成 `description: >-` 的子集或直接以 DSH 实际加载为准（它会 warning/error 提示不支持的结构） |
| 用户级安装是否会遇 ACL/权限限制、与现有 `~/.dsh` 的配置冲突 | 未执行安装；本机当前 `<DSH_HOME>\skills` 不存在，创建它理论上 watcher 会跟随；实际权限由执行者确认（当前会话对工作区外写入属于 profile/home 操作，不在我的授权范围） |
| 用户对 “pcb-design.skill” 的交付包装预期（是否要 zip/npm 包名） | DSH 无 `.skill` 文件格式；若需外发，建议 zip/npm 内保持 `pcb-design/SKILL.md` 结构并附 `README.md` 安装说明；不要试图写 `.skill` 让 DSH 识别。由 Lead 与用户确认命名/包装 |
| DSH 升级后的行为变化 | 本报告只对 0.3.0-rc.3 取证；升级后按 §6.3 重新核对默认 description 上限、pruner 阈值、preset 挂载与 frontmatter 字段 |

---

## 附录 A：可直接复制的给 Lead 的“最小规则卡模板”

见 `research/assets/skill-architect/rule-card.template.md`（与 §4.3 字段一致，含 `LR-CAT-001` 占位）。示例卡见 §4.3 的 `LR-ROUTE-001`、`LR-PLACE-001`、`LR-SAFE-001`。

## 附录 B：预检脚本

- 文件：`research/assets/skill-architect/validate_pcb_skill.mjs`（Node ≥ 20；本机 `node` 为 v26.13.1；无第三方依赖；只读）。
- 调用：`node pcb-design-skill/research/assets/skill-architect/validate_pcb_skill.mjs pcb-design-skill/pcb-design`
- 选项：`--name <expected>`（默认取目录 basename）；`--help`。
- 自测：已在本机用临时 fixture 跑通（1 条规则卡、`LR-ROUTE-001`、index、模板路径、description 461 字符 → PASS 2 warnings；fixture 已删除）。**不要对 `rule-card.template.md` 直接运行**（占位符会被 warning/error 合理报出）。

## 附录 C：一页速查（贴给最终 SKILL.md 作者）

- **name**：`pcb-design`；**入口**：`pcb-design-skill/pcb-design/SKILL.md`；**DSH 版本**：0.3.0-rc.3。  
- **description**：单段 ≤450 chars；写用户会怎么问（布局规则、布局评审、叠层、摆放、去耦、回流、差分、EMC/ESD、DFM、安规边界…）；不用 `whenToUse` 做触发。  
- **SKILL.md 骨架**：范围/负面边界 → Operating protocol → Route by task → Rule vocabulary → Non-negotiables/stop → Output contract → Read next。正文 3–5K chars。  
- **references**：`rule-index.md`（生成，ID/标题/严重度/文件）→ `rules/<cat>.md`（每份 6–7.4K chars，8–14 张卡）→ `sources.md` / `glossary.md`。  
- **规则卡**：`### LR-CAT-NNN · 标题` + `类别/严重度(P0–P3)/标签` + `适用条件/规则陈述/原因/例外/验证方式/来源`；一条一判；无“视情况而定”；来源带 `[S-xxx]` + 证据档位 + 核验状态。  
- **判定**：`违反 / 满足 / 不适用 / 待验证 / 未覆盖`；无证据=`待验证`，不适用写原因，P0 升级/停签；不编规则/阈值/条款号。  
- **安装**：开发 `Desktop\dsh\.dsh\skills\pcb-design` → 真源 `pcb-design-skill\pcb-design`（junction）；长期 `<DSH_HOME>\skills\pcb-design`（copy/junction）。当前默认 standard preset 可见；`chat`/`minimal` 不可见。  
- **验收**：预检 PASS → 新会话 catalog 出现 `pcb-design` → `skill` 返回正确 `<skill_content>` 与 Base directory → 能读 `references/...` → 发现表带 ID/证据/严重度/来源；由 Lead 在完成 `SKILL.md` 后执行并记录。

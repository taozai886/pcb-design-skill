#!/usr/bin/env node
/**
 * DSH 0.3.0-rc.3 directory-skill preflight (dependency-free, read-only).
 *
 * 用法:
 *   node validate_pcb_skill.mjs <skillDir> [--name pcb-design]
 *
 * 例:
 *   node research/assets/skill-architect/validate_pcb_skill.mjs pcb-design-skill/pcb-design
 *
 * 这个脚本是“设计预算”而非 DSH 源码的替代品：
 * - 它不运行 DSH，不做完整 YAML 解析；真正的加载测试仍是在 DSH 里调用 `skill({name})`。
 * - 它按 0.3.0-rc.3 的已安装事实检查：frontmatter 硬字段；description 归一化后 500 字符上限；
 *   SKILL.md 整包渲染长度 < 8192 字符；reference 单文件 <= 8192 字符；规则卡必填字段/ID 唯一；
 *   rule-index 覆盖所有规则 ID；SKILL.md 与 reference 中反引号资源路径存在。
 * - 退出码: 0 = 无 error（可有 warning）；1 = 有 error；2 = 用法/路径错误。
 */
import fs from 'node:fs'
import path from 'node:path'
import process from 'node:process'

const DSH_VERSION = '0.3.0-rc.3'
const DESCRIPTION_CAP = 500 // @deepseek-ai/dsh-tool-skill DEFAULT_CATALOG_DESCRIPTION_MAX_LENGTH
const PRUNER_THRESHOLD = 8192 // dsh-web-app/presets/standard.patch.yml tool-result-pruner.thresholdChars
const SKILL_BODY_WARN = 6000
const REF_WARN = 7400
const CARD_WARN = 1600

const NAME_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/
const RULE_ID_RE = /^LR-([A-Z]{2,8})-(\d{3})$/
const RULE_HEADING_RE = /^###\s+(LR-[A-Z]{2,8}-\d{3})\s*(?:·|—|–|-|:)\s*(.+?)\s*$/
const LEGACY_KEYS = ['disableModelInvocation', 'modelInvocable', 'userInvocable']
const KNOWN_KEYS = new Set([
  'name', 'description', 'whenToUse', 'metadata',
  'disable-model-invocation', 'user-invocable',
])

const errors = []
const warnings = []
const notes = []
const err = (m) => errors.push(m)
const warn = (m) => warnings.push(m)

function help() {
  console.log([
    'DSH 0.3.0-rc.3 directory-skill preflight',
    '',
    '用法: node validate_pcb_skill.mjs <skillDir> [--name <expected-name>]',
    '  skillDir      包含 SKILL.md 的目录（不是 .md 文件，也不是上一级仓库根）',
    '  --name        期望的 frontmatter name；默认取 skillDir 的 basename',
    '',
    '只读；不会安装、修改技能或调用 DSH。',
  ].join('\n'))
}

function parseArgs(argv) {
  let target
  let expectedName
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]
    if (a === '--help' || a === '-h') { help(); process.exit(0) }
    if (a === '--name') {
      expectedName = argv[++i]
      if (!expectedName) { console.error('--name 需要一个值'); process.exit(2) }
    } else if (a.startsWith('--')) {
      console.error(`未知参数: ${a}`); help(); process.exit(2)
    } else if (target === undefined) target = a
    else { console.error(`多余的参数: ${a}`); process.exit(2) }
  }
  if (!target) { help(); process.exit(2) }
  return { target, expectedName }
}

const codePoints = (s) => [...s].length
const quote = (s) => JSON.stringify(s)
const rel = (p) => path.relative(skillDir, p).split(path.sep).join('/')

/** Split the DSH-delimited frontmatter. DSH requires line 1 to be exactly `---`. */
function splitFrontmatter(raw) {
  if (raw.charCodeAt(0) === 0xFEFF) {
    return { error: '文件以 UTF-8 BOM 开头；DSH 要求第一行严格为 ---（BOM 会导致 frontmatter 被判定缺失）' }
  }
  const lines = raw.split(/\r?\n/)
  if (lines[0] !== '---') return { error: '第一行必须严格为 ---（不能有空行、BOM、注释）' }
  let close = -1
  for (let i = 1; i < lines.length; i++) {
    if (lines[i] === '---') { close = i; break }
  }
  if (close < 0) return { error: '找不到结束的 --- 行' }
  return { yamlText: lines.slice(1, close).join('\n'), body: lines.slice(close + 1).join('\n').trim() }
}

/**
 * Lightweight parser for the recommended frontmatter subset:
 * top-level `key: scalar`, quoted values, `>`/`|` block scalars, and nested blocks.
 * Not a general YAML parser; the real DSH load is the final authority.
 */
function parseTopLevel(yamlText) {
  const lines = yamlText.split('\n')
  const data = new Map()
  let i = 0
  while (i < lines.length) {
    const line = lines[i].replace(/\r$/, '')
    if (line.trim() === '' || /^\s*#/.test(line)) { i++; continue }
    if (/^\s/.test(line)) throw new Error(`第 ${i + 2} 行有意外缩进（可能是 YAML 但不在本脚本支持的简单子集内）`)
    const m = /^([A-Za-z0-9_-]+):(.*)$/.exec(line)
    if (!m) throw new Error(`第 ${i + 2} 行不是 "key: value"、块标量或嵌套块`)
    const key = m[1]
    const rest = m[2].trim()
    i++
    if (data.has(key)) throw new Error(`重复的顶层键: ${key}`)
    if (/^[>|][+-]?$/.test(rest)) {
      const folded = rest.startsWith('>')
      const block = []
      while (i < lines.length) {
        const l = lines[i].replace(/\r$/, '')
        if (l.trim() === '') { block.push(''); i++; continue }
        if (!/^\s/.test(l)) break
        block.push(l.replace(/^\s+/, '')); i++
      }
      while (block.length && block[block.length - 1] === '') block.pop()
      data.set(key, { kind: 'block', value: folded ? block.join(' ') : block.join('\n') })
      continue
    }
    if (rest === '') {
      const block = []
      while (i < lines.length) {
        const l = lines[i].replace(/\r$/, '')
        if (l.trim() === '') { block.push(''); i++; continue }
        if (!/^\s/.test(l)) break
        block.push(l); i++
      }
      data.set(key, { kind: 'nested', value: block.join('\n') })
      continue
    }
    data.set(key, { kind: 'scalar', value: unquote(rest) })
  }
  return data
}

function unquote(v) {
  v = v.trim()
  if (v.length >= 2 && v.startsWith('"') && v.endsWith('"')) {
    return v.slice(1, -1).replace(/\\n/g, '\n').replace(/\\"/g, '"').replace(/\\\\/g, '\\')
  }
  if (v.length >= 2 && v.startsWith("'") && v.endsWith("'")) return v.slice(1, -1).replace(/''/g, "'")
  return v
}

function getScalar(data, key) {
  const ent = data.get(key)
  if (!ent) return { present: false }
  if (ent.kind === 'scalar' || ent.kind === 'block') return { present: true, value: ent.value }
  return { present: true, bad: true, kind: ent.kind }
}

function walkFiles(dir, filter) {
  const out = []
  if (!fs.existsSync(dir)) return out
  for (const entry of fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) out.push(...walkFiles(full, filter))
    else if (entry.isFile() && filter(full)) out.push(full)
  }
  return out
}

function renderedSkill(name, skillDir, body) {
  const full = [
    `<skill_content name="${name}">`,
    '<skill_resources>',
    `Base directory for this skill: ${skillDir}`,
    'Resolve relative paths mentioned by this skill against the base directory before using them. Load referenced resources only as needed.',
    '</skill_resources>',
    '',
    '<skill_instructions>',
    body,
    '</skill_instructions>',
    '</skill_content>',
  ].join('\n')
  return { total: codePoints(full), overhead: codePoints(full) - codePoints(body) }
}

function scanRuleCards(file, text) {
  const lines = text.split('\n')
  const cards = []
  for (let i = 0; i < lines.length; i++) {
    const m = RULE_HEADING_RE.exec(lines[i])
    if (!m) continue
    let end = lines.length
    for (let j = i + 1; j < lines.length; j++) {
      if (/^#{1,3}\s/.test(lines[j])) { end = j; break }
    }
    const block = lines.slice(i, end).join('\n').trim()
    cards.push({ id: m[1], title: m[2], block, line: i + 1, file: rel(file) })
  }
  return cards
}

const FIELD_PATTERNS = [
  ['类别', /\*\*类别[^*]*\*\*\s*[:：]?\s*([A-Z]{2,8})/],
  ['严重度', /\*\*严重度[^*]*\*\*\s*[:：]?\s*(P[0-3])\b/],
  ['适用条件', /\*\*适用条件[^*]*\*\*/],
  ['规则陈述', /\*\*规则陈述[^*]*\*\*/],
  ['原因', /\*\*原因[^*]*\*\*/],
  ['例外', /\*\*例外[^*]*\*\*/],
  ['验证方式', /\*\*验证方式[^*]*\*\*/],
  ['来源', /\*\*来源[^*]*\*\*\s*[:：]?\s*\S/],
]

const { target, expectedName } = parseArgs(process.argv.slice(2))
const resolvedTarget = path.resolve(target)
if (!fs.existsSync(resolvedTarget)) {
  console.error(`路径不存在: ${resolvedTarget}`)
  process.exit(2)
}
if (fs.statSync(resolvedTarget).isFile()) {
  console.error(`这是文件，不是目录技能: ${resolvedTarget}`)
  console.error('DSH 0.3.0-rc.3 只发现 <root>/<name>/SKILL.md 或 <root>/<name>.md；没有 .skill 扩展名/单文件安装格式。')
  process.exit(2)
}
const skillDir = resolvedTarget
const skillFile = path.join(skillDir, 'SKILL.md')

console.log(`=== DSH ${DSH_VERSION} skill preflight ===`)
console.log(`skillDir: ${skillDir}`)
console.log(`budget: description<=${DESCRIPTION_CAP} chars; rendered SKILL.md<${PRUNER_THRESHOLD} chars; reference<=${PRUNER_THRESHOLD} chars (tool-result-pruner threshold under compaction pressure)`)
console.log('')

if (!fs.existsSync(skillFile)) {
  err('缺少 SKILL.md（必须是 skillDir/SKILL.md，且位于某个扫描根的直接子目录 <root>/<name>/ 下）')
  reportAndExit()
}

const raw = fs.readFileSync(skillFile, 'utf8')
const fm = splitFrontmatter(raw)
let name = null
let description = null
let data = null
if (fm.error) {
  err(`SKILL.md frontmatter: ${fm.error}`)
} else {
  try {
    data = parseTopLevel(fm.yamlText)
  } catch (e) {
    err(`SKILL.md frontmatter 解析（轻量检查）失败: ${e.message}`)
  }
}

if (data) {
  for (const legacy of LEGACY_KEYS) {
    if (data.has(legacy)) err(`frontmatter 含已废弃键 "${legacy}"：dsh-skill-filesystem 会拒绝整份 skill；改用 disable-model-invocation / user-invocable`)
  }
  for (const key of data.keys()) {
    if (!KNOWN_KEYS.has(key)) warn(`未识别的 frontmatter 键 "${key}"：dsh-skill-filesystem 不解析它（未知键会被忽略，但不要依赖它影响路由）`)
  }

  const nameEnt = getScalar(data, 'name')
  if (!nameEnt.present) err('frontmatter 缺少必填 name')
  else if (nameEnt.bad || nameEnt.value.trim() === '') err('frontmatter name 必须是非空字符串')
  else {
    name = nameEnt.value.trim()
    if (!NAME_RE.test(name)) err(`name "${name}" 不符合 kebab-case 规则 ^[a-z0-9]+(?:-[a-z0-9]+)*$`)
  }

  const descEnt = getScalar(data, 'description')
  if (!descEnt.present) err('frontmatter 缺少必填 description')
  else if (descEnt.bad || descEnt.value.trim() === '') err('frontmatter description 必须是非空字符串')
  else {
    description = descEnt.value
    const normalized = description.replaceAll(/\s+/g, ' ').trim()
    const len = normalized.length // DSH catalogDescription 使用 JS string length 与 500 比较
    notes.push(`description: 归一化后 ${len}/${DESCRIPTION_CAP} 字符（原始 ${description.length} 字符）`)
    if (normalized.length === 0) err('description 归一化后为空')
    if (len > DESCRIPTION_CAP) {
      err(`description 归一化后 ${len} 字符，超过 catalogDescriptionMaxLength=${DESCRIPTION_CAP}；catalog 会截为前 ${DESCRIPTION_CAP - 3} 字符 + "..."（当前 standard preset 未覆盖默认值）`)
    } else if (len > 450) {
      warn(`description 归一化后 ${len} 字符，接近 ${DESCRIPTION_CAP} 上限；建议留出余量（目标 200–450）`)
    }
    if (len > 0 && len <= DESCRIPTION_CAP && len >= DESCRIPTION_CAP - 2) warn('description 长度几乎贴住上限，任何改动都可能触发截断')
  }

  if (data.has('whenToUse')) {
    const w = getScalar(data, 'whenToUse')
    if (!w.present || w.bad || w.value.trim() === '') warn('whenToUse 应为非空字符串；即使合法，当前 DSH 也不在 catalog 或加载包裹中渲染它，路由请写进 description')
    else notes.push('whenToUse: 已提供；当前 DSH 不渲染（仅 provider metadata），不要把它当触发条件')
  }
  if (data.has('metadata')) {
    const m = getScalar(data, 'metadata')
    if (m.present && !m.bad) warn('metadata 若为内联字符串而非 YAML mapping，会被 dsh-skill-filesystem 忽略为无 metadata（不影响加载；不要靠它承载规则）')
  }
  for (const key of ['disable-model-invocation', 'user-invocable']) {
    if (!data.has(key)) continue
    const v = getScalar(data, key)
    const allowed = typeof v.value === 'string' && ['true', 'false', 'yes', 'no', 'on', 'off', '1', '0'].includes(v.value.toLowerCase())
    if (!v.present || v.bad || !allowed) err(`frontmatter ${key} 不是 DSH 接受的布尔写法（true/false/yes/no/on/off/1/0）；整份 skill 会被拒绝`)
  }

  if (name && expectedName && name !== expectedName) {
    warn(`frontmatter name="${name}" 与 --name "${expectedName}" 不同；调用 skill 时应使用 frontmatter name`)
  }
  if (name && path.basename(skillDir) !== name) {
    warn(`skillDir 目录名 "${path.basename(skillDir)}" 与 frontmatter name "${name}" 不同。DSH 不校验目录名（候选 name 取 frontmatter），但官方约定与文档写作 <name>/SKILL.md；建议安装目录命名为 "${name}"`)
  }
}

const body = fm.error ? '' : fm.body
if (!fm.error) {
  if (!body) err('SKILL.md 的正文（第二个 --- 之后）为空；加载时模型看不到任何指令')
  const shownName = name ?? path.basename(skillDir)
  const r = renderedSkill(shownName, skillDir, body)
  notes.push(`SKILL.md 正文 ${codePoints(body)} 字符；含 <skill_content>/<skill_resources> 包裹估算 ${r.total} 字符（wrapper ~${r.overhead}；预算 <${PRUNER_THRESHOLD}）`)
  if (r.total >= PRUNER_THRESHOLD) err(`SKILL.md 渲染结果约 ${r.total} 字符，>= ${PRUNER_THRESHOLD}；达到 tool-result-pruner 阈值（standard preset），压缩触发时会被裁切。必须拆分正文到 references，让 SKILL.md 保持路由/协议厚度`)
  else if (codePoints(body) > SKILL_BODY_WARN) warn(`SKILL.md 正文 ${codePoints(body)} 字符，偏厚（目标 ~3,000–5,000；>${SKILL_BODY_WARN} 警告）`)
  if (body.includes('---') && /^name\s*:/m.test(body) === false) {
    // 仅提醒：正文里出现 --- 不是错误，但通常是误把 frontmatter 抄进正文
  }
}

// ---- references budgets ----
const referencesDir = path.join(skillDir, 'references')
const refFiles = walkFiles(referencesDir, (f) => /\.md$/i.test(f))
const refInfo = []
let totalRefChars = 0
for (const f of refFiles) {
  const text = fs.readFileSync(f, 'utf8')
  const cp = codePoints(text)
  const lines = text.split('\n').length
  totalRefChars += cp
  refInfo.push({ file: rel(f), cp, lines })
  if (cp > PRUNER_THRESHOLD) err(`reference ${rel(f)}: ${cp} 字符 > ${PRUNER_THRESHOLD}；一次 read 在压缩压力下会被裁切。拆分为更小的专题文件（或用 offset/limit 读取并明确告知模型）`)
  else if (cp > REF_WARN) warn(`reference ${rel(f)}: ${cp} 字符，接近 ${PRUNER_THRESHOLD} 阈值（含 read 行号前缀会更大）；建议 <= ${REF_WARN}`)
}
if (!fs.existsSync(referencesDir)) warn('没有 references/ 目录；纯路由型 skill 也应至少把规则放在这里，否则 SKILL.md 会膨胀')
if (refInfo.length) {
  console.log(`references: ${refInfo.length} 个 Markdown，合计 ${totalRefChars} 字符`)
  const biggest = [...refInfo].sort((a, b) => b.cp - a.cp).slice(0, 8)
  for (const x of biggest) console.log(`  ${String(x.cp).padStart(5)} chars  ${String(x.lines).padStart(4)} lines  ${x.file}`)
  console.log('')
}

// ---- rule cards ----
const ruleFiles = refFiles.filter((f) => path.basename(f).toLowerCase() !== 'rule-index.md')
const cards = []
for (const f of ruleFiles) {
  const text = fs.readFileSync(f, 'utf8')
  cards.push(...scanRuleCards(f, text))
}
if (cards.length) {
  const seen = new Map()
  const sevCount = { P0: 0, P1: 0, P2: 0, P3: 0 }
  for (const card of cards) {
    const idm = RULE_ID_RE.exec(card.id)
    if (!idm) err(`${card.file}:${card.line} 规则 ID ${card.id} 不符合 LR-<CAT>-<NNN>`)
    if (seen.has(card.id)) err(`规则 ID 重复: ${card.id}（${seen.get(card.id)} 与 ${card.file}:${card.line}）`)
    else seen.set(card.id, `${card.file}:${card.line}`)
    const missing = []
    let category
    let severity
    for (const [label, re] of FIELD_PATTERNS) {
      const m = re.exec(card.block)
      if (!m) { missing.push(label); continue }
      if (label === '类别') category = m[1]
      if (label === '严重度') severity = m[1]
    }
    if (missing.length) err(`${card.id} (${card.file}:${card.line}) 缺少必填字段: ${missing.join('、')}`)
    const catFromId = idm ? idm[1] : undefined
    if (category && catFromId && category !== catFromId) err(`${card.id} 的 **类别**="${category}" 与 ID 内类别 "${catFromId}" 不一致`)
    if (severity) sevCount[severity] = (sevCount[severity] ?? 0) + 1
    const cp = codePoints(card.block)
    if (cp > CARD_WARN) warn(`${card.id} 规则卡 ${cp} 字符，偏长（目标 200–450，超过 ${CARD_WARN} 警告）；把教材式推导移到可选背景文档或删掉`)
    if (/TODO|TBD|待填/.test(card.block) || /<[^>\n]+>/.test(card.title + '\n' + (card.block.match(/\*\*来源[^*]*\*\*[^\n]*/) ?? [''])[0])) {
      warn(`${card.id} 仍含占位符/待填标记；不能作为已核验规则交付`)
    }
  }
  console.log(`rules: ${cards.length} 条规则卡；严重度分布 P0=${sevCount.P0 ?? 0} P1=${sevCount.P1 ?? 0} P2=${sevCount.P2 ?? 0} P3=${sevCount.P3 ?? 0}`)

  // rule-index coverage
  const indexFile = path.join(referencesDir, 'rule-index.md')
  if (!fs.existsSync(indexFile)) {
    warn('未找到 references/rule-index.md；建议生成“规则 ID | 标题 | 严重度 | 文件”的总索引并让 SKILL.md 路由到它')
  } else {
    const idx = fs.readFileSync(indexFile, 'utf8')
    const indexIds = new Set(idx.match(/\bLR-[A-Z]{2,8}-\d{3}\b/g) ?? [])
    const missing = cards.filter((c) => !indexIds.has(c.id)).map((c) => c.id)
    if (missing.length) warn(`rule-index.md 未列出 ${missing.length} 条规则: ${missing.slice(0, 12).join(', ')}${missing.length > 12 ? ' …' : ''}`)
    const stale = [...indexIds].filter((id) => !seen.has(id))
    if (stale.length) warn(`rule-index.md 含 ${stale.length} 个无对应规则卡的 ID: ${stale.slice(0, 12).join(', ')}${stale.length > 12 ? ' …' : ''}`)
  }
} else if (fs.existsSync(path.join(referencesDir, 'rules'))) {
  warn('存在 references/rules/ 但未扫描到 H3 规则卡；标题格式应为 "### LR-<CAT>-<NNN> · 标题"（或把规则放到其他目录）')
} else {
  notes.push('未扫描到规则卡（可能尚在建设中）')
}

// ---- referenced relative paths exist? (inline code only) ----
const mdFiles = [skillFile, ...refFiles].filter((f) => fs.existsSync(f))
const missingPaths = new Set()
for (const f of mdFiles) {
  const text = fs.readFileSync(f, 'utf8')
  const re = /`((?:references|assets|templates|scripts)\/[^`\s]+)`/g
  for (const m of text.matchAll(re)) {
    const token = m[1]
    if (/[<>*{}…]/.test(token)) continue
    const clean = token.replace(/[),.;:]+$/g, '')
    if (!fs.existsSync(path.join(skillDir, clean))) missingPaths.add(`${rel(f)} -> ${clean}`)
  }
}
for (const m of missingPaths) warn(`反引号中引用的相对路径不存在: ${m}`)

reportAndExit()

function reportAndExit() {
  if (notes.length) {
    console.log('--- info ---')
    for (const n of notes) console.log(`  · ${n}`)
  }
  if (warnings.length) {
    console.log(`--- warnings (${warnings.length}) ---`)
    for (const w of warnings) console.log(`  WARN ${w}`)
  }
  if (errors.length) {
    console.log(`--- errors (${errors.length}) ---`)
    for (const e of errors) console.log(`  ERROR ${e}`)
  }
  console.log('')
  console.log(`RESULT: ${errors.length ? 'FAIL' : 'PASS'} — ${errors.length} error(s), ${warnings.length} warning(s)`)
  console.log('Reminder: preflight 不能替代在 DSH 中实际调用 `skill({ name })`；真实加载与资源路径以那次结果为准。')
  process.exit(errors.length ? 1 : 0)
}

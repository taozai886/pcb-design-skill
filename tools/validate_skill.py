#!/usr/bin/env python3
"""Static QA for the pcb-design skill bundle.

Checks frontmatter, reference links, rule-card headings and required fields,
duplicate/dangling rule IDs, placeholder text, and (optionally) regenerates a
compact rule index. This is repository QA, not a PCB engineering checker.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT_DEFAULT = Path(__file__).resolve().parent.parent
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_PREFIXES = {
    "GEN",
    "PLC",
    "MEC",
    "STK",
    "RTG",
    "PWR",
    "PDN",
    "THM",
    "CUR",
    "HSI",
    "CLK",
    "RF",
    "ANA",
    "EMC",
    "ISO",
    "DFM",
    "DFA",
    "DFT",
    "PKG",
    "VER",
    "MYTH",
    "CASE",
    "CKT",
}
RULE_HEADING = re.compile(r"^###\s+([A-Z]{2,5}-\d{2})\s+\[(P0|P1|P2)\]\s+(.+?)\s*$")
ID_TOKEN = re.compile(
    r"(?<![A-Z0-9-])((?:" + "|".join(sorted(ALLOWED_PREFIXES, key=len, reverse=True)) + r")-\d{2})(?![A-Z0-9-])"
)
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|TBA|FIXME)\b|待补|待填|待写|\[占位\]|\{\{[^}]+\}\}")
SOURCE_FILE_NAMES = {"sources.md", "rule-index.md", "README.md"}
MAX_RULE_FILE_CHARS = 7400
MAX_OTHER_REF_CHARS = 8192


@dataclass
class Rule:
    rule_id: str
    priority: str
    title: str
    file: str
    line: int
    block: str

    @property
    def prefix(self) -> str:
        return self.rule_id.rsplit("-", 1)[0]


def strip_fences(text: str) -> str:
    """Blank out fenced code blocks while preserving line numbers."""
    lines = text.splitlines()
    out: list[str] = []
    in_fence = False
    for line in lines:
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            out.append("")
        else:
            out.append("" if in_fence else line)
    return "\n".join(out)


def parse_frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    if not text.startswith("---"):
        return {}, ["SKILL.md 必须以 YAML frontmatter (`---`) 开头。"]
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, ["SKILL.md frontmatter 缺少结束 `---`。"]
    meta: dict[str, str] = {}
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith((" ", "\t")):
            continue
        if ":" not in raw:
            errors.append(f"frontmatter 行无法解析：{raw[:80]!r}")
            continue
        key, value = raw.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip()] = value
    return meta, errors


def collect_rules(skill_dir: Path, errors: list[str], warnings: list[str]) -> list[Rule]:
    rules: list[Rule] = []
    refs = skill_dir / "references"
    if not refs.is_dir():
        errors.append("缺少 references/ 目录。")
        return rules
    for path in sorted(refs.rglob("*.md")):
        if path.name in SOURCE_FILE_NAMES:
            continue
        text = path.read_text(encoding="utf-8")
        clean = strip_fences(text)
        clean_lines = clean.splitlines()
        for lineno, line in enumerate(clean_lines, 1):
            match = RULE_HEADING.match(line)
            if match:
                prefix = match.group(1).rsplit("-", 1)[0]
                if prefix not in ALLOWED_PREFIXES:
                    errors.append(f"{path.name}:{lineno}: 未知规则前缀 {prefix}")
                continue
            if re.match(r"^###\s+[A-Z]{2,5}-\d+\b", line):
                errors.append(
                    f"{path.name}:{lineno}: 规则标题必须严格为 `### PREFIX-NN [P0|P1|P2] 标题`：{line[:100]}"
                )
        headings = [
            (i, line)
            for i, line in enumerate(clean_lines)
            if re.match(r"^#{1,3}\s+", line)
        ]
        original_lines = text.splitlines()
        for pos, (start, heading) in enumerate(headings):
            match = RULE_HEADING.match(heading)
            if not match:
                continue
            end = headings[pos + 1][0] if pos + 1 < len(headings) else len(original_lines)
            block = "\n".join(original_lines[start:end]).strip()
            rule = Rule(
                rule_id=match.group(1),
                priority=match.group(2),
                title=match.group(3).strip(),
                file=str(path.relative_to(skill_dir)).replace("\\", "/"),
                line=start + 1,
                block=block,
            )
            rules.append(rule)
            if len(block) < 80:
                warnings.append(f"{path.name}:{rule.line}: {rule.rule_id} 正文过短，可能不是可执行规则。")
            if "适用" not in block:
                warnings.append(f"{path.name}:{rule.line}: {rule.rule_id} 未见“适用”条件。")
            if "规则" not in block:
                warnings.append(f"{path.name}:{rule.line}: {rule.rule_id} 未见“规则”正文。")
            if "验证" not in block and "检查" not in block and "评审" not in block:
                warnings.append(f"{path.name}:{rule.line}: {rule.rule_id} 未见验证/检查提示。")
    return rules


def validate_root(root: Path) -> tuple[list[str], list[str], list[Rule]]:
    errors: list[str] = []
    warnings: list[str] = []
    skill_dir = root / "pcb-design"
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"缺少 {skill_md}"], warnings, []
    text = skill_md.read_text(encoding="utf-8")
    meta, fm_errors = parse_frontmatter(text)
    errors.extend(fm_errors)
    name = meta.get("name", "")
    if name != "pcb-design":
        errors.append(f"SKILL.md frontmatter name 必须为 pcb-design，实际 {name!r}。")
    if not SKILL_NAME_RE.fullmatch(name):
        errors.append("skill name 必须为 kebab-case。")
    description = " ".join(meta.get("description", "").split())
    if len(description) < 30:
        errors.append("SKILL.md description 缺失或过短，无法用于路由。")
    if len(description) > 500:
        errors.append(f"SKILL.md description 归一化后 {len(description)} 字符，超过 DSH 默认目录上限 500。")
    if "layout" not in description.lower() and "布局" not in description:
        warnings.append("description 未清楚说明这是 PCB layout/布局规则技能。")
    if len(text.splitlines()) > 800:
        warnings.append(f"SKILL.md 有 {len(text.splitlines())} 行，注意渐进披露与首屏成本（建议 < 600 行）。")
    if len(text) + 500 > 8192:
        errors.append(f"SKILL.md 纯文本 {len(text)} 字符，加加载包裹约 {len(text) + 500}，超过 8192 字符预算；请压缩。")
    elif len(text) > 6500:
        warnings.append(f"SKILL.md 纯文本 {len(text)} 字符；建议目标 ≤6,500（整包渲染预算 <8,192）。")

    refs_dir = skill_dir / "references"
    expected_refs = (
        {p.relative_to(refs_dir).as_posix() for p in refs_dir.rglob("*.md")} if refs_dir.is_dir() else set()
    )
    referenced_refs = set(re.findall(r"references/((?:rules/)?[\w.-]+\.md)", text))
    for ref in sorted(referenced_refs - expected_refs):
        errors.append(f"SKILL.md 引用了不存在的 references/{ref}。")
    if len(expected_refs) < 5:
        warnings.append(f"references/ 只有 {len(expected_refs)} 个 Markdown 文件，规则覆盖可能不足。")
    if refs_dir.is_dir():
        rule_files = [p for p in refs_dir.rglob("*.md") if p.name not in SOURCE_FILE_NAMES]
        if len(rule_files) < 10:
            warnings.append(f"只发现 {len(rule_files)} 个规则分册；目标约 20 个小型分册/8–12 条规则。")
        for path in sorted(refs_dir.rglob("*.md")):
            count = len(path.read_text(encoding="utf-8"))
            rel = path.relative_to(skill_dir).as_posix()
            if path.name in SOURCE_FILE_NAMES:
                if count > MAX_OTHER_REF_CHARS:
                    errors.append(f"{rel} 有 {count} 字符，超过 {MAX_OTHER_REF_CHARS} 字符预算。")
                elif count > 7000:
                    warnings.append(f"{rel} 有 {count} 字符，较长，建议精简/分段。")
            else:
                if count > MAX_RULE_FILE_CHARS:
                    errors.append(
                        f"{rel} 有 {count} 字符，超过单份规则分册上限 {MAX_RULE_FILE_CHARS}；请拆小分册或精简。"
                    )
                elif count > 7000:
                    warnings.append(f"{rel} 有 {count} 字符，接近 7,400 上限，建议精简到 5,000–7,000。")
                elif count < 2500:
                    warnings.append(f"{rel} 只有 {count} 字符，可能规则过少/过薄。")

    rules = collect_rules(skill_dir, errors, warnings)
    id_map: dict[str, list[Rule]] = defaultdict(list)
    for rule in rules:
        id_map[rule.rule_id].append(rule)
    for rule_id, occurrences in sorted(id_map.items()):
        if len(occurrences) > 1:
            locations = ", ".join(f"{r.file}:{r.line}" for r in occurrences)
            errors.append(f"规则 ID 重复：{rule_id}（{locations}）")
    if not rules:
        errors.append("未发现任何 `### PREFIX-NN [P0|P1|P2] 标题` 规则卡。")

    all_md = [skill_md] + sorted(refs_dir.rglob("*.md")) if refs_dir.is_dir() else [skill_md]
    for md in all_md:
        if not md.is_file():
            continue
        raw = md.read_text(encoding="utf-8")
        clean = strip_fences(raw)
        rel = md.relative_to(skill_dir).as_posix()
        for lineno, line in enumerate(clean.splitlines(), 1):
            for token in ID_TOKEN.findall(line):
                if token not in id_map:
                    errors.append(f"{rel}:{lineno}: 引用了未定义的规则 ID {token}。")
            for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", line):
                target = target.strip()
                if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                    continue
                target = target.split("#", 1)[0]
                if not target:
                    continue
                candidate = (md.parent / target).resolve()
                if not candidate.exists():
                    errors.append(f"{rel}:{lineno}: Markdown 链接目标不存在：{target}")
        for match in PLACEHOLDER_RE.finditer(raw):
            line_no = raw[: match.start()].count("\n") + 1
            warnings.append(f"{rel}:{line_no}: 发现占位文本 {match.group(0)!r}，交付前确认/删除。")

    for required in ("README.md", "SOURCES.md"):
        if not (root / required).is_file():
            warnings.append(f"缺少项目级 {required}。")
    if not (skill_dir / "references" / "sources.md").is_file():
        errors.append("缺少技能资源 references/sources.md（来源与证据边界）。")

    by_prefix: dict[str, list[Rule]] = defaultdict(list)
    by_file: dict[str, list[Rule]] = defaultdict(list)
    for rule in rules:
        by_prefix[rule.prefix].append(rule)
        by_file[rule.file].append(rule)
    total = len(rules)
    p0 = sum(1 for r in rules if r.priority == "P0")
    if total and p0 / total > 0.45:
        warnings.append(f"P0 占 {p0}/{total}（{p0/total:.0%}），超过 45%，可能失去优先级区分度。")
    for file, file_rules in sorted(by_file.items()):
        if len(file_rules) < 8:
            warnings.append(f"{file}: 仅 {len(file_rules)} 条规则，可能内容偏薄。")
        if len(file_rules) > 40:
            warnings.append(f"{file}: {len(file_rules)} 条规则，注意冗长/重复。")
    expected_prefixes = {
        "GEN",
        "PLC",
        "MEC",
        "STK",
        "RTG",
        "PWR",
        "PDN",
        "THM",
        "CUR",
        "HSI",
        "CLK",
        "RF",
        "ANA",
        "EMC",
        "ISO",
        "DFM",
        "PKG",
        "VER",
        "MYTH",
        "CASE",
        "CKT",
    }
    for prefix in sorted(expected_prefixes - set(by_prefix)):
        warnings.append(f"尚无 {prefix} 前缀规则（确认是否预期）。")
    return errors, warnings, rules


def markdown_index(rules: list[Rule]) -> str:
    by_file: dict[str, list[Rule]] = defaultdict(list)
    for rule in rules:
        by_file[rule.file].append(rule)
    lines = [
        "# PCB 布局规则索引（定位用，不是规则正文）",
        "",
        "> 由 `tools/validate_skill.py` 从规则标题自动生成，不手改。用于按 ID/前缀定位分册与 P0 速查；不代替规则正文。判定前必须回读对应分册规则卡的 `适用/规则/边界/验证`。",
        "> 规则分册均在 `references/rules/`；每条规则的等级与全文以分册为准。",
        "",
        "## 分册索引",
        "",
        "| 前缀 | 分册 | 规则数 | 等级分布 | 本册 ID |",
        "|---|---|---:|---|---|",
    ]
    def id_ranges(rs: list[Rule]) -> str:
        nums = sorted(int(r.rule_id.rsplit("-", 1)[1]) for r in rs)
        parts: list[str] = []
        start = prev = nums[0]
        for n in nums[1:] + [None]:
            if n is not None and n == prev + 1:
                prev = n
                continue
            if start == prev:
                parts.append(f"{start:02d}")
            else:
                parts.append(f"{start:02d}–{prev:02d}")
            if n is not None:
                start = prev = n
        return ", ".join(parts)

    for file in sorted(by_file):
        rs = by_file[file]
        p0 = sum(1 for r in rs if r.priority == "P0")
        p1 = sum(1 for r in rs if r.priority == "P1")
        p2 = sum(1 for r in rs if r.priority == "P2")
        prefixes = ", ".join(dict.fromkeys(r.prefix for r in rs))
        name = Path(file).name
        for prefix in dict.fromkeys(r.prefix for r in rs):
            subset = [r for r in rs if r.prefix == prefix]
            lines.append(
                f"| {prefix} | {name} | {len(subset)} | P0 {sum(1 for r in subset if r.priority == 'P0')} / "
                f"P1 {sum(1 for r in subset if r.priority == 'P1')} / P2 {sum(1 for r in subset if r.priority == 'P2')} | {id_ranges(subset)} |"
            )
    lines.extend(["", "## P0 红线速查（仅标题；正文判定规则以分册为准）", ""])
    p0_rules = [r for r in rules if r.priority == "P0"]
    for r in p0_rules:
        lines.append(f"- `{r.rule_id}` {r.title}（{Path(r.file).name}）")
    if not p0_rules:
        lines.append("- 暂无 P0 规则。")
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate pcb-design skill bundle")
    parser.add_argument("--root", type=Path, default=ROOT_DEFAULT, help="project root (contains pcb-design/)")
    parser.add_argument("--write-index", action="store_true", help="write pcb-design/references/rule-index.md")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    errors, warnings, rules = validate_root(root)
    if args.write_index and rules:
        index = markdown_index(rules)
        (root / "pcb-design" / "references" / "rule-index.md").write_text(index, encoding="utf-8", newline="\n")
    if args.json:
        print(
            json.dumps(
                {
                    "ok": not errors,
                    "errors": errors,
                    "warnings": warnings,
                    "rule_count": len(rules),
                    "rules": [
                        {
                            "id": r.rule_id,
                            "priority": r.priority,
                            "title": r.title,
                            "file": r.file,
                            "line": r.line,
                        }
                        for r in rules
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"Skill QA: {'PASS' if not errors else 'FAIL'} | rules={len(rules)} | errors={len(errors)} | warnings={len(warnings)}")
        files = sorted({r.file for r in rules})
        for file in files:
            fs = [r for r in rules if r.file == file]
            p0 = sum(1 for r in fs if r.priority == "P0")
            p1 = sum(1 for r in fs if r.priority == "P1")
            p2 = sum(1 for r in fs if r.priority == "P2")
            print(f"  {file}: {len(fs)} rules (P0 {p0} / P1 {p1} / P2 {p2})")
        for i, err in enumerate(errors, 1):
            print(f"ERROR {i}: {err}")
        for i, warn in enumerate(warnings, 1):
            print(f"WARNING {i}: {warn}")
        if args.write_index and rules:
            print("Wrote references/rule-index.md")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

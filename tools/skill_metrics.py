#!/usr/bin/env python3
"""Print reference sizes / rule counts / coverage at a glance (repo QA helper)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "pcb-design" / "references" / "rules"
EXPECTED = [
    "placement.md", "mechanical-connectors.md", "stackup-return.md", "routing-basics.md",
    "power-converters.md", "decoupling-pdn.md", "thermal-layout.md", "current-vias.md",
    "highspeed-differential.md", "clocks-crystals.md", "rf-layout.md", "analog-mixed-signal.md",
    "grounding-emc.md", "io-esd-emi.md", "safety-isolation.md", "dfm-fabrication.md",
    "assembly-testability.md", "footprints-packages.md", "verification-review.md",
    "circuit-triggers.md", "priority-conflicts.md", "myths-redteam.md", "cases-coaching.md",
]
HEADING = re.compile(r"^###\s+([A-Z]+-\d{2})\s+\[(P0|P1|P2)\]", re.M)

def main() -> int:
    print(f"directory: {RULES}")
    present = sorted(p.name for p in RULES.glob("*.md"))
    print(f"rule files: {len(present)}/{len(EXPECTED)} | missing: {', '.join(sorted(set(EXPECTED)-set(present))) or 'none'}")
    total_chars = 0
    total_rules = 0
    priority_counts = {"P0": 0, "P1": 0, "P2": 0}
    for name in EXPECTED:
        p = RULES / name
        if not p.exists():
            print(f"  MISSING  {name}")
            continue
        text = p.read_text(encoding="utf-8")
        chars = len(text)
        rules = HEADING.findall(text)
        total_chars += chars
        total_rules += len(rules)
        for _, priority in rules:
            priority_counts[priority] += 1
        flag = "OVER!" if chars > 7400 else "ok"
        print(f"  {chars:6} chars  {len(rules):2} rules  {flag:5} {name}")
    print(
        f"TOTAL: {total_rules} rules (P0 {priority_counts['P0']} / P1 {priority_counts['P1']} / "
        f"P2 {priority_counts['P2']}), {total_chars} chars in rule files"
    )
    main_path = ROOT / "pcb-design" / "SKILL.md"
    if main_path.exists():
        print(f"SKILL.md: {len(main_path.read_text(encoding='utf-8'))} chars")
    src = ROOT / "pcb-design" / "references" / "sources.md"
    if src.exists():
        print(f"sources.md: {len(src.read_text(encoding='utf-8'))} chars")
    idx = ROOT / "pcb-design" / "references" / "rule-index.md"
    if idx.exists():
        print(f"rule-index.md: {len(idx.read_text(encoding='utf-8'))} chars")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

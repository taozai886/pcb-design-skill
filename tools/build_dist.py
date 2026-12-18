#!/usr/bin/env python3
"""Build deterministic release zips into dist/ (no external dependencies).

Outputs:
  dist/pcb-design-<version>.zip          # installable bundle: pcb-design/...
  dist/pcb-design-skill-v<version>.zip   # full source: README, evals, research, tools, pcb-design
"""
from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
VERSION = "1.0.1"
TOP = f"pcb-design-skill-v{VERSION}"
ZIP_DATE = (2026, 12, 18, 0, 0, 0)


def add_tree(zf: zipfile.ZipFile, source: Path, arc_root: str) -> tuple[int, int]:
    n = total = 0
    for path in sorted(source.rglob("*")):
        if path.is_dir() or "__pycache__" in path.parts:
            continue
        if path.name.endswith((".pyc", ".pyo")):
            continue
        rel = path.relative_to(source).as_posix()
        info = zipfile.ZipInfo(f"{arc_root}/{rel}", date_time=ZIP_DATE)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        data = path.read_bytes()
        zf.writestr(info, data)
        n += 1
        total += len(data)
    return n, total


def build_skill_zip() -> Path:
    DIST.mkdir(exist_ok=True)
    out = DIST / f"pcb-design-{VERSION}.zip"
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        add_tree(zf, ROOT / "pcb-design", "pcb-design")
    return out


def build_full_zip() -> Path:
    DIST.mkdir(exist_ok=True)
    out = DIST / f"pcb-design-skill-v{VERSION}.zip"
    files = ["README.md", "SOURCES.md", "CHANGELOG.md", "VALIDATION.md", "LICENSE", ".gitignore", ".gitattributes"]
    dirs = ["pcb-design", "evals", "research", "tools", ".github"]
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in files:
            p = ROOT / name
            if p.exists():
                info = zipfile.ZipInfo(f"{TOP}/{name}", date_time=ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, p.read_bytes())
        for d in dirs:
            add_tree(zf, ROOT / d, f"{TOP}/{d}")
    return out


def main() -> int:
    for out in (build_skill_zip(), build_full_zip()):
        h = hashlib.sha256(out.read_bytes()).hexdigest()
        with zipfile.ZipFile(out) as zf:
            names = zf.namelist()
        print(f"{out.name}: {len(names)} entries, {out.stat().st_size} bytes, sha256={h}")
        print(f"  first: {names[0]} | last: {names[-1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

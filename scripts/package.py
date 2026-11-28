#!/usr/bin/env python3
"""Zip each skill for upload to claude.ai (Settings > Capabilities > Skills).

Writes dist/<skill-name>.zip, with the skill folder at the root of the zip.
Claude Code-only frontmatter (e.g. disable-model-invocation) is stripped from
SKILL.md, because claude.ai rejects any non-standard field.
Usage: python3 scripts/package.py [skill-name ...]   (default: every skill)
"""
import sys
import zipfile
from pathlib import Path

from frontmatter import strip_to_standard

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SKIP = {".DS_Store", "Thumbs.db", "__pycache__"}


def main(names: list[str]) -> int:
    skills = sorted(p.parent for p in ROOT.glob("plugins/*/skills/*/SKILL.md"))
    if names:
        skills = [s for s in skills if s.name in names]
        missing = set(names) - {s.name for s in skills}
        if missing:
            print(f"error: no such skill: {', '.join(sorted(missing))}")
            return 1
    DIST.mkdir(exist_ok=True)
    for skill in skills:
        out = DIST / f"{skill.name}.zip"
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(skill.rglob("*")):
                if not f.is_file() or SKIP.intersection(f.parts):
                    continue
                arc = Path(skill.name) / f.relative_to(skill)
                if f == skill / "SKILL.md":
                    z.writestr(str(arc), strip_to_standard(f.read_text(encoding="utf-8")))
                else:
                    z.write(f, arc)
        print(f"{out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Packs the badger-audit skill into site/downloads/badger-audit.zip for the website.

Usage: python deploy/build_skill_zip.py

The zip holds one folder, badger-audit/, so unzipping it into ~/.claude/skills installs the skill.
The build is reproducible (fixed dates, sorted files, LF line endings): the same skill always gives
the same zip, and tests/check_site.py fails if the zip no longer matches the skill folder.
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude" / "skills" / "badger-audit"
ZIP = ROOT / "site" / "downloads" / "badger-audit.zip"


def skill_files():
    """(name inside the zip, content) for every file of the skill, sorted, with LF line endings."""
    return [(f"badger-audit/{p.relative_to(SKILL).as_posix()}", p.read_bytes().replace(b"\r\n", b"\n"))
            for p in sorted(SKILL.rglob("*")) if p.is_file()]


def main():
    ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in skill_files():
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    print(f"{ZIP.relative_to(ROOT)}: {len(skill_files())} files, {ZIP.stat().st_size} bytes")


if __name__ == "__main__":
    main()

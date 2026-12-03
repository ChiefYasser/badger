#!/usr/bin/env python3
"""Packs the badger-audit skill into downloads/badger-audit.zip, the file people download from GitHub.

Usage: python deploy/build_skill_zip.py          rebuild the zip
       python deploy/build_skill_zip.py --check  fail if the zip no longer matches the skill (pipeline)

The zip holds one folder, badger-audit/, so unzipping it into ~/.claude/skills installs the skill.
The build is reproducible (fixed dates, sorted files, LF line endings): the same skill always gives
the same zip.
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude" / "skills" / "badger-audit"
ZIP = ROOT / "downloads" / "badger-audit.zip"


def skill_files():
    """(name inside the zip, content) for every file of the skill, sorted, with LF line endings."""
    return [(f"badger-audit/{p.relative_to(SKILL).as_posix()}", p.read_bytes().replace(b"\r\n", b"\n"))
            for p in sorted(SKILL.rglob("*")) if p.is_file()]


def check():
    if not ZIP.is_file():
        sys.exit(f"missing {ZIP.relative_to(ROOT)}: run python deploy/build_skill_zip.py")
    with zipfile.ZipFile(ZIP) as z:
        packed = {name: z.read(name) for name in z.namelist()}
    if packed != dict(skill_files()):
        sys.exit(f"{ZIP.relative_to(ROOT)} is out of date: run python deploy/build_skill_zip.py")
    print(f"{ZIP.relative_to(ROOT).as_posix()} matches the skill ({len(packed)} files)")


def build():
    ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in skill_files():
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    print(f"{ZIP.relative_to(ROOT).as_posix()}: {len(skill_files())} files, {ZIP.stat().st_size} bytes")


if __name__ == "__main__":
    check() if "--check" in sys.argv else build()

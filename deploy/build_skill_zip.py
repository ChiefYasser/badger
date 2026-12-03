#!/usr/bin/env python3
"""Packs each skill of .claude/skills into downloads/<skill>.zip, the files people download from GitHub.

Usage: python deploy/build_skill_zip.py          rebuild every zip
       python deploy/build_skill_zip.py --check  fail if a zip no longer matches its skill (pipeline)

Each zip holds one folder, <skill>/, with the skill files and the MIT LICENSE, so unzipping it into
~/.claude/skills installs the skill. The build is reproducible (fixed dates, sorted files, LF line
endings): the same skill always gives the same zip.
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".claude" / "skills"
DOWNLOADS = ROOT / "downloads"
LICENSE = ROOT / "LICENSE"


def skills():
    return sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())


def skill_files(skill):
    """(name inside the zip, content) for every file of the skill plus the licence, with LF endings."""
    files = [p for p in sorted(skill.rglob("*")) if p.is_file()] + [LICENSE]
    return [(f"{skill.name}/{p.name if p == LICENSE else p.relative_to(skill).as_posix()}",
             p.read_bytes().replace(b"\r\n", b"\n")) for p in files]


def check():
    problems = []
    expected = {f"{s.name}.zip" for s in skills()}
    for extra in sorted({p.name for p in DOWNLOADS.glob("*.zip")} - expected):
        problems.append(f"downloads/{extra} has no skill any more")
    for skill in skills():
        zip_path = DOWNLOADS / f"{skill.name}.zip"
        if not zip_path.is_file():
            problems.append(f"missing downloads/{zip_path.name}")
            continue
        with zipfile.ZipFile(zip_path) as z:
            packed = {name: z.read(name) for name in z.namelist()}
        if packed != dict(skill_files(skill)):
            problems.append(f"downloads/{zip_path.name} is out of date")
        else:
            print(f"downloads/{zip_path.name} matches the skill ({len(packed)} files)")
    if problems:
        sys.exit("\n".join(problems) + "\nrun: python deploy/build_skill_zip.py")


def build():
    DOWNLOADS.mkdir(exist_ok=True)
    for skill in skills():
        zip_path = DOWNLOADS / f"{skill.name}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in skill_files(skill):
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.external_attr = 0o644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data)
        print(f"downloads/{zip_path.name}: {len(skill_files(skill))} files, {zip_path.stat().st_size} bytes")


if __name__ == "__main__":
    check() if "--check" in sys.argv else build()

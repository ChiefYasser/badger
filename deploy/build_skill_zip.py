#!/usr/bin/env python3
"""Packs each skill of .claude/skills into downloads/<skill>.zip, the files people download from GitHub.

Usage: python deploy/build_skill_zip.py          rebuild every zip
       python deploy/build_skill_zip.py --check  fail if a zip no longer matches its skill (pipeline)

Each zip holds one folder, <skill>/, with the skill files and the MIT LICENSE, so unzipping it into
~/.claude/skills installs the skill. The build is reproducible (fixed dates, sorted files, LF line
endings): the same skill always gives the same zip. The website shows each zip's SHA-256 (the install commands verify it) and the size
of each file: building writes them into site/index.html, and --check fails if they are stale.
"""
import hashlib
import re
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


PAGE = ROOT / "site" / "index.html"


def page_values():
    """What site/index.html must show: the SHA-256 of each zip and the size of each file in it."""
    values = {}
    for skill in skills():
        zip_path = DOWNLOADS / f"{skill.name}.zip"
        if not zip_path.is_file():
            continue
        digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
        values[f'data-sha-of="{skill.name}">'] = digest
        values[f'data-sha-of="{skill.name}" data-short>'] = digest[:12]
        for name, data in skill_files(skill):
            values[f'data-size-of="{name}">'] = f"{len(data) / 1024:.1f} KB"
    return values


def sync_page(write):
    """Puts the real hashes and sizes in the page (write=True) or lists where they are stale."""
    page = PAGE.read_text(encoding="utf-8")
    stale = []
    for prefix, value in page_values().items():
        pattern = re.compile(re.escape(prefix) + r"([^<]*)<")
        for found in pattern.findall(page):
            if found != value:
                stale.append(f"site/index.html shows {prefix}{found}, expected {value}")
        page = pattern.sub(lambda m: f"{prefix}{value}<", page)
    if write:
        PAGE.write_text(page, encoding="utf-8", newline="\n")
    return stale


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
    problems += sync_page(write=False)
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
    sync_page(write=True)
    print("site/index.html: hashes and sizes updated")


if __name__ == "__main__":
    check() if "--check" in sys.argv else build()

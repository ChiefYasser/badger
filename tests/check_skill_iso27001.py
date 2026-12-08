#!/usr/bin/env python3
"""Verifie la competence /badger-iso27001 : les 93 controles, les comptes annonces et le projet
d'exemple.
Checks the /badger-iso27001 skill: the 93 controls, the counts it claims and its sample project.

La competence promet de couvrir la totalite de l'annexe A. C'est verifiable sans faire tourner le
modele : les 93 controles sont la ou ils n'y sont pas, et tous les fichiers qui annoncent un compte
doivent annoncer le meme.
The skill promises to cover the whole of Annex A. That is checkable without running the model: the
93 controls are either there or not, and every file that states a count must state the same one.

Usage: python tests/check_skill_iso27001.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude" / "skills" / "badger-iso27001"
SAMPLE = ROOT / "examples" / "iso-evidence"

# Les quatre themes de l'annexe A de la norme ISO/IEC 27001:2022.
# The four themes of Annex A of ISO/IEC 27001:2022.
THEMES = {"5": 37, "6": 8, "7": 14, "8": 34}
ROW = re.compile(r"^\| (\d+\.\d+) \| ([^|]+?) \| ([^|]*?) \|\s*$", re.M)
SECTION = re.compile(r"^### (Assessable|Not assessable) from a repository \((\d+)\)\s*$", re.M)

errors = []
controls_md = (SKILL / "controls.md").read_text(encoding="utf-8")

# 1. Les 93 controles sont la, une seule fois chacun, sans numero invente.
#    The 93 controls are there, once each, with no invented number.
expected = [f"{theme}.{n}" for theme, count in THEMES.items() for n in range(1, count + 1)]
rows = ROW.findall(controls_md)
numbers = [number for number, _, _ in rows]
seen = {}
for number in numbers:
    seen[number] = seen.get(number, 0) + 1

for number in expected:
    if number not in seen:
        errors.append(f"controls.md has no row for control {number}")
for number, times in sorted(seen.items()):
    if times > 1:
        errors.append(f"control {number} appears {times} times in controls.md")
    if number not in expected:
        errors.append(f"controls.md has a row for {number}, which is not an Annex A control")

# 2. Chaque ligne dit quelque chose : une preuve a chercher, ou une raison.
#    Every row says something: evidence to look for, or a reason.
for number, title, third in rows:
    if not title.strip():
        errors.append(f"control {number} has no title")
    if len(third.strip()) < 20:
        errors.append(f"control {number} has no usable evidence or reason: {third.strip()!r}")

# 3. Les comptes annonces par chaque section sont les comptes reels.
#    The count each section states is the real count.
sections = list(SECTION.finditer(controls_md))
if len(sections) != 8:
    errors.append(f"controls.md has {len(sections)} counted sections, expected 8 (two per theme)")

assessable, not_assessable = set(), set()
for index, section in enumerate(sections):
    start = section.end()
    end = sections[index + 1].start() if index + 1 < len(sections) else len(controls_md)
    found = {number for number, _, _ in ROW.findall(controls_md[start:end])}
    claimed = int(section.group(2))
    if len(found) != claimed:
        errors.append(f"{section.group(0).strip()} holds {len(found)} controls")
    (assessable if section.group(1) == "Assessable" else not_assessable).update(found)

overlap = assessable & not_assessable
if overlap:
    errors.append(f"these controls are in both lists: {sorted(overlap)}")
if len(assessable) + len(not_assessable) != len(expected):
    errors.append(
        f"{len(assessable)} assessable plus {len(not_assessable)} not assessable "
        f"is not {len(expected)}"
    )

# 4. Tous les fichiers qui annoncent un compte annoncent le meme.
#    Every file that states a count states the same one.
total, yes, no = len(expected), len(assessable), len(not_assessable)
claims = {
    SKILL / "SKILL.md": [f"{no} of the {total} controls", f"The {yes} assessable controls",
                         f"The {no} controls that are not assessable", f"{total} in total"],
    SKILL / "template.md": [f"each of the {yes} assessable controls", f"The {no} controls",
                            f"**{yes}**", f"**{no}**", f"**{total}**"],
    ROOT / "README.md": [f"all {total} Annex A controls", f"{yes} a repository can give evidence for",
                         f"the {no} it cannot"],
    ROOT / "site" / "index.html": [f"{total} Annex A controls, {yes} with evidence"],
}
for path, needed in claims.items():
    text = path.read_text(encoding="utf-8")
    for needle in needed:
        if needle not in text:
            errors.append(f"{path.relative_to(ROOT).as_posix()} does not say: {needle}")

# 5. Le projet d'exemple se prononce sur chacun des controles assessables.
#    The sample project takes a position on every assessable control.
fixture = json.loads((SAMPLE / "expected.json").read_text(encoding="utf-8"))
evidenced = [item["control"] for item in fixture["evidence"]]
gaps = list(fixture["gaps"])

for control in sorted(set(evidenced) & set(gaps)):
    errors.append(f"the sample claims {control} is both evidenced and a gap")
for control in sorted(set(evidenced) | set(gaps)):
    if control not in assessable:
        errors.append(f"the sample mentions {control}, which controls.md does not call assessable")
for control in sorted(assessable - set(evidenced) - set(gaps)):
    errors.append(f"the sample says nothing about {control}: add evidence for it or list it as a gap")
for control, reason in fixture["gaps"].items():
    if len(reason.strip()) < 15:
        errors.append(f"the gap on {control} has no usable reason: {reason!r}")

# 6. Chaque preuve annoncee est encore a l'endroit annonce.
#    Every announced piece of evidence is still where it is announced.
for item in fixture["evidence"]:
    target = SAMPLE / item["file"]
    if not target.is_file():
        errors.append(f"the sample lost {item['file']}, cited for {item['control']}")
        continue
    if item["marker"] not in target.read_text(encoding="utf-8"):
        errors.append(f"{item['file']} no longer holds the evidence for {item['control']}: {item['marker']!r}")

# 7. Les scanners du pipeline sautent aussi ce projet.
#    The pipeline's scanners skip this project too.
exclusions = {
    ".gitleaks.toml": "examples/iso-evidence/",
    ".semgrepignore": "examples/",
    ".github/workflows/pipeline.yml": "--skip-dirs /src/examples",
}
for name, needle in exclusions.items():
    path = ROOT / name
    if not path.is_file():
        errors.append(f"{name} is missing, so the sample project would fail the scanners")
    elif needle not in path.read_text(encoding="utf-8"):
        errors.append(f"{name} does not exclude the sample project ({needle})")

for error in errors:
    print("FAIL", error)
print(
    f"{len(seen)} controls ({yes} assessable, {no} not), "
    f"{len(evidenced)} pieces of evidence, {len(gaps)} declared gaps, {len(errors)} error(s)"
)
sys.exit(1 if errors else 0)

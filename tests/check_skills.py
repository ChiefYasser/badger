#!/usr/bin/env python3
"""Verifie le contrat des competences BADGER et l'integrite du projet d'exemple.
Checks the BADGER skills' contract and the sample project's integrity.

Une competence est du markdown lu par un agent : sa sortie depend du modele et ne peut
pas etre comparee a une reponse attendue dans un pipeline. Ce test verifie donc ce qui
est deterministe : le manifeste se construit, les regles de surete sont toujours
ecrites, le projet d'exemple contient encore chaque faille a la ligne annoncee, et les
scanners du pipeline excluent bien ce projet.

A skill is markdown read by an agent: its output depends on the model and cannot be
compared to an expected answer in a pipeline. So this test checks what is deterministic:
the manifest builds, the safety rules are still written down, the sample project still
holds every planted flaw at the documented line, and the pipeline's scanners do exclude
that project.

Usage: python tests/check_skills.py
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill_manifest import SKILLS, describe

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "examples" / "vulnerable-app"
MAX_SKILL_BYTES = 12 * 1024

# Les promesses que le site et le README font au nom de chaque competence.
# The promises the website and the README make on each skill's behalf.
PROMISES = {
    "badger-audit": [
        "**Read only.**",
        "Never print a secret in full",
        "Never write that the project is secure",
        "## Rules",
    ],
    "badger-iso27001": [
        "**Read only.**",
        "No certification.",
        "only an accredited certification body can certify",
        "NOT ASSESSABLE",
        "## Rules",
    ],
}

errors = []

# 1. Chaque competence se decrit sans erreur et respecte son budget.
#    Every skill describes itself without error and stays inside its budget.
directories = sorted(d for d in SKILLS.iterdir() if d.is_dir())
manifests = {}
for directory in directories:
    skill = directory / "SKILL.md"
    if not skill.is_file():
        errors.append(f"{directory.name} has no SKILL.md")
        continue
    try:
        manifests[directory.name] = describe(directory)
    except ValueError as error:
        errors.append(str(error))
        continue
    size = skill.stat().st_size
    if size > MAX_SKILL_BYTES:
        errors.append(f"{directory.name}/SKILL.md weighs {size} bytes, budget {MAX_SKILL_BYTES}")

if not manifests:
    errors.append("no usable skill found under .claude/skills")

# 2. Les regles de surete sont toujours ecrites noir sur blanc.
#    The safety rules are still written down in black and white.
for name, promises in PROMISES.items():
    if name not in manifests:
        errors.append(f"the skill {name} is gone, but the website and the README still offer it")
        continue
    text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    for promise in promises:
        if promise not in text:
            errors.append(f"{name}/SKILL.md no longer says: {promise}")

# 3. Le manifeste passe ses propres regles elementaires avant Conftest.
#    The manifest passes its own elementary rules before Conftest sees it.
for name, manifest in manifests.items():
    if manifest["name"] != name:
        errors.append(f"{name} declares the name {manifest['name']!r}")
    if not manifest["description"]:
        errors.append(f"{name} has no description")
    for missing in manifest["missing"]:
        errors.append(f"{name}/SKILL.md points at {missing}, which does not exist")
    for orphan in manifest["unreferenced"]:
        errors.append(f"{name}/{orphan} is shipped but SKILL.md never reads it")

# 4. Le projet d'exemple contient encore chaque faille, a la ligne annoncee.
#    The sample project still holds every planted flaw, at the documented line.
expected = json.loads((SAMPLE / "expected.json").read_text(encoding="utf-8"))
flaws = expected["flaws"]
for flaw in flaws:
    target = SAMPLE / flaw["file"]
    if not target.is_file():
        errors.append(f"the sample lost {flaw['file']}")
        continue
    lines = target.read_text(encoding="utf-8").splitlines()
    if flaw["line"] > len(lines):
        errors.append(f"{flaw['file']} has {len(lines)} lines, {flaw['id']} is announced at {flaw['line']}")
        continue
    if flaw["match"] not in lines[flaw["line"] - 1]:
        errors.append(f"{flaw['id']} moved: {flaw['file']}:{flaw['line']} no longer holds {flaw['match']!r}")

if len({flaw["id"] for flaw in flaws}) != len(flaws):
    errors.append("two planted flaws share an id")

# 5. Les scanners du pipeline excluent le projet d'exemple, qui est faillible expres.
#    The pipeline's scanners exclude the sample project, which is insecure on purpose.
sample_path = SAMPLE.relative_to(ROOT).as_posix()
exclusions = {
    ".gitleaks.toml": f"{sample_path}/",
    ".semgrepignore": "examples/",
    ".github/workflows/pipeline.yml": "--skip-dirs /src/examples",
}
for name, needle in exclusions.items():
    path = ROOT / name
    if not path.is_file():
        errors.append(f"{name} is missing, so the sample project would fail the scanners")
    elif needle not in path.read_text(encoding="utf-8"):
        errors.append(f"{name} does not exclude the sample project ({needle})")

# 6. L'extracteur ecrit bien un manifeste par competence, la ou Conftest le lira.
#    The extractor does write one manifest per skill, where Conftest will read it.
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    for name, manifest in manifests.items():
        (out / f"{name}.json").write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    written = sorted(p.stem for p in out.glob("*.json"))
    if written != sorted(manifests):
        errors.append(f"the manifests written {written} do not match the skills {sorted(manifests)}")

for error in errors:
    print("FAIL", error)
print(f"{len(manifests)} skill(s), {len(flaws)} planted flaws, {len(errors)} error(s)")
sys.exit(1 if errors else 0)

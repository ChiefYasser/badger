#!/usr/bin/env python3
"""Decrit chaque competence BADGER en JSON, pour que Conftest puisse la juger.
Describes every BADGER skill as JSON so Conftest can judge it.

Une competence est du markdown : rien ne s'execute, donc le seul contrat verifiable
automatiquement est son manifeste. Ce script le rend lisible par une regle Rego.
A skill is markdown: nothing runs, so the only contract a machine can check is its
manifest. This script turns that manifest into something a Rego rule can read.

Usage: python tests/skill_manifest.py <output-directory>
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".claude" / "skills"
SCRIPT_SUFFIXES = (".sh", ".bash", ".py")
LINK = re.compile(r"\]\(([^)]+)\)")


def front_matter(text, source):
    """Lit l'en-tete YAML, qui ne contient que des paires cle: valeur.
    Reads the YAML header, which only ever holds key: value pairs."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end < 0:
        raise ValueError(f"{source}: the front matter is opened but never closed")
    fields = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if ": " not in line:
            raise ValueError(f"{source}: cannot read the front matter line {line!r}")
        key, value = line.split(": ", 1)
        fields[key.strip().replace("-", "_")] = value.strip().strip("\"'")
    return fields, text[end + 4:]


def local_links(body):
    """Ne garde que les liens vers un fichier voisin. / Keeps only links to a neighbouring file."""
    found = []
    for target in LINK.findall(body):
        target = target.split("#")[0].strip()
        if target and not re.match(r"^(https?:|mailto:|/)", target):
            found.append(target)
    return sorted(set(found))


def describe(directory):
    skill = directory / "SKILL.md"
    fields, body = front_matter(skill.read_text(encoding="utf-8"), skill.name)
    files = sorted(p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file())

    # Un script est le seul endroit ou une competence peut executer du code.
    # A script is the only place where a skill can run code.
    scripts = []
    for name in files:
        if name.endswith(SCRIPT_SUFFIXES):
            scripts.append({"path": name, "run": (directory / name).read_text(encoding="utf-8")})

    referenced = local_links(body)
    return {
        "directory": directory.name,
        "name": fields.get("name", ""),
        "description": fields.get("description", ""),
        "argument_hint": fields.get("argument_hint", ""),
        "fields": sorted(fields),
        "files": files,
        "scripts": scripts,
        "referenced": referenced,
        "missing": [f for f in referenced if f not in files],
        "unreferenced": [f for f in files if f != "SKILL.md" and f not in referenced],
    }


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[-1])
        return 2
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    directories = sorted(d for d in SKILLS.iterdir() if (d / "SKILL.md").is_file())
    if not directories:
        print("ERROR: no skill with a SKILL.md under .claude/skills")
        return 1
    for directory in directories:
        manifest = describe(directory)
        (out / f"{directory.name}.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    print(f"{len(directories)} skill manifest(s) written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

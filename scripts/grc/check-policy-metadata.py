#!/usr/bin/env python3
"""FR : Verifie le controle CTL-GOV-01 : chaque politique Rego possede un bloc METADATA avec un
     identifiant de controle existant dans governance/controls.yaml, au moins une reference normative,
     et un fichier de test contenant au moins un test negatif (denied) et un test positif (allowed).
EN : Enforces control CTL-GOV-01: every Rego policy has a METADATA block with a control id that exists
     in governance/controls.yaml, at least one framework reference, and a test file with at least one
     negative test (denied) and one positive test (allowed).

Usage : python3 scripts/grc/check-policy-metadata.py
Sortie / Output : governance/politiques.json (inventaire des politiques pour les matrices et le tableau de bord).
"""

import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML manquant / missing: pip install pyyaml")

ROOT = Path(__file__).resolve().parents[2]
POLICY_DIRS = [ROOT / "policies" / "terraform", ROOT / "policies" / "kubernetes"]
CONTROLS = ROOT / "governance" / "controls.yaml"
OUTPUT = ROOT / "governance" / "politiques.json"


def parse_metadata(text):
    """FR : Extrait le bloc '# METADATA' en YAML. / EN : Extracts the '# METADATA' block as YAML."""
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == "# METADATA")
    except StopIteration:
        return None
    block = []
    for line in lines[start + 1 :]:
        if not line.startswith("#"):
            break
        block.append(line[2:] if line.startswith("# ") else line[1:])
    return yaml.safe_load("\n".join(block)) or {}


def main():
    controls = {c["id"] for c in yaml.safe_load(CONTROLS.read_text(encoding="utf-8"))["controles"]}
    errors = []
    inventory = []

    for directory in POLICY_DIRS:
        for policy in sorted(directory.glob("*.rego")):
            if policy.name.endswith("_test.rego"):
                continue
            text = policy.read_text(encoding="utf-8")
            meta = parse_metadata(text)
            rel = policy.relative_to(ROOT).as_posix()
            if meta is None:
                errors.append(f"{rel} : bloc METADATA absent / missing METADATA block")
                continue
            custom = meta.get("custom", {})
            control = custom.get("controle")
            if control not in controls:
                errors.append(f"{rel} : controle inconnu ou absent / unknown or missing control: {control}")
            refs = {k: v for k, v in custom.items() if k in ("iso27001", "cis", "nist_800_53") and v}
            if not refs:
                errors.append(f"{rel} : aucune reference normative / no framework reference")

            test_file = policy.with_name(policy.stem + "_test.rego")
            if not test_file.exists():
                errors.append(f"{rel} : fichier de test absent / missing test file")
                negatives = positives = 0
            else:
                tests = test_file.read_text(encoding="utf-8")
                negatives = len(re.findall(r"^test_\w*denied\w*\s+if", tests, re.MULTILINE))
                positives = len(re.findall(r"^test_\w*(allowed|ignored)\w*\s+if", tests, re.MULTILINE))
                if negatives == 0:
                    errors.append(f"{rel} : aucun test negatif (test_*denied*) / no negative test")
                if positives == 0:
                    errors.append(f"{rel} : aucun test positif (test_*allowed*) / no positive test")

            inventory.append(
                {
                    "fichier": rel,
                    "package": re.search(r"^package\s+(\S+)", text, re.MULTILINE).group(1),
                    "titre": meta.get("title", ""),
                    "controle": control,
                    "severite": custom.get("severite", ""),
                    "referentiels": refs,
                    "tests_negatifs": negatives,
                    "tests_positifs": positives,
                }
            )

    OUTPUT.write_text(json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    if errors:
        for err in errors:
            print("ERREUR :", err, file=sys.stderr)
        sys.exit(1)
    print(f"{len(inventory)} politiques conformes a CTL-GOV-01, inventaire : {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""FR : Genere le rapport de tests des cinq scenarios (livrable du cahier des charges) a partir des
     fichiers JSON de tests/resultats/scenarios/ : derniere execution de chaque scenario, horodatages
     d'injection, de detection et de correction, delai de detection, mecanisme, et le tableau des
     indicateurs de reussite.
EN : Generates the five-scenario test report (specification deliverable) from the JSON files in
     tests/resultats/scenarios/: latest run of each scenario, injection, detection and correction
     timestamps, detection delay, mechanism, and the success indicators table.

Usage : python3 scripts/grc/scenarios-report.py  ->  tests/resultats/scenarios/rapport.md
"""

import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "tests" / "resultats" / "scenarios"
OUT = DIR / "rapport.md"


def parse(ts):
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")


def latest_runs():
    runs = {}
    for f in sorted(DIR.glob("S[1-5]-*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        runs[data["scenario"]] = (f.name, data)
    return runs


def phase_time(data, phase):
    for step in data.get("etapes", []):
        if step["phase"] == phase:
            return step["horodatage"]
    return None


def main():
    runs = latest_runs()
    lines = ["# Rapport de tests des scenarios de non-conformite", "",
             "Genere par `scripts/grc/scenarios-report.py` a partir de `tests/resultats/scenarios/`. Derniere execution de chaque scenario.", "",
             "| Scenario | Titre | Controle | Injection (UTC) | Detection (UTC) | Delai | Correction (UTC) | Mecanisme | Resultat |",
             "|---|---|---|---|---|---|---|---|---|"]
    detected = 0
    drift_delay = None
    for sid in ["S1", "S2", "S3", "S4", "S5"]:
        if sid not in runs:
            lines.append(f"| {sid} | non execute | | | | | | | a faire |")
            continue
        _, d = runs[sid]
        inj, det, cor = phase_time(d, "injection"), phase_time(d, "detection"), phase_time(d, "correction")
        delay = f"{int((parse(det) - parse(inj)).total_seconds())} s" if inj and det else "-"
        if sid == "S4" and inj and det:
            drift_delay = int((parse(det) - parse(inj)).total_seconds())
        ok = d.get("resultat") == "detecte"
        detected += ok
        lines.append(f"| {sid} | {d['titre']} | {d['controle']} | {inj or '-'} | {det or '-'} | {delay} | {cor or '-'} | {d.get('mecanisme', '')} | {'detecte et bloque' if ok else 'NON detecte'} |")
    lines += ["", "## Indicateurs de reussite", "", "| Indicateur | Cible | Mesure |", "|---|---|---|",
              f"| Scenarios de non-conformite detectes et bloques | 5 sur 5 | {detected} sur 5 |",
              f"| Delai de detection d'une derive de configuration (S4) | moins de 15 minutes | {'%d s dans le scenario, 10 min au plus en exploitation (planification)' % drift_delay if drift_delay is not None else 'non mesure'} |",
              "", "## Detail des etapes", ""]
    for sid in ["S1", "S2", "S3", "S4", "S5"]:
        if sid in runs:
            name, d = runs[sid]
            lines.append(f"### {sid} : {d['titre']} (`{name}`)")
            lines.append("")
            for step in d.get("etapes", []):
                lines.append(f"- {step['horodatage']} {step['phase']} : {step['detail']}")
            lines.append("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"ecrit / written: {OUT.relative_to(ROOT)} ({detected}/5 detectes)")


if __name__ == "__main__":
    main()

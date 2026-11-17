#!/usr/bin/env python3
"""FR : Genere les matrices de gouvernance a partir de governance/controls.yaml et governance/risques.yaml.
EN : Generates the governance matrices from governance/controls.yaml and governance/risques.yaml.

Sorties / Outputs (Markdown, versionnes pour le rapport / committed for the report) :
  governance/matrice-controles.md   controles <-> referentiels <-> politiques <-> scenarios / controls mapping
  governance/matrice-risques.md     registre des risques et risque residuel / risk register and residual risk
  governance/couverture.json        statistiques pour le tableau de bord de conformite / compliance dashboard stats

Usage : python3 scripts/grc/generate-matrix.py
Dependance / Dependency : PyYAML (pip install pyyaml).
"""

import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML manquant : uv pip install pyyaml (ou pip install pyyaml)")

ROOT = Path(__file__).resolve().parents[2]
GOV = ROOT / "governance"

FRAMEWORK_LABELS = {
    "iso27001_2022": "ISO/IEC 27001:2022 Annexe A",
    "cis": "CIS Benchmarks / Controls",
    "nist_800_53": "NIST SP 800-53 rev5",
    "dnssi": "DNSSI (DGSSI)",
    "loi_05_20": "Loi n° 05-20",
}


def load(name):
    with open(GOV / name, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def join(values):
    if not values:
        return "-"
    return "<br>".join(str(v) for v in values)


def write_controls_matrix(controls):
    lines = []
    lines.append("# Matrice de correspondance des controles")
    lines.append("")
    lines.append("Document genere par `scripts/grc/generate-matrix.py` a partir de `governance/controls.yaml`.")
    lines.append("Ne pas modifier a la main.")
    lines.append("")
    lines.append("## 1. Controles et referentiels")
    lines.append("")
    header = ["Controle", "Titre", "Type"] + list(FRAMEWORK_LABELS.values()) + ["Scenarios", "Statut"]
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "---|" * len(header))
    for ctl in controls:
        refs = ctl.get("referentiels", {})
        row = [
            ctl["id"],
            ctl["titre"],
            ctl["type"],
        ]
        for key in FRAMEWORK_LABELS:
            row.append(join(refs.get(key, [])))
        row.append(join(ctl.get("scenarios", [])))
        row.append(ctl.get("statut", "planifie"))
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    lines.append("## 2. Mise en oeuvre et preuves")
    lines.append("")
    lines.append("| Controle | Exigence verifiable | Mise en oeuvre | Preuve |")
    lines.append("|---|---|---|---|")
    for ctl in controls:
        lines.append(
            "| {id} | {exigence} | {impl} | {preuve} |".format(
                id=ctl["id"],
                exigence=ctl["exigence"],
                impl=join(ctl.get("mise_en_oeuvre", [])),
                preuve=ctl.get("preuve", "-"),
            )
        )
    lines.append("")
    lines.append("## 3. Vue par referentiel")
    lines.append("")
    for key, label in FRAMEWORK_LABELS.items():
        index = {}
        for ctl in controls:
            for ref in ctl.get("referentiels", {}).get(key, []):
                index.setdefault(ref, []).append(ctl["id"])
        if not index:
            continue
        lines.append(f"### {label}")
        lines.append("")
        lines.append("| Exigence du referentiel | Controles BADGER |")
        lines.append("|---|---|")
        for ref in sorted(index):
            lines.append(f"| {ref} | {', '.join(index[ref])} |")
        lines.append("")
    return "\n".join(lines) + "\n"


def write_risk_matrix(risks):
    lines = []
    lines.append("# Registre des risques")
    lines.append("")
    lines.append("Document genere par `scripts/grc/generate-matrix.py` a partir de `governance/risques.yaml`.")
    lines.append("")
    lines.append("| Risque | Titre | STRIDE | V | I | Criticite | Controles | Validation | V res. | I res. | Crit. res. | Proprietaire |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for risk in risks:
        res = risk.get("residuel", {})
        lines.append(
            "| {id} | {titre} | {stride} | {v} | {i} | {c} | {ctl} | {val} | {vr} | {ir} | {cr} | {own} |".format(
                id=risk["id"],
                titre=risk["titre"],
                stride=risk.get("menace_stride", "-"),
                v=risk["vraisemblance"],
                i=risk["impact"],
                c=risk["criticite"],
                ctl=", ".join(risk.get("controles", [])),
                val=", ".join(risk.get("validation", [])) or "-",
                vr=res.get("vraisemblance", "-"),
                ir=res.get("impact", "-"),
                cr=res.get("criticite", "-"),
                own=risk.get("proprietaire", "-"),
            )
        )
    lines.append("")
    lines.append("## Cartographie avant et apres traitement")
    lines.append("")
    lines.append("| Risque | Criticite initiale | Criticite residuelle | Reduction |")
    lines.append("|---|---|---|---|")
    for risk in risks:
        initial = risk["criticite"]
        residual = risk.get("residuel", {}).get("criticite", initial)
        lines.append(f"| {risk['id']} | {initial} | {residual} | {initial - residual} |")
    return "\n".join(lines) + "\n"


def coverage(controls, risks):
    by_status = {}
    for ctl in controls:
        by_status[ctl.get("statut", "planifie")] = by_status.get(ctl.get("statut", "planifie"), 0) + 1
    scenario_cov = {}
    for ctl in controls:
        for sc in ctl.get("scenarios", []):
            scenario_cov.setdefault(sc, []).append(ctl["id"])
    return {
        "controles_total": len(controls),
        "controles_par_statut": by_status,
        "risques_total": len(risks),
        "risques_criticite_initiale": sum(r["criticite"] for r in risks),
        "risques_criticite_residuelle": sum(r.get("residuel", {}).get("criticite", r["criticite"]) for r in risks),
        "scenarios_couverts": scenario_cov,
    }


def check_consistency(controls, risks):
    ids = {ctl["id"] for ctl in controls}
    errors = []
    for risk in risks:
        for ctl in risk.get("controles", []):
            if ctl not in ids:
                errors.append(f"{risk['id']} reference un controle inconnu : {ctl}")
    seen = set()
    for ctl in controls:
        if ctl["id"] in seen:
            errors.append(f"identifiant de controle duplique : {ctl['id']}")
        seen.add(ctl["id"])
        if not ctl.get("referentiels"):
            errors.append(f"{ctl['id']} sans referentiel")
    return errors


def main():
    controls = load("controls.yaml")["controles"]
    risks = load("risques.yaml")["risques"]

    errors = check_consistency(controls, risks)
    if errors:
        for err in errors:
            print("ERREUR :", err, file=sys.stderr)
        sys.exit(1)

    (GOV / "matrice-controles.md").write_text(write_controls_matrix(controls), encoding="utf-8", newline="\n")
    (GOV / "matrice-risques.md").write_text(write_risk_matrix(risks), encoding="utf-8", newline="\n")
    (GOV / "couverture.json").write_text(
        json.dumps(coverage(controls, risks), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"{len(controls)} controles, {len(risks)} risques : matrices generees dans {GOV}")


if __name__ == "__main__":
    main()

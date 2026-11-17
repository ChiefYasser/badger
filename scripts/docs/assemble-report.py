#!/usr/bin/env python3
"""FR : Assemble le rapport de PFA a partir des chapitres Markdown (docs/rapport/chapitres/), des
     matrices generees et des annexes, puis produit un Markdown unique et un document Word avec la
     charte du projet (md2docx). Les figures referencees par chemin relatif sont inserees.
EN : Assembles the PFA report from the Markdown chapters (docs/rapport/chapitres/), the generated
     matrices and the annexes, then produces a single Markdown and a Word document with the project
     style (md2docx). Figures referenced by relative path are inserted.

Usage : python3 scripts/docs/assemble-report.py
Sorties / Outputs : docs/rapport/PFA-5IIR-SecureIaC-LAGRINI-NMAR-Rapport.md et .docx
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[2]
CHAPTERS = ROOT / "docs" / "rapport" / "chapitres"
OUT_MD = ROOT / "docs" / "rapport" / "PFA-5IIR-SecureIaC-LAGRINI-NMAR-Rapport.md"
OUT_DOCX = ROOT / "docs" / "rapport" / "PFA-5IIR-SecureIaC-LAGRINI-NMAR-Rapport.docx"

FRONT = """# Projet de Fin d'Annee : BADGER, chaine DevSecOps Policy-as-Code pour une infrastructure hybride

**Ecole Marocaine des Sciences de l'Ingenieur, 5IIR, option Cybersecurite et Infrastructure Reseaux, 2026/2027**

Projet de Fin d'Annee, 5IIR, option Cybersecurite et Infrastructure Reseaux

Realise par : Mohamed Abdellah LAGRINI, Yasser NMAR

Encadrante academique : Pr. Hafssa NACIRI

Sujet : Conception et mise en oeuvre d'une chaine DevSecOps « Policy-as-Code » pour le deploiement securise et la supervision automatisee d'une infrastructure hybride (cloud public et on-premise), acronyme SecureIaC Pipeline

## Remerciements

Nous remercions Pr. Hafssa NACIRI pour son encadrement, la clarte du cahier des charges et ses exigences de rigueur tout au long des six semaines. Nous remercions egalement le corps enseignant de la filiere Cybersecurite et Infrastructure Reseaux de l'EMSI pour les enseignements qui ont rendu ce projet possible, ainsi que les communautes des projets libres utilises (Terraform, OPA, Kyverno, Vault, Prometheus, Floci), sans lesquels un laboratoire complet a cout nul n'aurait pas ete realisable.

## Resume

BADGER est une chaine DevSecOps « Policy-as-Code » concue pour une societe de services financiers exploitant un systeme d'information hybride. L'infrastructure est entierement decrite en Terraform et configuree par Ansible, puis soumise a un pipeline GitHub Actions en sept etapes : analyse de syntaxe, detection de secrets, analyse statique, construction et scan des images avec nomenclature logicielle et signature, evaluation de onze politiques Rego sur le plan Terraform, approbation manuelle et deploiement verifie. Les secrets sont fournis par HashiCorp Vault (authentification OIDC du pipeline, identifiants de base de donnees dynamiques, injection dans les pods). La supervision repose sur Prometheus, Loki et Grafana ; la derive de configuration est detectee en moins de quinze minutes par une fonction serverless et un plan Terraform planifie. Chaque controle technique est relie a ISO/IEC 27001:2022, aux CIS Benchmarks, a NIST SP 800-53, a la DNSSI et a la loi 05-20, et chaque execution produit un lot de preuves signe. Les cinq scenarios de non-conformite du cahier des charges ont ete detectes et bloques dans un laboratoire realise sans aucun service payant.

Mots-cles : DevSecOps, Policy-as-Code, Infrastructure as Code, HashiCorp Vault, detection de derive.

## Abstract

BADGER is a Policy-as-Code DevSecOps chain designed for a financial services company running a hybrid information system. The infrastructure is fully described in Terraform and configured with Ansible, then submitted to a seven-stage GitHub Actions pipeline: syntax analysis, secret detection, static analysis, image build and scan with software bill of materials and signature, evaluation of eleven Rego policies on the Terraform plan, manual approval and verified deployment. Secrets are provided by HashiCorp Vault (OIDC pipeline authentication, dynamic database credentials, pod injection). Monitoring relies on Prometheus, Loki and Grafana; configuration drift is detected within fifteen minutes by a serverless function and a scheduled Terraform plan. Every technical control maps to ISO/IEC 27001:2022, CIS Benchmarks, NIST SP 800-53, the Moroccan DNSSI and law 05-20, and every run produces a signed evidence bundle. The five non-compliance scenarios of the specification were detected and blocked in a lab built without any paid service.

Keywords: DevSecOps, Policy-as-Code, Infrastructure as Code, HashiCorp Vault, drift detection.

## Table des matieres

[[TOC]]

## Liste des figures, des tableaux et des abreviations

| Figure | Titre | Section |
|---|---|---|
| 2.1 | Architecture globale de BADGER, zones de confiance Z0 a Z7 | 2.3 |
| 2.2 | Arborescence des modules et environnements Terraform | 2.4.1 |
| 2.3 | Pipeline en sept etapes, portes de securite et flux des preuves | 2.4.2 |

Les tableaux sont numerotes implicitement par section ; les principaux sont le modele de menaces (2.2.2),
le registre des risques (2.2.3), le catalogue des politiques (2.4.3), les etapes du pipeline (2.4.2),
le protocole de test (3.2), les resultats des scenarios (3.3) et les indicateurs (3.4).

| Abreviation | Signification |
|---|---|
| CI/CD | Integration continue et deploiement continu |
| CIS | Center for Internet Security |
| CVE | Common Vulnerabilities and Exposures |
| DGSSI | Direction Generale de la Securite des Systemes d'Information |
| DNSSI | Directive Nationale de la Securite des Systemes d'Information |
| IaC | Infrastructure as Code |
| IMDS | Instance Metadata Service |
| OIDC | OpenID Connect |
| OPA | Open Policy Agent |
| OSCAL | Open Security Controls Assessment Language |
| PSA | Pod Security Admission |
| SBOM | Software Bill of Materials |
| SG | Security Group (groupe de securite) |
| STRIDE | Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege |
| TTL | Time To Live (duree de vie) |
| VPC | Virtual Private Cloud |
"""

ORDER = ["00-introduction.md", "01-etat-de-l-art.md", "02-conception.md", "03-implementation.md", "04-conclusion.md"]


def strip_draft_note(text):
    """FR : Retire le paragraphe « Brouillon ... » des chapitres (jusqu'a la ligne vide).
    EN : Removes the draft note paragraph from the chapters (up to the blank line)."""
    kept = []
    skipping = False
    for line in text.splitlines():
        if line.startswith("Brouillon"):
            skipping = True
        if skipping and not line.strip():
            skipping = False
            continue
        if not skipping:
            kept.append(line)
    return "\n".join(kept) + "\n"


def demote(text, levels=2):
    """FR : Abaisse les titres des annexes pour les tenir hors de la table des matieres.
    EN : Demotes annex headings to keep them out of the table of contents."""
    out = []
    for line in text.splitlines():
        if line.startswith("#"):
            line = "#" * levels + line
        out.append(line)
    return "\n".join(out) + "\n"


def after_title(path, lines):
    """FR : Contenu d'un fichier genere sans son titre et sa note d'en-tete.
    EN : Generated file body without its title and header note."""
    return path.read_text(encoding="utf-8").split("\n", lines)[lines]


def main():
    parts = [FRONT]
    for name in ORDER:
        parts.append(strip_draft_note((CHAPTERS / name).read_text(encoding="utf-8")))
    parts.append("# Bibliographie\n\n" + after_title(ROOT / "docs" / "rapport" / "references.md", 2))
    parts.append("# Annexes\n\n## Annexe A : matrice de correspondance des controles\n\n" + demote(after_title(ROOT / "governance" / "matrice-controles.md", 4)))
    parts.append("## Annexe B : registre des risques\n\n" + demote(after_title(ROOT / "governance" / "matrice-risques.md", 2)))
    scen = ROOT / "tests" / "resultats" / "scenarios" / "rapport.md"
    if scen.exists():
        parts.append("## Annexe C : rapport de tests des scenarios\n\n" + demote(after_title(scen, 2)))
    weekly = []
    for f in sorted(p.name for p in (ROOT / "docs" / "suivi").glob("semaine-*.md")):
        text = (ROOT / "docs" / "suivi" / f).read_text(encoding="utf-8")
        weekly.append(demote(text))
    parts.append("## Annexe D : comptes rendus hebdomadaires\n\n" + "\n\n".join(weekly))
    ia_title, ia_body = (ROOT / "docs" / "rapport" / "annexe-ia.md").read_text(encoding="utf-8").split("\n", 1)
    parts.append("## Annexe E : " + ia_title.lstrip("# ").replace("Annexe : ", "") + "\n" + demote(ia_body))
    text = "\n\n".join(parts)
    # FR : figures : chemins relatifs depuis docs/rapport/. / EN : figures: paths relative to docs/rapport/.
    text = text.replace("](../../architecture/", "](../architecture/")
    OUT_MD.write_text(text, encoding="utf-8", newline="\n")
    words = len(re.findall(r"\w+", text))
    print(f"ecrit / written: {OUT_MD.relative_to(ROOT)} ({words} mots, environ {words // 400} pages)")
    from md2docx import convert  # noqa: PLC0415
    convert(str(OUT_MD), str(OUT_DOCX))


if __name__ == "__main__":
    main()

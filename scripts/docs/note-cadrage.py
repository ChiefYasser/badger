#!/usr/bin/env python3
"""FR : Genere la note de cadrage du projet BADGER (document Word a presenter a l'encadrante) :
     contexte, problematique, objectifs, architecture, choix techniques justifies, planning sur six
     semaines, repartition du binome, livrables. Charte : titres bleu marine et bleu, tableaux a
     en-tete bleu clair, phrases courtes.
EN : Generates the BADGER project scoping note (Word document for the academic supervisor): context,
     problem statement, objectives, architecture, justified technical choices, six-week schedule, team
     split, deliverables. Style: navy and blue headings, light-blue table headers, short sentences.

Usage : python3 scripts/docs/note-cadrage.py  ->  docs/rapport/BADGER-Note-de-cadrage.docx
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "rapport" / "BADGER-Note-de-cadrage.docx"
DIAGRAM = ROOT / "docs" / "architecture" / "badger-architecture.png"
PIPELINE = ROOT / "docs" / "architecture" / "badger-pipeline.png"

NAVY = RGBColor(0x1F, 0x49, 0x7D)
BLUE = RGBColor(0x2E, 0x74, 0xB5)
GREY = RGBColor(0x59, 0x59, 0x59)
HEADER_FILL = "DDEBF7"
BAND_FILL = "F2F7FC"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.color.rgb = BLUE if level > 0 else NAVY
    run.font.size = Pt(14 if level == 1 else 12)
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    return p


def para(doc, text, bold=False, italic=False, size=11, color=None, align=None, after=4):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    return p


def bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(item).font.size = Pt(11)
        p.paragraph_format.space_after = Pt(2)


def table(doc, headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(10)
        shade(cell, HEADER_FILL)
    for r, row in enumerate(rows):
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(value)
            run.font.size = Pt(10)
            if r % 2 == 1:
                shade(cells[i], BAND_FILL)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(doc, path, caption, width_cm=17):
    if not path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = c.add_run(caption)
    run.italic = True
    run.font.size = Pt(9)
    run.font.color.rgb = GREY


def main():
    doc = Document()
    for section in doc.sections:
        section.left_margin = section.right_margin = Cm(2.2)
        section.top_margin = section.bottom_margin = Cm(2)
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    para(doc, "Note de cadrage du Projet de Fin d'Annee", bold=True, size=20, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    para(doc, "BADGER : chaine DevSecOps « Policy-as-Code » pour une infrastructure hybride", bold=True, size=13, color=BLUE, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)

    para(doc, "Realise par :", bold=True, after=0)
    bullets(doc, ["Mohamed Abdellah LAGRINI", "Yasser NMAR"])
    para(doc, "Classe : 5IIR, option Cybersecurite et Infrastructure Reseaux, EMSI", bold=True, after=0)
    para(doc, "Encadrante academique : Pr. Hafssa NACIRI", bold=True, after=0)
    para(doc, "Sujet du guide : SecureIaC Pipeline, groupe 5", bold=True, after=0)
    para(doc, "Periode : du 16 novembre au 27 decembre 2026 (six semaines), soutenance la semaine du 4 janvier 2027", bold=True, after=10)

    heading(doc, "1. Pourquoi ce projet")
    para(doc, "Une societe de services financiers de Casablanca exploite un systeme d'information hybride. Le coeur bancaire reste dans son centre de donnees. Les nouvelles applications client sont deployees dans le cloud public. L'infrastructure est decrite en code (Terraform) et configuree par Ansible.")
    para(doc, "Un audit interne a releve trois incidents en six mois. Un port SSH a ete ouvert a tout Internet. Une cle d'acces cloud a ete commitee en clair dans un depot. Une regle de pare-feu a ete modifiee a la main en production puis oubliee. Aucun de ces ecarts n'a ete detecte par un controle automatique. La loi n° 05-20 et les directives de la DGSSI exigent pourtant de demontrer la maitrise et la tracabilite des configurations.")
    para(doc, "La question posee est la suivante : comment integrer la securite des l'ecriture du code d'infrastructure, bloquer automatiquement tout deploiement non conforme, gerer les secrets sans jamais les exposer, puis detecter en continu la derive de configuration, de maniere reproductible et auditable ?", italic=True)

    heading(doc, "2. Notre reponse : BADGER")
    para(doc, "BADGER est le nom de notre solution. Il signifie Build, Automation, Detection, Governance, Evaluation et Reporting. Le ratel (honey badger) symbolise la tenacite face aux menaces. Concretement, BADGER est une chaine de deploiement ou chaque changement d'infrastructure passe par sept controles automatiques avant d'atteindre la production, et ou chaque controle est relie a une exigence normative.")
    bullets(doc, [
        "Build : toute l'infrastructure est creee depuis du code, jamais a la main.",
        "Automation : aucune etape manuelle, sauf l'approbation finale de production.",
        "Detection : secrets, mauvaises configurations, vulnerabilites, derive, anomalies.",
        "Governance : chaque politique technique cite le controle ISO/IEC 27001:2022, CIS, NIST ou DNSSI qu'elle met en oeuvre.",
        "Evaluation : chaque politique a un test positif et un test negatif ; cinq scenarios d'attaque sont injectes et mesures.",
        "Reporting : preuves horodatees et signees, tableaux de bord, matrices de conformite generees depuis le code.",
    ])

    heading(doc, "3. Objectifs mesurables (indicateurs du guide)")
    table(doc, ["Indicateur", "Cible", "Moyen de mesure"], [
        ["Scenarios de non-conformite detectes et bloques", "5 sur 5", "Rapport de tests avec horodatage injection, detection, correction"],
        ["Secrets en clair dans l'historique Git", "0", "Gitleaks en pre-commit et dans le pipeline"],
        ["Delai de detection d'une derive de configuration", "moins de 15 minutes", "Fonction planifiee toutes les 10 minutes, alerte Alertmanager"],
        ["Politiques personnalisees testees et documentees", "10 minimum", "11 politiques Rego et 3 politiques Kyverno, 50 tests unitaires"],
        ["Amelioration du score CIS apres durcissement", "au moins 30 points", "Lynis avant et apres les roles Ansible"],
        ["Reproductibilite", "une seule commande", "make bootstrap depuis un poste vierge"],
    ], [6.5, 3.5, 7])

    heading(doc, "4. Architecture cible")
    para(doc, "Le laboratoire reproduit une infrastructure hybride complete sur un seul poste, sans aucun service payant.")
    figure(doc, DIAGRAM, "Figure 1. Architecture globale BADGER : zones de confiance, deux sites, tunnel chiffre, chaine CI/CD et gouvernance.")
    table(doc, ["Element", "Realisation", "Role"], [
        ["Site on-premise", "Trois machines virtuelles VMware : pare-feu OPNsense, serveur applicatif, serveur PostgreSQL", "Coeur bancaire, zones LAN et donnees separees"],
        ["Site cloud", "Emulateur AWS Floci (VPC, IAM, KMS, S3, Lambda) et une VM k3s (Kubernetes leger)", "Nouvelles applications client, cluster conteneurise"],
        ["Tunnel site a site", "WireGuard entre OPNsense et la passerelle cloud", "Flux chiffres entre les deux sites"],
        ["Chaine CI/CD", "GitHub Actions ; les etapes qui touchent le laboratoire tournent sur un runner isole", "Sept etapes de controle dans l'ordre impose"],
        ["Policy-as-Code", "OPA/Rego evalue par Conftest sur le plan Terraform ; Kyverno a l'admission Kubernetes", "Blocage automatique des configurations non conformes"],
        ["Secrets", "HashiCorp Vault : authentification OIDC du pipeline, identifiants PostgreSQL dynamiques, injection dans les pods", "Aucun secret statique dans le code ni dans la CI"],
        ["Supervision", "Prometheus, Loki, Grafana, Alertmanager", "Etat du tunnel, pare-feu, noeuds, pipeline, derive"],
        ["Gouvernance", "Catalogue de controles et registre des risques en YAML, matrices generees, preuves signees et verrouillees dans S3", "Demonstration de conformite pour un auditeur"],
    ], [3.5, 8, 5.5])

    heading(doc, "5. Le pipeline en sept etapes")
    figure(doc, PIPELINE, "Figure 2. Les sept etapes du pipeline et leur runner.")
    table(doc, ["Etape", "Outils", "Ce qui est bloque"], [
        ["1. Syntaxe et style", "terraform fmt, validate, tflint", "Code mal forme ou non documente"],
        ["2. Detection de secrets", "Gitleaks sur le code et l'historique", "Toute cle ou mot de passe commite (scenario 1)"],
        ["3. Analyse statique IaC", "Checkov, Trivy", "Centaines de mauvaises configurations connues"],
        ["4. Image de conteneur", "Build, Trivy, SBOM Syft, signature cosign", "Vulnerabilite critique (scenario 3), image non signee"],
        ["5. Politiques sur le plan", "OPA/Conftest, 11 politiques", "Port 22 ouvert a Internet (scenario 2), bucket public, chiffrement absent, IAM trop large..."],
        ["6. Approbation manuelle", "Approbation tracee par l'autre membre du binome", "Tout deploiement en production sans second regard"],
        ["7. Deploiement et verification", "terraform apply du plan approuve, tests post-deploiement", "Ecart entre le plan approuve et l'etat reel"],
    ], [4, 5.5, 7.5])

    heading(doc, "6. Choix techniques et justification")
    table(doc, ["Besoin", "Choix", "Pourquoi"], [
        ["Cloud public", "Floci (emulateur AWS, licence MIT) et VM k3s", "Gratuit, sans compte ni carte bancaire ; LocalStack a ferme son edition gratuite en mars 2026 ; le guide autorise l'emulation locale"],
        ["Virtualisation", "VMware Workstation Pro", "Gratuit depuis novembre 2024, deja installe, reseaux virtuels adaptes a la segmentation"],
        ["Pare-feu", "OPNsense", "Open source, API REST pour detecter une modification manuelle (scenario 4)"],
        ["CI/CD", "GitHub Actions avec runner auto-heberge", "Depot deja sur GitHub ; le runner isole est exige par le guide"],
        ["Politiques", "OPA/Rego et Conftest, Kyverno (CEL)", "Standards de l'industrie, tests unitaires natifs, metadonnees normatives dans chaque politique"],
        ["Assistance IA", "Ollama avec un modele local (Qwen 2.5)", "Explique les resultats de scan et classe les derives ; aucune donnee ne sort du laboratoire ; l'IA ne decide jamais"],
        ["Fonctions serverless", "AWS Lambda sur Floci, planifiees par EventBridge", "Detection de derive toutes les 10 minutes, collecte des preuves, enrichissement des alertes"],
        ["Gouvernance", "GRC as code (YAML versionne, inspire du modele NIST OSCAL)", "La matrice de correspondance et le registre des risques sont toujours a jour car generes depuis le depot"],
    ], [3.2, 5, 8.8])
    para(doc, "Aucun service payant n'est utilise. Aucune carte bancaire n'est necessaire. Tous les outils sont open source ou disposent d'une offre gratuite sans limite de temps.", bold=True)

    heading(doc, "7. Planning sur six semaines")
    table(doc, ["Semaine", "Dates", "Membre A : LAGRINI", "Membre B : NMAR"], [
        ["1", "16 au 22 nov.", "Depot conforme, outillage, emulateur, module reseau Terraform, catalogue de controles, registre des risques", "Reseaux VMware, appliance OPNsense, schema d'architecture"],
        ["2", "23 au 29 nov.", "Modules Terraform securite et calcul, 11 politiques Rego testees, pipeline etapes 1 a 5, runner isole, modele STRIDE", "VMs Linux, acces Ansible, score Lynis initial"],
        ["3", "30 nov. au 6 dec.", "Approbation et deploiement (etapes 6 et 7), environnement de production, Kyverno, application de demonstration", "Tunnel WireGuard, regles OPNsense par Ansible, durcissement CIS, score Lynis final"],
        ["4", "7 au 13 dec.", "Vault : OIDC, identifiants dynamiques, injection, rotation ; lot de preuves signe", "Prometheus, Loki, Grafana, Alertmanager, exporters pare-feu et VPN"],
        ["5", "14 au 20 dec.", "Assistance IA dans les pull requests, tableau de bord de conformite", "Fonctions Lambda de detection de derive, premiere execution des 5 scenarios"],
        ["6", "21 au 27 dec.", "Seconde execution des scenarios, rapport final, support de soutenance", "Deploiement depuis un poste vierge, captures, rapport final"],
    ], [1.6, 2.6, 6.4, 6.4])
    para(doc, "Chaque semaine donne lieu a un compte rendu dans le depot (docs/suivi/semaine-XX.md), a au moins un commit significatif par membre et a une pull request relue par l'autre membre.")

    heading(doc, "8. Livrables")
    bullets(doc, [
        "Depot Git prive avec la structure imposee : infra (Terraform, Ansible, reseau, Vault), pipeline, policies, monitoring, tests, docs.",
        "Dossier d'architecture : schema global, plan d'adressage, zones de confiance, modele de menaces STRIDE (17 menaces).",
        "Matrice de correspondance politiques / controles ISO 27001, CIS, NIST, DNSSI et loi 05-20, generee automatiquement.",
        "Rapport de tests des 5 scenarios avec horodatages, rapports SARIF, SBOM, scores CIS avant et apres.",
        "Huit comptes rendus hebdomadaires, rapport de PFA (40 a 50 pages, IEEE) et support de soutenance.",
        "Annexe declarant l'usage des outils d'intelligence artificielle, comme demande par le guide.",
    ])

    heading(doc, "9. Points de vigilance et limites assumees")
    bullets(doc, [
        "Le cloud est emule localement : les API et les politiques sont identiques a AWS, mais les performances et la facturation ne sont pas representees. Le guide autorise explicitement cette option.",
        "Le tunnel VPN relie deux reseaux virtuels du meme poste ; la cryptographie et la supervision sont reelles, la latence Internet ne l'est pas.",
        "Les relecteurs obligatoires d'environnement GitHub exigent GitHub Pro sur un depot prive : l'approbation de production est tracee par une issue GitHub en attendant l'activation du GitHub Student Pack.",
        "Le poste de laboratoire (16 Go de memoire) impose un cluster Kubernetes a un seul noeud et un modele de langage de petite taille.",
    ])

    heading(doc, "10. Etat d'avancement a la date de cette note")
    para(doc, "Les semaines 1 a 3 cote developpement sont realisees et verifiees sur le poste : 13 puis 44 ressources cloud appliquees sur l'emulateur avec etat distant verrouille, 11 politiques Rego (50 tests) et 3 politiques Kyverno validees, pipeline a 7 etapes ecrit, runner isole en service, cluster k3s de test avec refus effectif d'un pod privilegie, catalogue de 21 controles et registre de 11 risques. Les installations de machines virtuelles et du pare-feu sont en cours par le membre B.")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"ecrit / written: {OUT}")


if __name__ == "__main__":
    main()

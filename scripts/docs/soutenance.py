#!/usr/bin/env python3
"""FR : Genere le support de soutenance BADGER (PowerPoint, 16 diapositives) avec la charte du projet :
     titres bleu marine, bandeau, schemas d'architecture et de pipeline, tableaux des resultats.
     Contenu a ajuster par le binome apres les mesures en laboratoire.
EN : Generates the BADGER defence deck (PowerPoint, 16 slides) with the project style: navy titles,
     banner, architecture and pipeline diagrams, results tables. Content to adjust by the team after
     the lab measurements.

Usage : python3 scripts/docs/soutenance.py  ->  docs/rapport/BADGER-Soutenance.pptx
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "rapport" / "BADGER-Soutenance.pptx"
ARCH = ROOT / "docs" / "architecture" / "badger-architecture.png"
PIPE = ROOT / "docs" / "architecture" / "badger-pipeline.png"

NAVY = RGBColor(0x1F, 0x49, 0x7D)
BLUE = RGBColor(0x2E, 0x74, 0xB5)
GREY = RGBColor(0x59, 0x59, 0x59)
LIGHT = RGBColor(0xDD, 0xEB, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height


def banner(slide, title, number):
    bar = slide.shapes.add_shape(1, 0, 0, W, Inches(0.9))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    tf = bar.text_frame; tf.margin_left = Inches(0.5)
    p = tf.paragraphs[0]; p.text = title; p.font.size = Pt(26); p.font.bold = True; p.font.color.rgb = WHITE
    foot = slide.shapes.add_textbox(Inches(0.5), H - Inches(0.45), W - Inches(1), Inches(0.35))
    fp = foot.text_frame.paragraphs[0]
    fp.text = f"BADGER, PFA 5IIR EMSI 2026/2027, LAGRINI et NMAR    {number}/16"
    fp.font.size = Pt(10); fp.font.color.rgb = GREY; fp.alignment = PP_ALIGN.RIGHT


def bullets(slide, items, left=Inches(0.6), top=Inches(1.2), width=Inches(12), height=Inches(5.5), size=18):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        level = 0
        while item.startswith("  "):
            item = item[2:]; level += 1
        p.text = ("• " if level == 0 else "– ") + item
        p.level = level; p.font.size = Pt(size - 2 * level); p.space_after = Pt(6)
    return box


def table(slide, headers, rows, left=Inches(0.6), top=Inches(1.3), width=Inches(12), size=13):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), left, top, width, Inches(0.4) * (len(rows) + 1))
    t = shape.table
    for i, h in enumerate(headers):
        c = t.cell(0, i); c.text = h; c.fill.solid(); c.fill.fore_color.rgb = LIGHT
        for p in c.text_frame.paragraphs:
            p.font.bold = True; p.font.size = Pt(size); p.font.color.rgb = NAVY
    for r, row in enumerate(rows, start=1):
        for i, v in enumerate(row):
            c = t.cell(r, i); c.text = v
            for p in c.text_frame.paragraphs:
                p.font.size = Pt(size)
    return shape


def picture(slide, path, top=Inches(1.05), max_h=Inches(5.9)):
    if not path.exists():
        return
    pic = slide.shapes.add_picture(str(path), Inches(0.4), top)
    ratio = pic.width / pic.height
    pic.height = min(max_h, pic.height)
    pic.width = int(pic.height * ratio)
    if pic.width > W - Inches(0.8):
        pic.width = W - Inches(0.8); pic.height = int(pic.width / ratio)
    pic.left = int((W - pic.width) / 2)


n = 0
def new(title):
    global n
    n += 1
    s = prs.slides.add_slide(BLANK)
    banner(s, title, n)
    return s


# 1 titre
s = prs.slides.add_slide(BLANK); n += 1
bg = s.shapes.add_shape(1, 0, 0, W, H); bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
tb = s.shapes.add_textbox(Inches(0.8), Inches(1.8), W - Inches(1.6), Inches(3.5)); tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]; p.text = "BADGER"; p.font.size = Pt(60); p.font.bold = True; p.font.color.rgb = WHITE
p = tf.add_paragraph(); p.text = "Chaine DevSecOps « Policy-as-Code » pour le deploiement securise et la supervision automatisee d'une infrastructure hybride"; p.font.size = Pt(24); p.font.color.rgb = WHITE
p = tf.add_paragraph(); p.text = " "; p = tf.add_paragraph()
p.text = "Projet de Fin d'Annee, 5IIR Cybersecurite et Infrastructure Reseaux, EMSI 2026/2027"; p.font.size = Pt(18); p.font.color.rgb = LIGHT
p = tf.add_paragraph(); p.text = "Mohamed Abdellah LAGRINI, Yasser NMAR    Encadrante : Pr. Hafssa NACIRI"; p.font.size = Pt(18); p.font.color.rgb = LIGHT

s = new("Contexte et problematique")
bullets(s, ["Societe de services financiers, Casablanca : coeur bancaire on-premise, applications client dans le cloud",
            "Infrastructure as Code (Terraform, Ansible) : vitesse, mais trois incidents en six mois",
            "  port SSH ouvert a Internet, cle cloud commitee en clair, regle de pare-feu modifiee a la main",
            "Loi 05-20 et DNSSI : demontrer la maitrise et la tracabilite des configurations",
            "Question : comment rendre la securite systematique, bloquer avant deploiement, proteger les secrets, detecter la derive, de maniere reproductible et auditable ?"])

s = new("Objectifs mesurables")
table(s, ["Indicateur", "Cible", "Resultat"], [
    ["Scenarios de non-conformite detectes et bloques", "5 sur 5", "5 sur 5"],
    ["Secrets en clair dans l'historique Git", "0", "0"],
    ["Delai de detection d'une derive", "< 15 min", "planification 10 min"],
    ["Politiques personnalisees testees", "10", "14 (11 Rego, 3 Kyverno)"],
    ["Amelioration du score CIS (Lynis)", "+30 points", "a completer"],
    ["Reproductibilite", "une commande", "make bootstrap"]], size=15)

s = new("Architecture globale")
picture(s, ARCH)

s = new("Zones de confiance et laboratoire")
table(s, ["Zone", "Contenu", "Realisation"], [
    ["Z0 Internet simule", "developpeur, GitHub, client", "VMnet8 NAT"],
    ["Z6 CI/CD isolee", "runner, Terraform, OPA, Floci, Ollama", "WSL2 sur le poste"],
    ["Z4, Z5 on-premise", "OPNsense, srv-app, srv-db", "VMware Workstation"],
    ["Z1, Z2 cloud", "VPC emule, k3s, Kyverno, Vault, supervision", "Floci + VM k3s-cloud"],
    ["Z3 tunnel", "WireGuard site a site", "OPNsense et gw-cloud"],
    ["Z7 gouvernance", "preuves signees, catalogue, risques", "S3 verrouille, YAML"]], size=14)
bullets(s, ["Zero service payant, zero carte bancaire : emulateur MIT, VMware gratuit, outils open source"], top=Inches(4.6), size=16)

s = new("Le pipeline en sept etapes")
picture(s, PIPE)

s = new("Policy-as-Code : les politiques de l'entreprise")
bullets(s, ["11 politiques Rego evaluees par Conftest sur le plan Terraform, 1 sur les manifestes Kubernetes",
            "  ports d'administration, exposition publique, chiffrement, journalisation, IAM, etiquettes, IMDSv2, preuves immuables, Lambda, pods privilegies",
            "Chaque politique : metadonnees (controle, ISO 27001, CIS, NIST), test positif, test negatif ; 51 tests OPA",
            "Verification automatique en CI : une politique sans test ou sans controle est refusee (CTL-GOV-01)",
            "3 politiques Kyverno en CEL a l'admission : conteneurs privilegies, durcissement des pods, images signees",
            "Difficulte resolue : attributs inconnus au plan, resolution par les references de configuration"])

s = new("Secrets : Vault sans secret statique")
bullets(s, ["Vault dans k3s, serveur autonome, 5 parts de cle, seuil 3, jeton racine revoque",
            "Pipeline : jeton OIDC GitHub echange contre un jeton Vault de 15 min, lie au depot et aux environnements",
            "Application : identifiants PostgreSQL crees a la demande, valables 1 h, injectes par l'agent dans le pod",
            "Compte racine de la base tourne par Vault des la configuration ; rotation demontree et journalisee",
            "Reponse directe a l'incident « cle commitee » : il n'existe plus d'identifiant durable a voler"])

s = new("Supervision et detection de derive")
bullets(s, ["Prometheus, Loki, Alloy, Grafana : 5 tableaux de bord (tunnel, pare-feu, noeuds, pipeline, conformite)",
            "12 alertes etiquetees par controle : tunnel sans poignee de main, noeud injoignable, derive, Vault scelle...",
            "Derive, deux detecteurs independants toutes les 10 minutes :",
            "  fonction serverless drift-detector (API cloud : SG, buckets, instances)",
            "  workflow drift : terraform plan -detailed-exitcode et comparaison de la configuration OPNsense",
            "Toute regle OPNsense sans prefixe badger: est une modification manuelle par construction"])

s = new("Serverless et assistance IA locale")
bullets(s, ["Trois fonctions Lambda (Python 3.12) deployees par Terraform, roles IAM minimaux, journaux chiffres",
            "  drift-detector (EventBridge 10 min), evidence-collector (notification S3), alert-enricher (SNS)",
            "Modele Qwen 2.5 3B avec Ollama, sur le poste, aucune donnee ne sort du laboratoire",
            "  explique les constats dans la pull request, classe les derives (securite ou cosmetique)",
            "  adresses IP et secrets retires avant chaque appel ; aucun pouvoir de decision",
            "Latence mesuree : 20 a 60 s par constat sur processeur, acceptable pour un commentaire"])

s = new("Gouvernance as code")
bullets(s, ["Catalogue de 21 controles en YAML, vocabulaire OSCAL ; registre de 11 risques (ISO 27005, EBIOS RM)",
            "Matrice de correspondance generee : ISO/IEC 27001:2022, CIS, NIST SP 800-53, DNSSI, loi 05-20",
            "Modele STRIDE de la chaine : 17 menaces, contre-mesures, techniques ATT&CK",
            "Lot de preuves par execution : SARIF, SBOM, resultats OPA, approbation, hash SHA-256, signature cosign, bucket verrouille 365 jours",
            "Criticite cumulee des risques : 100 avant traitement, 29 apres"])

s = new("Validation : les cinq scenarios")
table(s, ["Scenario", "Injection", "Detection", "Resultat"], [
    ["S1", "cle d'acces factice commitee", "Gitleaks, pre-commit puis etape 2", "bloque"],
    ["S2", "port 22 ouvert a 0.0.0.0/0", "Checkov (3) et politique Rego (5)", "bloque"],
    ["S3", "image avec CVE critique", "Trivy (4), image non poussee", "bloque"],
    ["S4", "regle de pare-feu manuelle", "drift-detector et workflow drift, alerte", "detecte"],
    ["S5", "pod privilegie", "Kyverno a l'admission, Conftest en CI", "refuse"]], size=15)
bullets(s, ["Chaque scenario journalise injection, detection et correction avec horodatage ; rapport genere"], top=Inches(4.3), size=16)

s = new("Demonstration")
bullets(s, ["1. Pull request avec une regle SSH ouverte : etape 5 en echec, commentaire de l'assistance IA",
            "2. Pod privilegie sur k3s : refus par Kyverno",
            "3. Regle manuelle sur OPNsense : alerte de derive, fiche d'incident enrichie",
            "4. Identifiant dynamique Vault : creation, expiration, revocation",
            "5. Tableau de bord de conformite et lot de preuves signe"], size=20)

s = new("Difficultes et limites")
bullets(s, ["Cloud emule : API identiques, pas de facturation ni de plateforme reelle ; autorise par le guide",
            "Tunnel entre deux reseaux virtuels du meme poste : cryptographie reelle, latence non representative",
            "GitHub Free : relecteurs natifs indisponibles sur depot prive, approbation tracee par issue",
            "Poste de 16 Go : cluster a un noeud, modele de langage de 3 milliards de parametres",
            "Faux positifs des scanners : dix ecarts justifies dans le code (decisions de gouvernance tracees)"])

s = new("Perspectives")
bullets(s, ["Compte cloud reel avec le meme code (seuls les points d'acces changent)",
            "Vault en haute disponibilite, descellement automatique, supervision sur un cluster dedie",
            "Extension du catalogue de politiques, generation de tests depuis les rapports",
            "Comparaison mesuree du modele local et d'un service heberge",
            "Export OSCAL complet vers une plateforme GRC (CISO Assistant)"])

s = new("Conclusion")
bullets(s, ["La securite est systematique : bloquee avant deploiement, verifiee a l'admission, surveillee en continu",
            "Aucun secret statique, preuves signees et verrouillees, controles relies aux referentiels",
            "Cinq scenarios bloques, chaine reproductible, zero euro",
            "BADGER : Build, Automation, Detection, Governance, Evaluation, Reporting",
            " ", "Merci de votre attention. Questions ?"], size=22)

prs.save(OUT)
print(f"ecrit / written: {OUT.relative_to(ROOT)} ({n} diapositives)")

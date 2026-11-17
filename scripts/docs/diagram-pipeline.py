#!/usr/bin/env python3
"""FR : Genere le schema du pipeline BADGER en sept etapes (docs/architecture/badger-pipeline.drawio) :
     flux numerote de gauche a droite, runners GitHub puis runner isole, points de blocage, preuves.
EN : Generates the seven-stage BADGER pipeline diagram (docs/architecture/badger-pipeline.drawio):
     numbered left-to-right flow, GitHub runners then isolated runner, blocking points, evidence.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archlib import PALETTE, Diagram  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ICONS = ROOT / "docs" / "architecture" / "icons"
OUT = ROOT / "docs" / "architecture" / "badger-pipeline.drawio"

W, H = 1654, 760
d = Diagram("pipeline", W, H, icon_dir=ICONS)
d.title_block(
    "BADGER : pipeline DevSecOps en sept etapes (ordre impose par le cahier des charges)",
    "Chaque etape bloque la suite en cas d'ecart. Les etapes 1 a 4 tournent sur les runners GitHub, les etapes 5 a 7 sur le runner isole de la zone CI/CD.",
    "PFA 5IIR EMSI 2026/2027, LAGRINI et NMAR\nVersion 2.1, semaine 3",
)

# ---- acteurs
act = d.band("act", "Declencheurs", 40, 80, 220, 300, fill="#FAFBFC", stroke=PALETTE["band_stroke"], title_color=PALETTE["muted"])
dev = d.logo("dev", "Developpeur\ncommit + pre-commit Gitleaks", "github", 30, 50, parent=act)
pr = d.logo("pr", "Pull request\nrevue par l'autre membre", "githubactions", 30, 160, parent=act)

# ---- runners GitHub : etapes 1 a 4
gh = d.band("gh", "Runners GitHub (ubuntu-latest), sans acces au laboratoire", 290, 80, 640, 300, fill="#F3F4F6", stroke="#6B7280", title_color="#374151")
cols = [20, 175, 330, 485]
steps_gh = [
    (1, "terraform", "Syntaxe et style", "terraform fmt, validate, tflint\nBloque : code mal forme"),
    (2, "github", "Detection de secrets", "Gitleaks, historique complet\nBloque : cle ou mot de passe (S1)"),
    (3, "trivy", "Analyse statique IaC", "Checkov, Trivy config\nBloque : mauvaise configuration"),
    (4, "docker", "Image de conteneur", "build, Trivy image, SBOM Syft,\ncosign sans cle. Bloque : CVE critique (S3)"),
]
gh_nodes = []
for (n, icon, title, text), x in zip(steps_gh, cols):
    d.step(f"s{n}", n, x, 40, parent=gh)
    node = d.logo(f"i{n}", title, icon, x + 30, 32, parent=gh)
    d.note(f"t{n}", text, x - 10, 110, 150, 60, parent=gh, color=PALETTE["text"])
    gh_nodes.append(node)
d.note("ghout", "Sorties : rapports SARIF (onglet Security), SBOM SPDX, image poussee sur GHCR et signee seulement si tout passe.", 20, 230, 600, 40, parent=gh)

# ---- runner isole : etapes 5 a 7
lab = d.band("lab", "Runner auto-heberge badger-lab (zone Z6, isole), seul a atteindre le laboratoire", 960, 80, 654, 300, fill=PALETTE["ci_fill"], stroke=PALETTE["ci_stroke"])
cols2 = [20, 230, 440]
steps_lab = [
    (5, "opa", "Politiques sur le plan", "terraform plan en JSON,\nConftest : 11 politiques Rego,\nkyverno test, Conftest manifestes.\nBloque : SSH ouvert (S2), bucket\npublic, IAM joker, non chiffre"),
    (6, "githubactions", "Approbation manuelle", "Issue GitHub, approbateur\ndifferent de l'auteur, trace horodatee.\nBloque : aucun second regard"),
    (7, "terraform", "Deploiement et verification", "apply du plan approuve (artefact),\ntests post-deploiement via l'API,\nkubectl apply avec image par digest"),
]
lab_nodes = []
for (n, icon, title, text), x in zip(steps_lab, cols2):
    d.step(f"s{n}", n, x, 40, parent=lab, color=PALETTE["ci_stroke"])
    node = d.logo(f"i{n}", title, icon, x + 30, 32, parent=lab)
    d.note(f"t{n}", text, x - 10, 110, 200, 90, parent=lab, color=PALETTE["text"])
    lab_nodes.append(node)
d.note("labout", "Sorties : plan evalue, resultats OPA JSON, journal d'approbation, resultats des tests, lot de preuves signe.", 20, 230, 600, 40, parent=lab)

# ---- cibles et preuves
tgt = d.band("tgt", "Cibles du deploiement", 40, 420, 890, 230, fill=PALETTE["cloud_fill"], stroke=PALETTE["cloud_stroke"])
floci = d.logo("floci", "Floci (VPC, SG, IAM, KMS,\nS3, Lambda)", "floci", 30, 50, parent=tgt)
k3s = d.logo("k3s", "k3s-cloud\nKyverno a l'admission", "kubernetes", 200, 50, parent=tgt)
kyv = d.logo("kyv", "Kyverno refuse\npod privilegie (S5), image non signee", "kyverno", 370, 50, parent=tgt)
vms = d.logo("vms", "VMs on-premise\nAnsible, CIS Level 1", "ansible", 560, 50, parent=tgt)
opn = d.logo("opn", "OPNsense\nregles par API", "opnsense", 730, 50, parent=tgt)
d.note("tgtn", "Environnement lab : deploiement automatique apres l'etape 5. Environnement prod : uniquement apres l'etape 6.", 30, 170, 800, 30, parent=tgt, color=PALETTE["text"])

gov = d.band("gov", "Preuves et gouvernance (CTL-GOV-02)", 960, 420, 654, 230, fill=PALETTE["gov_fill"], stroke=PALETTE["gov_stroke"])
s3 = d.aws_icon("s3", "S3 badger-evidence\nobject lock 365 j", "s3", 30, 50, parent=gov, color="#7AA116")
sig = d.logo("sig", "Signature cosign\nhash SHA-256, horodatage", "sigstore", 180, 50, parent=gov)
graf = d.logo("graf", "Grafana\nresultats du pipeline, conformite", "grafana", 340, 50, parent=gov)
ollama = d.logo("ollama", "Ollama (local)\nexplique les ecarts dans la PR", "ollama", 500, 50, parent=gov)
d.note("govn", "Lot par execution : SARIF, SBOM, resultats OPA, approbation, tests. L'IA explique, ne decide jamais.", 30, 170, 600, 30, parent=gov, color=PALETTE["text"])

# ---- connecteurs
d.edge(dev, pr, "", "flow", exit_side="w", entry_side="w", points=[(52, 80 + 50 + 22), (52, 80 + 160 + 22)])
d.edge(pr, gh_nodes[0], "declenche ci.yml", "flow", exit_side="e", entry_side="w")
for a, b in zip(gh_nodes, gh_nodes[1:]):
    d.edge(a, b, "", "flow", exit_side="e", entry_side="w")
d.edge(gh_nodes[-1], lab_nodes[0], "", "flow", exit_side="e", entry_side="w")
d.edge(lab_nodes[0], lab_nodes[1], "plan conserve", "flow", exit_side="e", entry_side="w")
d.edge(lab_nodes[1], lab_nodes[2], "approuve", "flow", exit_side="e", entry_side="w")
# FR : sorties par l'est puis couloir horizontal (y = 396 a 414) pour ne traverser aucun texte.
# EN : exits east then horizontal corridor (y = 396 to 414) so no text is crossed.
def ax(cell):
    x, y, w, h = d.absolute(cell)
    return x + w / 2

RX = 1640
step7 = lab_nodes[2]
Y7 = 80 + 32 + 22 + 32
d.edge(step7, floci, "terraform apply", "data", exit_side="e", entry_side="n", points=[(RX, Y7), (RX, 392), (ax(floci), 392)], label_pos=0.85)
d.edge(step7, k3s, "kubectl apply (image par digest)", "data", exit_side="e", entry_side="n", points=[(RX - 5, Y7 + 3), (RX - 5, 398), (ax(k3s), 398)], label_pos=0.86)
d.edge(step7, vms, "ansible-playbook", "admin", exit_side="e", entry_side="n", points=[(RX - 10, Y7 + 6), (RX - 10, 404), (ax(vms), 404)], label_pos=0.9)
d.edge(step7, s3, "lot de preuves", "admin", exit_side="e", entry_side="n", points=[(RX - 15, Y7 + 9), (RX - 15, 410), (ax(s3), 410)], label_pos=0.92)
d.edge(gh_nodes[3], sig, "image signee", "admin", exit_side="e", entry_side="n", points=[(922, Y7), (922, 416), (ax(sig), 416)], label_pos=-0.2)

d.legend(40, 670, [
    ("line", PALETTE["onprem_stroke"], False, "Enchainement des etapes, bloquant"),
    ("line", PALETTE["line"], False, "Deploiement vers les cibles"),
    ("line", PALETTE["ci_stroke"], True, "Preuves et signatures"),
], title="Legende", w=330, cell_id="legend1")
d.note("src", "Workflows : .github/workflows/ci.yml (etapes 1 a 5) et deploy.yml (etapes 6 et 7). Genere par scripts/docs/diagram-pipeline.py.", 400, 676, 900, 20)

problems = d.lint()
d.write(OUT)
print(f"ecrit / written: {OUT}")
for p in problems:
    print("LINT :", p)

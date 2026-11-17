#!/usr/bin/env python3
"""FR : Genere le schema d'architecture globale BADGER (docs/architecture/badger-architecture.drawio)
     avec scripts/docs/archlib.py. Composition en trois bandes : acteurs et chaine CI/CD, les deux
     sites (on-premise a gauche, cloud a droite) relies par le tunnel, gouvernance. Les connecteurs
     empruntent les couloirs entre les bandes pour ne jamais traverser un texte.
EN : Generates the BADGER global architecture diagram (docs/architecture/badger-architecture.drawio)
     with scripts/docs/archlib.py. Three-band composition: actors and CI/CD chain, the two sites
     (on-premise left, cloud right) linked by the tunnel, governance. Connectors follow the corridors
     between bands so they never cross text.

Usage : python3 scripts/docs/diagram-architecture.py ; draw.io.exe -x -f png -s 2 -b 20 -o ... (SKILL.md)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archlib import PALETTE, Diagram  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ICONS = ROOT / "docs" / "architecture" / "icons"
OUT = ROOT / "docs" / "architecture" / "badger-architecture.drawio"

W, H = 1654, 1240
d = Diagram("architecture-globale", W, H, icon_dir=ICONS)

d.title_block(
    "BADGER : architecture globale de la chaine DevSecOps Policy-as-Code",
    "Infrastructure hybride : site on-premise virtualise (VMware) et site cloud (Floci + k3s), pipeline GitHub Actions, gouvernance as code. "
    "Detail du pipeline : badger-pipeline.png",
    "PFA 5IIR EMSI 2026/2027, LAGRINI et NMAR\nVersion 2.2, semaine 3, vue logique",
)

# ---------------------------------------------------------------- bande 1 : acteurs et CI/CD
Y1, H1 = 80, 220
b1 = d.band("b1", "Zone Z0  Internet simule 192.168.100.0/24   et   Zone Z6  CI/CD (poste WSL2, runner isole)", 40, Y1, W - 80, H1,
            fill="#FAFBFC", stroke=PALETTE["band_stroke"], title_color=PALETTE["muted"])

Z0X, Z0Y = 16, 32
z0 = d.band("z0", "Z0  Internet simule (non fiable)", Z0X, Z0Y, 340, 172, fill=PALETTE["internet_fill"], stroke=PALETTE["internet_stroke"], parent=b1)
dev = d.logo("dev", "Developpeur\ngit push", "github", 24, 40, parent=z0, label_width=90)
gh = d.logo("gh", "GitHub\ndepot prive, PR, revue", "githubactions", 128, 40, parent=z0, label_width=100)
client = d.cisco_icon("client", "Client Internet\nHTTPS 443 seulement", "laptop", 252, 92, parent=z0, color=PALETTE["internet_stroke"], label_width=100)
d.note("n0", "Runners GitHub :\netapes 1 a 4 du pipeline", 16, 118, 150, 34, parent=z0)

Z6X, Z6Y = 376, 32
z6 = d.band("z6", "Z6  Zone CI/CD, privilegiee et isolee  (10.10.10.254, 10.20.2.254) : etapes 5 a 7, Floci, Ollama", Z6X, Z6Y, 1182, 172, fill=PALETTE["ci_fill"], stroke=PALETTE["ci_stroke"], parent=b1)
tools = [
    ("runner", "Runner auto-heberge\nbadger-lab", "githubactions"),
    ("tf", "Terraform\nplan / apply", "terraform"),
    ("opa", "OPA / Conftest\n11 politiques Rego", "opa"),
    ("ans", "Ansible\nCIS Level 1", "ansible"),
    ("trivy", "Trivy, Syft\nCheckov, Gitleaks", "trivy"),
    ("cosign", "cosign\nsignatures", "sigstore"),
    ("kyvcli", "Kyverno CLI\ntests des politiques", "kyverno"),
    ("floci", "Floci :4566\nemulateur AWS", "floci"),
    ("ollama", "Ollama\nQwen 2.5 3B, local", "ollama"),
    ("docker", "Docker\nk3d de test", "docker"),
]
tool_ids = {}
for i, (cid, label, icon) in enumerate(tools):
    tool_ids[cid] = d.logo(cid, label, icon, 30 + i * 112, 48, parent=z6, label_width=104)

# ---------------------------------------------------------------- bande 2 : les deux sites
Y2, H2 = 340, 540
ONPX, ONPW = 40, 700
CLDX, CLDW = 874, 740
onp = d.band("onp", "Site on-premise : centre de donnees Casablanca (VMware Workstation)", ONPX, Y2, ONPW, H2, fill=PALETTE["onprem_fill"], stroke=PALETTE["onprem_stroke"])
cld = d.band("cld", "Site cloud public : VPC 10.20.0.0/16 emule par Floci, charges applicatives sur la VM k3s-cloud", CLDX, Y2, CLDW, H2, fill=PALETTE["cloud_fill"], stroke=PALETTE["cloud_stroke"])

# --- on-premise : pare-feu
fw = d.cisco_icon("fw", "fw-onprem  OPNsense\nWAN 192.168.100.10", "firewall", 322, 34, parent=onp, size=56, label_width=150)
d.note("nfw", "LAN 10.10.10.1  |  OPT1 10.10.20.1  |  wg0 10.99.0.1\nregles gerees par Ansible (prefixe badger:)", 200, 122, 300, 34, parent=onp, align="center")

z4 = d.band("z4", "Z4  LAN on-premise 10.10.10.0/24  (VMnet1)", 24, 176, 320, 340, fill="#FFFFFF", stroke=PALETTE["onprem_stroke"], parent=onp, dashed=True)
srvapp = d.logo("srvapp", "srv-app  10.10.10.20\nAPI coeur bancaire", "ubuntu", 36, 46, parent=z4, label_width=100)
d.box("lynis", "CIS Level 1 par Ansible\nLynis avant / apres, cible +30 points", 140, 44, 164, 48, parent=z4, stroke=PALETTE["onprem_stroke"], size=9)
d.logo("mon1", "node_exporter\nAlloy (journaux)", "prometheus", 36, 166, parent=z4, label_width=100)
d.box("auditd", "auditd, rsyslog, ufw\nSSH par cle depuis Z6 seule", 140, 164, 164, 48, parent=z4, size=9)
d.note("nz4", "Poste Z6 : 10.10.10.254", 36, 290, 260, 20, parent=z4)

z5 = d.band("z5", "Z5  Zone donnees 10.10.20.0/24  (VMnet2)", 360, 176, 316, 340, fill="#FFFFFF", stroke=PALETTE["data_stroke"], parent=onp, dashed=True)
srvdb = d.logo("srvdb", "srv-db  10.10.20.10\nPostgreSQL 16, TLS", "postgresql", 36, 46, parent=z5, label_width=100)
d.box("vaultdb", "Identifiants dynamiques Vault\nTTL 1 h, rotation", 136, 110, 164, 48, parent=z5, fill=PALETTE["gov_fill"], stroke=PALETTE["gov_stroke"], size=9)
d.logo("mon2", "node_exporter\nAlloy (journaux)", "prometheus", 36, 166, parent=z5, label_width=100)
d.box("pgsec", "pg_hba : srv-app 5432,\npods k3s via le tunnel", 136, 164, 164, 48, parent=z5, size=9)

# --- cloud : passerelle
gw = d.logo("gw", "gw-cloud  192.168.100.20\nwg0 10.99.0.2", "wireguard", 44, 44, parent=cld, size=52, label_width=130)
d.note("ngw", "Routeur du sous-reseau prive\n10.20.2.1 (VMnet3)", 14, 128, 130, 34, parent=cld, align="center")

VPCX, VPCY = 160, 40
vpc = d.aws_group("vpc", "VPC badger-prod 10.20.0.0/16", VPCX, VPCY, 560, 480, kind="vpc", parent=cld)
aws_row = [
    ("igw", "Internet\nGateway", "internet_gateway", "#8C4FFF"),
    ("flow", "Journaux de flux\n365 jours", "flow_logs", "#E7157B"),
    ("kms", "KMS\nrotation annuelle", "key_management_service", "#DD344C"),
    ("iam", "IAM\nmoindre privilege", "identity_and_access_management", "#DD344C"),
    ("lam", "Lambda\ndrift 10 min", "lambda", "#ED7100"),
    ("evb", "EventBridge\nplanification", "eventbridge", "#E7157B"),
    ("sns", "SNS\nalerte derive", "sns", "#E7157B"),
]
aws_ids = {}
for i, (cid, label, icon, color) in enumerate(aws_row):
    aws_ids[cid] = d.aws_icon(cid, label, icon, 22 + i * 76, 36, parent=vpc, color=color, label_width=78)

pub = d.aws_group("pub", "Z1  Sous-reseau public 10.20.1.0/24 (DMZ)", 20, 122, 520, 88, kind="public", parent=vpc)
d.box("sgweb", "SG web : 443 depuis Internet,\nsortie 8080 vers SG app", 20, 28, 200, 44, parent=pub, size=9, stroke=PALETTE["public_stroke"])
ingress = d.k8s_icon("ingress", "Ingress Traefik\nHTTPS 443, TLS", "ing", 440, 22, parent=pub, label_width=100)

prv = d.aws_group("prv", "Z2  Sous-reseau prive 10.20.2.0/24 (VMnet3) : aucune route Internet, SG app, SG db", 20, 226, 520, 240, kind="private", parent=vpc)
prv_row = [
    ("k3s", "k3s-cloud 10.20.2.10\nPSA restricted", "kubernetes", "logo"),
    ("pod", "badger-demo\nnon root, lecture seule", "pod", "k8s"),
    ("kyv", "Kyverno\nadmission (CEL)", "kyverno", "logo"),
    ("vault", "Vault\nOIDC, database, injector", "vault", "logo"),
    ("netpol", "NetworkPolicy\nrefus par defaut", "netpol", "k8s"),
    ("ec2", "EC2 app\nIMDSv2, EBS chiffre", "ec2", "aws"),
]
prv_ids = {}
for i, (cid, label, icon, kind) in enumerate(prv_row):
    x = 18 + i * 86
    if kind == "logo":
        prv_ids[cid] = d.logo(cid, label, icon, x, 40, parent=prv, label_width=84)
    elif kind == "k8s":
        prv_ids[cid] = d.k8s_icon(cid, label, icon, x, 38, parent=prv, label_width=84)
    else:
        prv_ids[cid] = d.aws_icon(cid, label, icon, x, 38, parent=prv, color="#ED7100", label_width=84)
d.logo("prom", "Prometheus\nAlertmanager", "prometheus", 18, 150, parent=prv, label_width=84)
d.logo("loki", "Loki\njournaux", "loki", 104, 150, parent=prv, label_width=84)
d.logo("graf", "Grafana\ntableaux de bord", "grafana", 190, 150, parent=prv, label_width=84)
d.note("nprv", "Supervision des deux sites par le tunnel : metriques 9100,\njournaux 3100, exporter WireGuard 9586, OPNsense.", 290, 154, 230, 50, parent=prv)

# ---------------------------------------------------------------- bande 3 : gouvernance
Y3, H3 = 920, 170
gov = d.band("gov", "Z7  Gouvernance, preuves et conformite (GRC as code)", 40, Y3, W - 80, H3, fill=PALETTE["gov_fill"], stroke=PALETTE["gov_stroke"])
s3ev = d.aws_icon("s3ev", "S3 badger-evidence\nobject lock 365 j", "s3", 30, 40, parent=gov, color="#7AA116", label_width=110)
d.aws_icon("s3st", "S3 badger-tfstate\netat verrouille", "s3", 150, 40, parent=gov, color="#7AA116", label_width=110)
gov_boxes = [
    ("ctl", "Catalogue de 21 controles\nISO 27001:2022, CIS, NIST 800-53,\nDNSSI, loi 05-20", 280, 240),
    ("risk", "Registre de 11 risques\nISO 27005 / EBIOS RM,\nrisque residuel", 540, 220),
    ("stride", "Modele STRIDE\n17 menaces, contre-mesures,\ntechniques ATT&CK", 780, 220),
    ("ev", "Lot de preuves par execution\nSARIF, SBOM, resultats OPA, approbation,\nhorodatage, hash, signature cosign", 1020, 290),
    ("scen", "5 scenarios de validation\nS1 secret, S2 SSH ouvert, S3 image\nvulnerable, S4 derive, S5 pod privilegie", 1330, 230),
]
for cid, text, x, w in gov_boxes:
    d.box(cid, text, x, 36, w, 64, parent=gov, fill="#FFFFFF", stroke=PALETTE["gov_stroke"], size=9)
d.note("ngov", "Matrices de correspondance, inventaire des politiques et tableau de bord de conformite generes depuis le depot (governance/). "
               "L'assistant IA local explique les ecarts dans les pull requests et classe les derives ; il ne prend aucune decision.", 280, 112, 1280, 36, parent=gov)

# ---------------------------------------------------------------- connecteurs (couloirs : y=318 entre bandes 1 et 2, x=800 entre les sites, y=902 entre bandes 2 et 3)
CY1 = Y1 + H1 + 18          # couloir horizontal sous la bande 1 / corridor below band 1
CX = 806                    # couloir vertical entre les sites / corridor between the sites
CY2 = Y2 + H2 + 20          # couloir au-dessus de la gouvernance / corridor above governance
RIGHT = W - 26              # marge droite / right margin

def ax(cell):
    x, y, w, h = d.absolute(cell)
    return x + w / 2

def ay(cell):
    x, y, w, h = d.absolute(cell)
    return y + h / 2

d.edge(dev, gh, "", "flow", exit_side="e", entry_side="w")
d.edge(gh, tool_ids["runner"], "", "flow", exit_side="e", entry_side="w")
d.edge(tool_ids["tf"], tool_ids["floci"], "", "data", exit_side="n", entry_side="n", points=[(ax(tool_ids["tf"]), Y1 + Z6Y + 40), (ax(tool_ids["floci"]), Y1 + Z6Y + 40)])

# Floci -> VPC : descend dans le couloir, entre par le flanc gauche du VPC
vpc_abs = d.absolute(vpc)
d.edge(tool_ids["floci"], vpc, "API Floci : cree et verifie les ressources", "admin", exit_side="s", entry_side="w",
       points=[(ax(tool_ids["floci"]), CY1), (CLDX + 150, CY1), (CLDX + 150, vpc_abs[1] + 70)], label_pos=-0.62)

# Ansible -> pare-feu et VMs
d.edge(tool_ids["ans"], fw, "SSH 22 et API OPNsense depuis Z6", "admin", exit_side="s", entry_side="n",
       points=[(ax(tool_ids["ans"]), CY1), (ax(fw), CY1)])

# Client Internet -> ingress : couloir puis marge droite, entree par l'est
ing_abs = d.absolute(ingress)
d.edge(client, ingress, "HTTPS 443 (seul flux entrant)", "data", exit_side="s", entry_side="e",
       points=[(ax(client), CY1 - 8), (RIGHT, CY1 - 8), (RIGHT, ing_abs[1] + 24)], label_pos=0.45)

# Tunnel
d.edge(fw, gw, "Z3  tunnel WireGuard 10.99.0.0/30, UDP 51820", "tunnel", exit_side="e", entry_side="w")

# k3s -> srv-db par le couloir vertical
db_abs = d.absolute(srvdb)
d.edge(prv_ids["k3s"], srvdb, "PostgreSQL 5432 via le tunnel", "data", exit_side="w", entry_side="e",
       points=[(CX, ay(prv_ids["k3s"])), (CX, db_abs[1] + 22)])

# Lambda -> preuves par la marge droite et le couloir bas
d.edge(aws_ids["lam"], s3ev, "derive detectee : preuve et alerte", "admin", exit_side="n", entry_side="n",
       points=[(ax(aws_ids["lam"]), vpc_abs[1] + 20), (RIGHT, vpc_abs[1] + 20), (RIGHT, CY2), (ax(s3ev), CY2)], label_pos=0.3)

# ---------------------------------------------------------------- legende
d.legend(40, 1106, [
    (PALETTE["internet_fill"], PALETTE["internet_stroke"], False, "Z0 Internet simule, non fiable"),
    (PALETTE["ci_fill"], PALETTE["ci_stroke"], False, "Z6 zone CI/CD, privilegiee et isolee"),
    (PALETTE["onprem_fill"], PALETTE["onprem_stroke"], False, "Site on-premise : Z4 LAN, Z5 donnees"),
    (PALETTE["cloud_fill"], PALETTE["cloud_stroke"], False, "Site cloud : VPC, Z1 public, Z2 prive"),
], title="Zones de confiance", w=330, cell_id="leg1")
d.legend(390, 1106, [
    ("line", PALETTE["line"], False, "Flux applicatif (protocole, port)"),
    ("line", PALETTE["ci_stroke"], True, "Administration et deploiement depuis Z6"),
    ("line", PALETTE["tunnel"], False, "Z3 tunnel WireGuard chiffre entre les sites"),
    (PALETTE["gov_fill"], PALETTE["gov_stroke"], False, "Z7 gouvernance et preuves"),
], title="Connecteurs", w=330, cell_id="leg2")
d.note("nsrc", "Sources : docs/architecture/plan-adressage.md, zones-de-confiance.md, governance/controls.yaml. Genere par scripts/docs/diagram-architecture.py, rendu par draw.io.", 740, 1112, 870, 20)

problems = d.lint()
d.write(OUT)
print(f"ecrit / written: {OUT}")
for p in problems:
    print("LINT :", p)

# BADGER : Build, Automation, Detection, Governance, Evaluation & Reporting

Projet de Fin d'Annee, 5IIR, option Cybersecurite et Infrastructure Reseaux, EMSI, 2026/2027.

| | |
|---|---|
| Sujet | Conception et mise en oeuvre d'une chaine DevSecOps « Policy-as-Code » pour le deploiement securise et la supervision automatisee d'une infrastructure hybride (cloud public et on-premise) |
| Acronyme du sujet | SecureIaC Pipeline |
| Nom du projet | BADGER |
| Binome | Mohamed Abdellah LAGRINI, Yasser NMAR |
| Encadrante academique | Pr. Hafssa NACIRI |
| Periode | du 2 novembre au 27 decembre 2026 (semaine 1 : du 16 au 22 novembre 2026) |

## 1. Pourquoi BADGER

Inspire du ratel (honey badger), BADGER represente la tenacite et la resilience face aux menaces.
L'acronyme resume la vision du projet :

- **B**uild : construire l'infrastructure uniquement depuis du code (Terraform, Ansible).
- **A**utomation : aucune etape manuelle hors de l'approbation de production.
- **D**etection : secrets, mauvaises configurations, vulnerabilites, derive, anomalies.
- **G**overnance : chaque controle technique est relie a une exigence (ISO/IEC 27001:2022, CIS, DNSSI, loi 05-20).
- **E**valuation : chaque politique est testee, chaque scenario est mesure.
- **R**eporting : preuves horodatees, tableaux de bord, rapports d'audit.

## 2. Contexte et problematique

Une societe de services financiers de Casablanca exploite un SI hybride : le coeur bancaire reste dans son
centre de donnees, les nouvelles applications client sont deployees dans le cloud public. L'infrastructure
est decrite en Terraform et configuree par Ansible, mais trois incidents ont echappe a tout controle
automatique : un port SSH ouvert a Internet, une cle d'acces cloud commitee en clair, une regle de pare-feu
modifiee a la main puis oubliee. La loi n° 05-20 et les directives de la DGSSI exigent de demontrer la
maitrise et la tracabilite des configurations.

Question posee : comment integrer la securite des l'ecriture du code d'infrastructure, bloquer
automatiquement tout deploiement non conforme, gerer les secrets sans jamais les exposer, puis detecter en
continu la derive de configuration et les anomalies, de maniere reproductible et auditable ?

## 3. Reponse BADGER en une image

![Architecture globale BADGER](docs/architecture/badger-architecture.png)

Le pipeline en sept etapes : `docs/architecture/badger-pipeline.png`. Les choix techniques detailles et
leur justification se trouvent dans `docs/architecture/README.md`, le guide pour debutant dans
`docs/guide-debutant.md`, la note de cadrage dans `docs/rapport/`.

| Composant | Ou | Semaine |
|---|---|---|
| Terraform : modules `encryption`, `network`, `security`, `compute`, `serverless`, `vmware_vm` ; environnements `lab`, `prod`, `vmware` | `infra/terraform/` | 1 a 5 |
| Ansible : `base`, `cis_level1`, `postgresql`, `app_server`, `wireguard_peer`, `k3s_server`, `node_exporter`, `alloy`, `opnsense_rules` ; mesure Lynis | `infra/ansible/` | 2 a 4 |
| Pipeline : `ci.yml` (etapes 1 a 5, assistance IA), `deploy.yml` (6 et 7, Vault OIDC, preuves), `drift.yml` (derive toutes les 10 min) | `.github/workflows/`, `pipeline/` | 1 a 5 |
| Politiques : 11 Rego (Conftest) et 3 Kyverno (CEL), toutes testees et reliees a un controle | `policies/` | 2 et 3 |
| Vault : OIDC GitHub, identifiants PostgreSQL dynamiques, injection dans les pods, rotation | `infra/vault/` | 4 |
| Supervision : Prometheus, Loki, Alloy, Grafana (5 tableaux de bord), Alertmanager (12 alertes) | `monitoring/` | 4 |
| Serverless : `drift-detector`, `evidence-collector`, `alert-enricher` (Lambda, EventBridge, SNS) | `infra/terraform/modules/serverless/` | 5 |
| Gouvernance : 21 controles, 11 risques, matrices et inventaire generes, preuves signees | `governance/` | 1 a 5 |
| Scenarios de validation S1 a S5 et rapport genere | `tests/scenarios/`, `tests/resultats/` | 5 et 6 |

## 4. Prerequis

Poste de developpement et runner auto-heberge (Windows 11 avec WSL2 Ubuntu 24.04, ou Linux) :

| Outil | Role | Installation |
|---|---|---|
| Docker Desktop ou Docker Engine | Floci, k3d, Vault, supervision | https://docs.docker.com |
| VMware Workstation Pro (gratuit) | VMs du site on-premise et noeud k3s cloud | https://support.broadcom.com |
| Ollama | Modele de langage local pour l'assistance aux analyses | https://ollama.com |
| Outillage CLI | Terraform, tflint, Conftest, OPA, Checkov, Trivy, Syft, Gitleaks, Helm, k3d, Vault, cosign, Kyverno CLI, Ansible | `bash scripts/setup/install-tools.sh` (sans root, dans `~/.local/bin`) |

Aucun service payant n'est utilise. Aucune carte bancaire n'est necessaire.

## 5. Deploiement rapide

```bash
# 1. Outillage (une seule fois)
bash scripts/setup/install-tools.sh

# 2. Emulateur cloud + backend d'etat Terraform
bash scripts/setup/floci-up.sh

# 3. Environnement de laboratoire (cloud emule)
make plan ENV=lab
make apply ENV=lab
```

Deploiement complet depuis un poste vierge par une seule commande (indicateur de reproductibilite) :

```bash
make bootstrap        # outillage, emulateur, tests des politiques, lab, k3d + Kyverno + application, serverless, preuves
make scenarios        # les cinq scenarios de non-conformite et leur rapport
make help             # toutes les cibles
```

Les parties qui exigent des machines virtuelles (OPNsense, VMs Linux, k3s-cloud, Vault, supervision)
suivent `docs/suivi/actions-utilisateur.md` et les checklists hebdomadaires.

### Runner auto-heberge (zone CI/CD)

Les etapes 5 a 7 du pipeline s'executent sur un runner dedie dans WSL2, qui seul atteint le laboratoire :

```bash
bash scripts/setup/runner-up.sh     # telechargement, enregistrement (jeton ephemere via gh), demarrage
tail -f ~/actions-runner/runner.log # journal
```

Le runner porte les etiquettes `self-hosted, linux, badger-lab`. Il doit etre relance apres un
redemarrage du poste (meme commande, idempotente).

### Publication hebdomadaire

Chaque semaine est developpee sur une branche `week-0N`, puis publiee par pull request :

```bash
bash scripts/semaine/publier.sh 2   # pousse week-02 et ouvre la PR « Semaine 02 » avec le compte rendu
```

## 6. Structure du depot

```
.
├── README.md
├── .github/workflows/      # definition complete du pipeline CI/CD
├── app/demo/               # application de demonstration conteneurisee
├── docs/
│   ├── architecture/       # schemas (.drawio + .png), plan d'adressage, zones de confiance
│   ├── suivi/              # comptes rendus semaine-01.md a semaine-06.md
│   └── rapport/            # rapport final, support de soutenance, annexes (dont usage de l'IA)
├── infra/
│   ├── terraform/          # modules (network, security, compute, cluster, serverless) et environnements
│   ├── ansible/            # roles de configuration et de durcissement CIS Level 1
│   ├── network/            # configuration exportee du pare-feu OPNsense et du VPN WireGuard
│   └── vault/              # politiques, methodes d'authentification, moteurs de secrets
├── pipeline/               # scripts appeles par les workflows, documentation du pipeline
├── policies/               # catalogue des politiques Rego et leurs tests
├── governance/             # catalogue des controles, registre des risques, matrices generees
├── monitoring/             # tableaux de bord Grafana, regles d'alerte
├── scripts/                # outillage (setup, grc, scenarios)
└── tests/
    ├── scenarios/          # les 5 scenarios de non-conformite
    └── resultats/          # rapports SARIF et JSON, SBOM, scores CIS avant et apres
```

## 7. Regles de travail du binome

- Branche `main` protegee : aucune ecriture directe, revue obligatoire par l'autre membre.
- Un commit significatif par membre et par semaine au minimum, sous son propre compte.
- Compte rendu hebdomadaire dans `docs/suivi/semaine-XX.md` avant le dimanche 18h00 (heure du Maroc).
- Aucun secret dans l'historique : hook `pre-commit` avec Gitleaks, puis Gitleaks dans le pipeline.
- Toute source externe est citee dans le code et dans `docs/rapport/references.md`.
- L'usage d'assistants d'IA est consigne dans `docs/rapport/annexe-ia.md`.
- Toute technique offensive est executee uniquement dans le laboratoire isole du binome.

## 8. Captures d'ecran

Les captures des tableaux de bord, du pipeline et des scenarios sont ajoutees dans `docs/architecture/captures/`
au fur et a mesure des semaines.

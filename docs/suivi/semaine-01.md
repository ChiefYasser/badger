# Compte rendu hebdomadaire : semaine 01

Periode : du lundi 16 au dimanche 22 novembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

## 1. Objectifs de la semaine

- Cadrer le projet : lecture du guide, choix du nom BADGER, repartition des roles.
- Mettre en place le depot conforme a la structure imposee et aux regles d'or.
- Fixer l'architecture cible : plan d'adressage, zones de confiance, choix des outils.
- Demarrer l'Infrastructure as Code : emulateur cloud, backend d'etat distant verrouille, module reseau.
- Poser les fondations de la gouvernance : catalogue des controles et registre des risques.
- Preparer le laboratoire VMware : reseaux virtuels et pare-feu OPNsense.

## 2. Travail realise

### Membre A (LAGRINI)

| Element | Emplacement | Etat |
|---|---|---|
| Structure du depot, README, regles du binome | `README.md`, `.gitattributes`, `.gitignore` | fait |
| Detection de secrets en pre-commit et configuration Gitleaks | `.pre-commit-config.yaml`, `.gitleaks.toml` | fait |
| Script d'installation de l'outillage sans droits root, versions epinglees | `scripts/setup/install-tools.sh` | fait |
| Emulateur cloud Floci et backend S3 versionne et chiffre pour l'etat Terraform | `infra/local/docker-compose.yml`, `scripts/setup/floci-up.sh` | fait |
| Module Terraform `network` : VPC, sous-reseaux, routage, journaux de flux, SG par defaut vide | `infra/terraform/modules/network/` | fait, applique sur Floci |
| Environnement `lab` avec backend distant verrouille (`use_lockfile`) | `infra/terraform/envs/lab/` | fait |
| Pipeline, premiere version : fmt, validate, tflint, Gitleaks, Checkov, Trivy config | `.github/workflows/ci.yml` | fait |
| Catalogue de 20 controles relies a ISO 27001:2022, CIS, NIST 800-53, DNSSI, loi 05-20 | `governance/controls.yaml` | fait |
| Registre de 11 risques (ISO 27005 / EBIOS RM simplifie) | `governance/risques.yaml` | fait |
| Generateur des matrices de correspondance | `scripts/grc/generate-matrix.py` | fait |
| Plan d'adressage et zones de confiance | `docs/architecture/` | fait |

### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| Reseaux virtuels VMware (VMnet8 NAT, VMnet1, VMnet2, VMnet3) | `docs/architecture/plan-adressage.md` | a faire selon `docs/suivi/taches-semaine-01-nmar.md` |
| Installation de l'appliance OPNsense (fw-onprem) | `infra/network/opnsense/` | a faire |
| Schema d'architecture (.drawio et export .png) | `docs/architecture/` | brouillon fourni, a completer |
| Verification de l'outillage dans WSL2 | | a faire |

## 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Floci pour l'emulation AWS | Gratuit, MIT, sans compte ; LocalStack a ferme son edition gratuite en mars 2026 ; 28/28 tests Terraform |
| VMware Workstation Pro pour le site on-premise et le noeud k3s cloud | Gratuit depuis novembre 2024, deja installe, editeur de reseaux virtuels adapte a la segmentation |
| GitHub Actions avec runner auto-heberge pour les etapes qui touchent le laboratoire | Depot deja sur GitHub ; runner isole exige par le guide ; les runners GitHub n'atteignent pas le laboratoire |
| OPA/Rego avec Conftest pour les politiques | Standard Policy-as-Code, metadonnees normatives dans chaque politique, tests natifs `opa test` |
| OPNsense plutot que pfSense | Entierement open source, API REST pour detecter les modifications manuelles (scenario 4), exporter Prometheus disponible |
| Ollama (modele local) pour l'assistance IA | Aucune donnee ne sort du laboratoire, aucun cout, aucun quota ; l'IA explique mais ne decide jamais |
| Gouvernance « as code » (YAML versionne, matrices generees) | Les livrables (matrice de correspondance, registre des risques) sont produits depuis le code, toujours a jour |

## 4. Difficultes rencontrees et solutions

- Espace disque initial insuffisant (21 Go) pour les VMs : nettoyage effectue, 96 Go disponibles.
- Installation d'outils sans droits administrateur dans WSL2 : script d'installation dans `~/.local/bin`
  avec binaires statiques et `uv` pour les outils Python.
- `driftctl` est archive depuis decembre 2025 : la detection de derive reposera sur un `terraform plan`
  planifie (fonction serverless, semaine 5) et sur la comparaison de la configuration OPNsense.

## 5. Indicateurs

| Indicateur | Cible | Semaine 1 |
|---|---|---|
| Secrets en clair dans l'historique | 0 | 0 (Gitleaks) |
| Politiques personnalisees testees | 10 | 0 (planifiees semaine 2) |
| Controles catalogues | | 20 |
| Risques identifies | | 11 |

## 6. Plan de la semaine 2

- Modules Terraform `security` et `compute`, application sur Floci.
- Pipeline etapes 1 a 5 completes, dont `terraform plan` en JSON evalue par Conftest.
- Dix politiques Rego avec tests positifs et negatifs et correspondance CIS / ISO 27001.
- VMs srv-app et srv-db, inventaire Ansible, score Lynis initial.
- Modele de menaces STRIDE de la chaine CI/CD (12 menaces minimum).
- Chapitre « Etat de l'art » : premiere version.

## 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour la redaction de la structure du depot, de la documentation et
du code Terraform de cette semaine, sous relecture du binome. Detail dans `docs/rapport/annexe-ia.md`.

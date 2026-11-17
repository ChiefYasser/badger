# Annexe : declaration d'usage des outils d'intelligence artificielle

Conformement a la regle d'or n° 4 du guide cadre, le binome declare ici l'usage d'assistants d'IA. Les
etudiants restent responsables de l'ensemble du contenu soumis et sont en mesure de l'expliquer.

## 1. Outils utilises

| Outil | Nature | Usage |
|---|---|---|
| Claude Code (Anthropic) | Agent de developpement assiste | Aide a la redaction de code, de configuration et de documentation, relue et validee par le binome |
| Ollama avec un modele local (Llama 3.2 3B ou Qwen 2.5) | Composant du projet | Fonctionnalite integree au pipeline : explication des resultats de scan et classification des derives. N'intervient dans aucune decision de blocage |

## 2. Journal par semaine

### Semaine 01

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| Structure du depot, `README.md`, `.gitignore`, `.gitattributes` | Redaction initiale a partir de la structure imposee par le guide | LAGRINI |
| `scripts/setup/install-tools.sh`, `scripts/setup/floci-up.sh`, `Makefile` | Redaction initiale, versions verifiees sur les depots officiels | LAGRINI |
| Module Terraform `network`, environnement `lab`, backend | Redaction initiale a partir de la documentation du fournisseur AWS pour Terraform | LAGRINI, test d'application sur Floci |
| `governance/controls.yaml`, `governance/risques.yaml` | Proposition de structure et de correspondances normatives, verifiees par le binome avec les textes de reference | LAGRINI |
| `docs/architecture/plan-adressage.md`, `zones-de-confiance.md` | Mise en forme des choix d'adressage decides par le binome | LAGRINI, NMAR |
| Compte rendu semaine 01 | Mise en forme | LAGRINI |

### Semaine 02

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| Modules Terraform `security` et `compute` | Redaction initiale a partir de la documentation du fournisseur AWS, verification par `terraform validate`, tflint, Checkov et application sur Floci | LAGRINI |
| Politiques Rego et tests (`policies/`) | Redaction initiale ; chaque politique relue et expliquee par le binome, tests executes avec `opa test` | LAGRINI |
| `scripts/grc/check-policy-metadata.py` | Redaction initiale | LAGRINI |
| Workflow `ci.yml` (etapes 4 et 5), `scripts/setup/runner-up.sh` | Redaction initiale, execution verifiee sur le runner | LAGRINI |
| Application `app/demo` | Redaction initiale | LAGRINI |
| Roles Ansible `base` et `cis_level1` | Redaction initiale a partir du CIS Ubuntu 24.04 Benchmark, a executer et mesurer par le membre B | NMAR |
| `docs/architecture/menaces-stride.md` | Proposition de la liste des menaces, discutee et completee par le binome | LAGRINI, NMAR |
| Compte rendu semaine 02 | Mise en forme | LAGRINI |

### Semaine 03

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| Workflow `deploy.yml`, `pipeline/scripts/post-deploy-tests.sh` | Redaction initiale, execution verifiee sur le runner et sur Floci | LAGRINI |
| Environnement Terraform `prod`, environnement `vmware` et module `vmware_vm` | Redaction initiale | LAGRINI, execution par NMAR |
| Manifestes `app/demo/k8s`, politiques Kyverno CEL et tests | Redaction initiale, validation sur k3d (refus du pod privilegie) | LAGRINI |
| Roles Ansible `k3s_server`, `wireguard_peer`, `postgresql`, `app_server`, `opnsense_rules` | Redaction initiale a partir des documentations officielles, a executer sur les VMs | NMAR |
| `docs/rapport/chapitres/02-conception.md` | Structure et premiere redaction a partir des documents d'architecture | LAGRINI, NMAR |
| Compte rendu semaine 03, checklist du membre B, liste des actions utilisateur | Mise en forme | LAGRINI |

### Semaine 04

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| `infra/vault/` (values, setup.sh, politiques, rotation-demo.sh) | Redaction initiale a partir de la documentation HashiCorp, execution verifiee sur k3d | LAGRINI, execution sur k3s-cloud par NMAR |
| `monitoring/` (valeurs Helm, regles d'alerte, generateur de tableaux de bord, install.sh) | Redaction initiale | LAGRINI, installation par NMAR |
| `pipeline/scripts/evidence-bundle.sh`, `push-metrics.py`, `deploy.yml` | Redaction initiale | LAGRINI |
| Roles Ansible `node_exporter`, `alloy`, exporter WireGuard | Redaction initiale | NMAR |
| Schemas draw.io (`scripts/docs/archlib.py`, generateurs), note de cadrage, guide debutant | Redaction initiale et rendu, relus par le binome | LAGRINI, NMAR |
| Compte rendu semaine 04 | Mise en forme | LAGRINI |

### Semaine 05

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| Module Terraform `serverless` et les trois fonctions Python | Redaction initiale, application et invocation verifiees sur Floci | LAGRINI |
| `drift.yml`, `opnsense-drift.py`, `ai-triage.py` | Redaction initiale | LAGRINI |
| Scripts des scenarios `tests/scenarios/` et `scenarios-report.py` | Redaction initiale, execution sur le poste | LAGRINI, execution en laboratoire par NMAR |
| `docs/rapport/chapitres/03-implementation.md` | Structure et premiere redaction a partir des resultats mesures | LAGRINI, NMAR |
| Compte rendu semaine 05 | Mise en forme | LAGRINI |

Fonctionnalite IA du produit (distincte de l'assistance a la redaction) : `pipeline/scripts/ai-triage.py`
et la fonction `alert-enricher` utilisent le modele local Qwen 2.5 3B via Ollama. Les donnees envoyees
sont des rapports d'outils dont les adresses IP et les secrets sont retires ; le modele n'a aucun
pouvoir de decision.

### Semaine 06

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| `scripts/setup/bootstrap.sh`, cibles `make` | Redaction initiale | LAGRINI, execution par NMAR |
| Introduction, conclusion, assemblage du rapport (`assemble-report.py`), support de soutenance (`soutenance.py`) | Structure et premiere redaction a partir des chapitres et des resultats mesures ; relecture et reecriture par le binome | LAGRINI, NMAR |
| Compte rendu semaine 06 | Mise en forme | LAGRINI |

## 3. Donnees transmises aux outils

Aucune donnee reelle, aucun secret, aucune information personnelle n'a ete transmise. Le modele Ollama
s'execute localement dans la zone CI/CD du laboratoire et ne communique avec aucun service externe.

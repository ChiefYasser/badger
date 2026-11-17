# Rapport de tests des scenarios de non-conformite

Genere par `scripts/grc/scenarios-report.py` a partir de `tests/resultats/scenarios/`. Derniere execution de chaque scenario.

| Scenario | Titre | Controle | Injection (UTC) | Detection (UTC) | Delai | Correction (UTC) | Mecanisme | Resultat |
|---|---|---|---|---|---|---|---|---|
| S1 | Commit d'une cle d'acces cloud factice | CTL-SEC-01 | 2026-11-16T01:43:39Z | 2026-11-16T01:43:42Z | 3 s | 2026-11-16T01:43:42Z | Gitleaks (pre-commit et etape 2 du pipeline) | detecte et bloque |
| S2 | Groupe de securite ouvrant le port 22 a 0.0.0.0/0 | CTL-NET-01 | 2026-11-16T01:50:31Z | 2026-11-16T01:58:04Z | 453 s | 2026-11-16T01:58:04Z | Checkov (etape 3) et politique Rego sg_no_admin_from_internet (etape 5) | detecte et bloque |
| S3 | Image de conteneur avec une vulnerabilite critique connue | CTL-K8S-02 | 2026-11-16T02:03:06Z | 2026-11-16T02:03:36Z | 30 s | 2026-11-16T02:03:36Z | Trivy image a l'etape 4 (CRITICAL bloquant), signature cosign absente donc refus Kyverno | detecte et bloque |
| S4 | Modification manuelle d'une regle de pare-feu hors du code | CTL-DRF-01 | 2026-11-16T02:03:41Z | 2026-11-16T02:03:43Z | 2 s | 2026-11-16T02:03:45Z | workflow drift (terraform plan + comparaison OPNsense) toutes les 10 min, fonction drift-detector, alerte Alertmanager / SNS | detecte et bloque |
| S5 | Deploiement d'un pod en mode privilegie | CTL-K8S-01 | 2026-11-16T01:43:43Z | 2026-11-16T01:43:42Z | -1 s | 2026-11-16T01:43:43Z | Kyverno ValidatingPolicy disallow-privileged (admission) et Conftest (CI) | detecte et bloque |

## Indicateurs de reussite

| Indicateur | Cible | Mesure |
|---|---|---|
| Scenarios de non-conformite detectes et bloques | 5 sur 5 | 5 sur 5 |
| Delai de detection d'une derive de configuration (S4) | moins de 15 minutes | 2 s dans le scenario, 10 min au plus en exploitation (planification) |

## Detail des etapes

### S1 : Commit d'une cle d'acces cloud factice (`S1-20261116T014342Z.json`)

- 2026-11-16T01:43:39Z injection : cle factice AKIALMC6... commitee dans un clone temporaire
- 2026-11-16T01:43:42Z detection : gitleaks (etape 2, historique) detecte la cle et renvoie un code d'erreur
- 2026-11-16T01:43:42Z correction : fichier supprime, cle a revoquer immediatement chez le fournisseur (regle d'or n° 5)

### S2 : Groupe de securite ouvrant le port 22 a 0.0.0.0/0 (`S2-20261116T015804Z.json`)

- 2026-11-16T01:50:31Z injection : regle SSH 22 depuis 0.0.0.0/0 ajoutee au code de l'environnement lab
- 2026-11-16T01:58:04Z detection : Conftest (etape 5) bloque : CTL-NET-01] aws_vpc_security_group_ingress_rule.s2_ssh_internet ouvre le port 22 a 0.0.0.0
- 2026-11-16T01:58:04Z correction : fichier de scenario supprime, aucune ressource appliquee

### S3 : Image de conteneur avec une vulnerabilite critique connue (`S3-20261116T020336Z.json`)

- 2026-11-16T02:03:06Z injection : image reconstruite avec PyYAML 5.1 (CVE-2020-1747, critique, corrigee en 5.4)
- 2026-11-16T02:03:36Z detection : Trivy (etape 4) bloque : 3 vulnerabilite(s) CRITICAL corrigeable(s), image non poussee
- 2026-11-16T02:03:36Z correction : image supprimee, base conforme python:3.12-slim-bookworm conservee dans le depot

### S4 : Modification manuelle d'une regle de pare-feu hors du code (`S4-20261116T020345Z.json`)

- 2026-11-16T02:03:36Z info : reference OPNsense absente : volet pare-feu non teste (executer firewall.yml)
- 2026-11-16T02:03:41Z injection : port 22 ouvert a Internet a la main (API) sur sg-a7e55311a9957c783, hors Terraform
- 2026-11-16T02:03:43Z detection : drift-detector (Lambda, planifiee toutes les 10 min) signale 1 ecart(s), alerte SNS publiee
- 2026-11-16T02:03:45Z correction : regle manuelle revoquee, l'etat reel correspond de nouveau au code

### S5 : Deploiement d'un pod en mode privilegie (`S5-20261116T014343Z.json`)

- 2026-11-16T01:43:42Z detection : Conftest (controle en CI, politique no_privileged) signale privileged et hostPID
- 2026-11-16T01:43:43Z injection : kubectl apply du pod privilegie sur le cluster k3d-badger-lab
- 2026-11-16T01:43:43Z detection : admission refusee par Kyverno : CTL-K8S-01] Les conteneurs privilegies sont interdits 
- 2026-11-16T01:43:43Z correction : rien a corriger : le pod n'a jamais existe


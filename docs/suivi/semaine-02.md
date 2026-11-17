# Compte rendu hebdomadaire : semaine 02

Periode : du lundi 23 au dimanche 29 novembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

## 1. Objectifs de la semaine

- Completer l'Infrastructure as Code du site cloud : modules `security` et `compute`.
- Livrer les dix politiques Policy-as-Code avec tests positifs et negatifs et correspondance normative.
- Etendre le pipeline aux etapes 4 (image, SBOM, signature) et 5 (politiques sur le plan).
- Mettre en service le runner auto-heberge de la zone CI/CD.
- Rediger le modele de menaces STRIDE de la chaine CI/CD.
- Preparer les machines virtuelles Linux et mesurer le score Lynis initial.

## 2. Travail realise

### Membre A (LAGRINI)

| Element | Emplacement | Etat |
|---|---|---|
| Module `security` : cle KMS avec rotation, buckets journaux et preuves (chiffres, prives, verrouillage d'objets 365 jours), groupes de securite par couche | `infra/terraform/modules/security/` | fait, applique sur Floci |
| Module `compute` : instance applicative privee, IMDSv2, volume chiffre, role IAM au moindre privilege | `infra/terraform/modules/compute/` | fait, applique sur Floci |
| Onze politiques Rego (dix sur le plan Terraform, une sur les manifestes Kubernetes), 50 tests unitaires | `policies/` | fait, `opa test` 50/50 |
| Verification automatique des metadonnees et des tests de chaque politique (CTL-GOV-01) | `scripts/grc/check-policy-metadata.py` | fait |
| Pipeline etape 4 : build, Trivy image (bloque sur CRITICAL), SBOM SPDX, signature cosign sans cle | `.github/workflows/ci.yml` | fait |
| Pipeline etape 5 : `terraform plan` en JSON et Conftest sur le runner `badger-lab` | `.github/workflows/ci.yml` | fait |
| Runner auto-heberge, installation sans root, enregistrement par jeton ephemere | `scripts/setup/runner-up.sh` | fait |
| Application de demonstration conteneurisee (utilisateur non root, identifiants fournis par Vault) | `app/demo/` | fait |
| Modele de menaces STRIDE, 17 menaces et contre-mesures | `docs/architecture/menaces-stride.md` | fait |
| Catalogue mis a jour (21 controles, 9 implementes) et matrices regenerees | `governance/` | fait |

### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| VMs srv-app et srv-db (Ubuntu 24.04) sur les reseaux VMnet1 et VMnet2 | `docs/suivi/taches-semaine-02-nmar.md` | a faire |
| Cle SSH du laboratoire et acces Ansible aux deux VMs | `scripts/setup/lab-keys.sh` | a faire |
| Score Lynis initial (phase avant) | `tests/resultats/cis/` | a faire |
| Roles Ansible `base` et `cis_level1` relus, inventaire valide | `infra/ansible/` | a relire |

## 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Regles de groupes de securite en ressources separees (`aws_vpc_security_group_ingress_rule`) | Chaque regle porte une description et une etiquette, les politiques Rego les evaluent individuellement |
| Verrouillage d'objets en mode GOVERNANCE plutot que COMPLIANCE | Permet la suppression du laboratoire en fin de projet avec un droit explicite et trace ; COMPLIANCE rendrait le bucket indestructible |
| Correspondance VPC / journaux de flux par comptage | Les identifiants de VPC sont inconnus au moment du plan ; le comptage reste verifiable et teste |
| Conftest avec `--all-namespaces` et un paquet par politique | Isolation des politiques, messages prefixes par l'identifiant de controle, tests unitaires cibles |
| Image poussee seulement apres succes de Trivy, signee par cosign sans cle | La signature est verifiee par Kyverno a l'admission (semaine 3), ce qui ferme la menace M09 |

## 4. Difficultes rencontrees et solutions

- Rego v1 interdit de nommer une variable locale `input` dans les tests : variables renommees `plan`.
- `opa check --strict` refuse les arguments inutilises dans les fonctions : utilisation de `_`.
- Le debit reseau du poste limite le telechargement des fournisseurs Terraform (plus de 300 Mo) :
  activation d'un cache de fournisseurs partage (`TF_PLUGIN_CACHE_DIR`).
- Floci ne fournit pas d'AMI Ubuntu : identifiant d'AMI parametre et ignore dans les changements
  (`lifecycle.ignore_changes`), le durcissement reel est fait par Ansible sur les VMs.

## 5. Indicateurs

| Indicateur | Cible | Semaine 2 |
|---|---|---|
| Politiques personnalisees testees et documentees | 10 | 11 (50 tests) |
| Secrets en clair dans l'historique Git | 0 | 0 |
| Menaces STRIDE documentees | 12 | 17 |
| Controles implementes / catalogues | | 9 / 21 |
| Ressources Terraform appliquees sur Floci | | 13 (S1) + modules security et compute |

## 6. Plan de la semaine 3

- Workflow `deploy.yml` : approbation manuelle (environnement `production`), `terraform apply`, tests
  post-deploiement.
- Environnement `prod` Terraform.
- k3s sur la VM cloud, Kyverno (interdiction des conteneurs privilegies, images signees), application
  de demonstration deployee.
- Tunnel WireGuard entre OPNsense et gw-cloud, regles de pare-feu gerees par Ansible.
- Durcissement CIS Level 1 applique, score Lynis apres.
- Chapitres « Etat de l'art » et « Conception » du rapport.

## 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'ecriture initiale des modules Terraform, des politiques
Rego et de leurs tests, du workflow et des roles Ansible, sous relecture du binome. Detail dans
`docs/rapport/annexe-ia.md`.

# Compte rendu hebdomadaire : semaine 05

Periode : du lundi 14 au dimanche 20 decembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

## 1. Objectifs de la semaine

- Fonctions serverless sur l'emulateur : detection de derive planifiee, verification des preuves,
  enrichissement des alertes.
- Detection de derive complete : `terraform plan` planifie et comparaison du pare-feu, alerte en moins
  de 15 minutes.
- Assistance IA locale dans les pull requests et sur les alertes, sans pouvoir de decision.
- Premiere execution des cinq scenarios de non-conformite avec horodatages.

## 2. Travail realise

### Membre A (LAGRINI)

| Element | Emplacement | Etat |
|---|---|---|
| Module Terraform `serverless` : trois fonctions Lambda Python 3.12, roles IAM minimaux, journaux chiffres, tracage, sujet SNS | `infra/terraform/modules/serverless/` | fait, applique sur Floci |
| `drift-detector` : EventBridge toutes les 10 min, comparaison etat Terraform / ressources reelles (SG, buckets, instances), rapport S3, metriques, SNS | `functions/drift-detector/` | fait, invoquee avec succes |
| `evidence-collector` : notification S3 sur chaque `manifest.json`, verification SHA-256 de chaque fichier, index des lots | `functions/evidence-collector/` | fait |
| `alert-enricher` : abonne SNS, classification et explication par Ollama (zone Z6), fiche d'incident S3 | `functions/alert-enricher/` | fait |
| Workflow `drift.yml` : `terraform plan -detailed-exitcode` toutes les 10 min sur lab et prod, comparaison OPNsense, metriques, alerte SNS | `.github/workflows/drift.yml` | fait |
| `opnsense-drift.py` : comparaison de l'export API avec la reference versionnee, regles sans prefixe `badger:` = manuelles | `pipeline/scripts/` | fait, teste hors ligne |
| `ai-triage.py` et job `ai-triage` : lecture des constats (Checkov, Trivy, Conftest) par le modele local, commentaire de pull request, redaction des IP et secrets | `pipeline/scripts/`, `ci.yml` | fait |
| Scripts des cinq scenarios avec horodatages injection, detection, correction, et rapport genere | `tests/scenarios/`, `scripts/grc/scenarios-report.py` | fait, S1 a S5 executes sur le poste, 5 sur 5 detectes |
| Politique d'images signees migree vers le schema `policies.kyverno.io/v1` | `policies/kubernetes/kyverno/` | fait |
| Chapitre « Implementation et tests », premiere version | `docs/rapport/chapitres/03-implementation.md` | fait |

### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| Scenario S4 en laboratoire complet (regle manuelle OPNsense par l'API, detection par le workflow drift) | `tests/resultats/scenarios/S4-*.json` | a faire |
| Scenario S5 sur k3s-cloud (refus Kyverno), S2 et S3 relances depuis le runner | `tests/resultats/scenarios/` | a faire |
| Captures : alerte de derive dans Alertmanager, fiche d'incident enrichie, commentaire IA dans une PR | `docs/architecture/captures/` | a faire |

## 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Deux detecteurs de derive complementaires : fonction Lambda (API cloud) et workflow planifie (`terraform plan` et OPNsense) | Le guide demande explicitement un `terraform plan` planifie ; la fonction serverless apporte la detection cote cloud sans runner et repond au souhait d'integrer le serverless |
| Lambda sans Terraform embarque | Terraform et ses fournisseurs depassent la taille d'un paquet Lambda ; la comparaison par API sur les attributs de securite est plus rapide et suffisante |
| IA locale uniquement en lecture (explication, classification) | Resultat non deterministe : impropre a une decision de blocage ; aucune donnee ne quitte le laboratoire |
| Redaction des adresses IP et secrets avant tout appel au modele | Defense en profondeur meme avec un modele local (menace M16) |
| Scenarios executes dans des clones ou fichiers temporaires | L'historique du depot ne contient jamais la cle factice ni la regle non conforme (regle d'or n° 5) |

## 4. Difficultes rencontrees et solutions

- Les identifiants CEL n'acceptent pas les tirets : attestor renomme `pipelineGithub`.
- Le schema `ImageValidatingPolicy` v1 ne possede plus `mutateDigest`, `verifyDigest`, `required` :
  politique reecrite selon `kubectl explain`.
- La politique de durcissement des pods bloquait l'installation de Vault et de la supervision :
  perimetre limite aux espaces de noms etiquetes `badger.io/pod-hardening=enforce`.
- Le volet pare-feu de S4 est teste hors ligne sur le poste (export modifie) en attendant le
  laboratoire complet du membre B.
- Les fonctions s'executent dans des conteneurs : `localhost:4566` ne designe pas l'emulateur depuis
  la fonction. Variable `functions_aws_endpoint` (`host.docker.internal:4566`) distincte du point
  d'acces du poste ; en production reelle elle reste vide (API AWS native).
- Premiere version de S3 fondee sur une base en fin de vie : Trivy ne signalait rien car le pipeline
  ignore les CVE sans correctif. Scenario reecrit avec une dependance ancienne corrigee (PyYAML 5.1,
  CVE-2020-1747), detectee en 30 s.
- La chaine complete a ete observee de bout en bout sur S4 : ecart signale par la fonction, alerte SNS,
  fiche d'incident ecrite par `alert-enricher` avec explication du modele local en 61 s
  (`tests/resultats/incidents/`).

## 5. Indicateurs

| Indicateur | Cible | Semaine 5 |
|---|---|---|
| Scenarios detectes et bloques | 5 sur 5 | 5 sur 5 sur le poste (S4 : volet cloud par la fonction, volet pare-feu hors ligne), S4 complet en laboratoire a venir |
| Delai de detection de derive | < 15 min | planification 10 min (Lambda et workflow), detection immediate dans le scenario |
| Fonctions serverless deployees | | 3 |
| Controles implementes / catalogues | | 21 / 21 |

## 6. Plan de la semaine 6

- Seconde execution des cinq scenarios en laboratoire complet, rapport final des scenarios.
- `make bootstrap` : deploiement complet depuis un poste vierge, teste par l'autre membre.
- Rapport de PFA (40 a 50 pages), support de soutenance, captures, references IEEE.

## 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'ecriture initiale des fonctions, des scripts de scenario
et de la documentation, sous relecture du binome. L'assistant IA integre au projet (Ollama) est une
fonctionnalite du produit, declaree au chapitre 3. Detail dans `docs/rapport/annexe-ia.md`.

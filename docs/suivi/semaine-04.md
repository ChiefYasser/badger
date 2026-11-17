# Compte rendu hebdomadaire : semaine 04

Periode : du lundi 7 au dimanche 13 decembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

## 1. Objectifs de la semaine

- Vault : deploiement dans k3s, procedure d'initialisation et de descellement, authentification du
  pipeline par OIDC GitHub, identifiants PostgreSQL dynamiques, injection dans les pods, rotation.
- Supervision : Prometheus, Loki, Grafana, Alertmanager ; collecte des deux sites, du pare-feu et du VPN.
- Lot de preuves signe et archive a chaque execution du pipeline.
- Schemas d'architecture au standard professionnel, note de cadrage et guide pour l'encadrante.

## 2. Travail realise

### Membre A (LAGRINI)

| Element | Emplacement | Etat |
|---|---|---|
| Vault : chart Helm, `setup.sh` (init 5 parts seuil 3, descellement, audit, politiques, jwt GitHub OIDC, kubernetes, kv, database PostgreSQL, rotation racine, revocation du jeton racine) | `infra/vault/` | fait, teste sur k3d |
| Demonstration de rotation avec rapport JSON horodate | `infra/vault/rotation-demo.sh` | fait |
| Injection des identifiants dynamiques dans le pod (annotations Vault Agent, compte de service, jeton projete) | `app/demo/k8s/` | fait |
| Pipeline : authentification Vault par OIDC (`hashicorp/vault-action`, aucun secret GitHub), image par digest, lot de preuves signe, metriques | `.github/workflows/deploy.yml` | fait |
| Lot de preuves : manifeste SHA-256, signature cosign sans cle, archivage S3 verrouille | `pipeline/scripts/evidence-bundle.sh` | fait |
| Metriques du pipeline et de la conformite vers le Pushgateway | `pipeline/scripts/push-metrics.py` | fait |
| Supervision : valeurs Helm, regles d'alerte (12 alertes etiquetees par controle), 5 tableaux de bord generes, recepteur de secours | `monitoring/` | fait |
| Schemas d'architecture et de pipeline (draw.io, PNG, SVG, PDF) avec bibliotheque de generation | `docs/architecture/`, `scripts/docs/` | fait |
| Note de cadrage (Word) et guide debutant pour l'encadrante et le binome | `docs/rapport/` | fait |

### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| `bash infra/vault/setup.sh` sur k3s-cloud avec `VAULT_DB_ADMIN_PASSWORD` (srv-db), parts de cle partagees | `~/.badger/vault-init.json` (hors Git) | a faire |
| `bash monitoring/install.sh` sur k3s-cloud, plugin node_exporter et syslog distant sur OPNsense | `monitoring/README.md` | a faire |
| Roles `node_exporter`, `alloy`, exporter WireGuard appliques (`site.yml --tags monitoring,vpn`) | `infra/ansible/` | a faire |
| Captures : Grafana (tunnel, pare-feu, noeuds), Vault (identifiant dynamique), rotation | `docs/architecture/captures/` | a faire |

## 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Vault en serveur autonome (stockage fichier) dans k3s, jamais en mode dev | Le mode dev n'est ni scelle ni persistant ; le serveur autonome impose la procedure de descellement demandee par le guide |
| 5 parts de cle, seuil 3, jeton racine revoque | Aucun membre ne detient seul le pouvoir de desceller ; les operations courantes passent par un jeton limite de 8 h |
| Role JWT lie au depot et aux environnements `lab` et `production`, TTL 15 min | Un jeton vole expire vite et ne peut pas etre emis depuis un autre depot ou une branche de travail |
| Identifiants PostgreSQL de 1 h, compte racine tourne par Vault | Repond a l'incident « cle commitee » : il n'existe plus d'identifiant durable a voler |
| Supervision reduite (un noeud, retention 7 et 14 jours) | Contraintes du portable ; les composants et la configuration sont identiques a une installation de production |
| Metriques poussees (Pushgateway) pour le pipeline et la derive | Les executions sont courtes et ne peuvent pas etre collectees par scrutation ; Prometheus garde l'historique |
| Recepteur d'alertes de secours qui journalise dans Loki | Garantit une trace horodatee de chaque alerte meme sans SMTP configure |

## 4. Difficultes rencontrees et solutions

- L'emulateur Floci perdait son etat au redemarrage de Docker : activation de la persistance
  (`FLOCI_STORAGE_MODE: hybrid`, volume `/app/data`) et re-application du laboratoire.
- Un manque de memoire du poste a interrompu une mise a niveau de Kyverno : relance apres liberation
  de memoire ; les profils de ressources des charts ont ete reduits.
- Les relecteurs obligatoires d'environnement restent indisponibles sans GitHub Pro : l'approbation
  par issue est conservee et tracee dans le lot de preuves (`approbation-<run>.json`).

## 5. Indicateurs

| Indicateur | Cible | Semaine 4 |
|---|---|---|
| Secrets statiques dans la CI | 0 | 0 (OIDC vers Vault) |
| Duree de vie des identifiants de base | limitee | 1 h (4 h max), revocation demontree |
| Alertes definies et etiquetees par controle | | 12 |
| Tableaux de bord | 4 exiges | 5 (tunnel, pare-feu, noeuds, pipeline, conformite) |
| Controles implementes / catalogues | | 17 / 21 |

## 6. Plan de la semaine 5

- Fonctions serverless sur Floci : drift-detector (toutes les 10 min), evidence-collector, alert-enricher.
- Assistance IA locale (Ollama) dans les pull requests et sur les alertes de derive.
- Premiere execution des cinq scenarios avec horodatages.
- Chapitre « Implementation et tests », premiere version.

## 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'ecriture initiale des scripts Vault, des valeurs Helm,
des regles d'alerte, des tableaux de bord et des schemas, sous relecture du binome. Detail dans
`docs/rapport/annexe-ia.md`.

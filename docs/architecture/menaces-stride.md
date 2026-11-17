# Modele de menaces STRIDE de la chaine CI/CD

Version 1.0, semaine 2. Methode : decomposition de la chaine en elements (acteurs, processus, flux,
depots de donnees, frontieres de confiance), puis application de STRIDE a chaque element
(Shostack, 2014). Les contre-mesures renvoient aux controles de `governance/controls.yaml` et aux
techniques MITRE ATT&CK pertinentes.

## 1. Perimetre et frontieres de confiance

| Element | Type | Frontiere |
|---|---|---|
| Developpeur et son poste | Acteur externe | Z0 vers GitHub |
| Depot GitHub (code, workflows, secrets, environnements) | Depot de donnees | Service tiers |
| Runner GitHub (etapes 1 a 4) | Processus | Infrastructure GitHub |
| Runner auto-heberge badger-lab (etapes 5 a 7) | Processus | Z6, zone CI/CD |
| Registre d'images GHCR | Depot de donnees | Service tiers |
| Floci, etat Terraform, bucket de preuves | Depot de donnees | Z6 et Z7 |
| Vault | Processus et depot de secrets | Z2 |
| Cluster k3s, Kyverno | Processus | Z2 |
| OPNsense, VMs on-premise | Cibles du deploiement | Z4, Z5 |
| Ollama | Processus | Z6 |

## 2. Menaces et contre-mesures

| # | Element | Categorie STRIDE | Menace | Vraisemblance | Impact | Contre-mesures | Controles | ATT&CK |
|---|---|---|---|---|---|---|---|---|
| M01 | Depot GitHub | Spoofing | Un attaquant pousse du code en usurpant un membre du binome (jeton vole, session) | 2 | 4 | Authentification forte sur GitHub, branche main protegee, revue obligatoire par l'autre membre, commits signes recommandes | CTL-CI-03 | T1078 Valid Accounts |
| M02 | Workflows | Tampering | Modification d'un workflow dans une PR pour exfiltrer des jetons ou sauter une etape | 3 | 4 | CODEOWNERS sur `.github/`, revue obligatoire, `pull_request` sans acces aux secrets, etapes bloquantes cote serveur (environnement production) | CTL-CI-01, CTL-CI-03 | T1195.002 Supply Chain |
| M03 | Actions tierces | Tampering | Compromission d'une action GitHub utilisee par le pipeline (chaine d'approvisionnement) | 2 | 4 | Actions epinglees par version majeure puis par SHA en production, liste restreinte d'actions autorisees dans les parametres du depot | CTL-CI-02 | T1195.001 |
| M04 | Runner auto-heberge | Elevation of privilege | Un job malveillant execute sur le runner atteint le laboratoire (Floci, k3s, Vault) | 2 | 4 | Runner dedie a ce depot, etiquette specifique, jobs de PR externes non autorises, compte sans sudo, reseau Z6 segmente | CTL-CI-03 | T1609 Container Admin Command |
| M05 | Jetons GITHUB_TOKEN | Elevation of privilege | Permissions par defaut trop larges utilisees pour modifier le depot ou publier des paquets | 3 | 3 | `permissions: contents: read` global, elargissement explicite par job | CTL-CI-02 | T1528 Steal Application Access Token |
| M06 | Secrets du pipeline | Information disclosure | Un secret statique (cle cloud, jeton Vault) stocke dans GitHub ou dans le code fuit dans les journaux ou l'historique | 3 | 4 | Aucun secret statique : OIDC GitHub vers Vault, Gitleaks en pre-commit et en CI, masquage des journaux | CTL-SEC-01 | T1552.001 Credentials in Files |
| M07 | Etat Terraform | Information disclosure | L'etat contient des attributs sensibles ; lecture par un tiers du bucket ou commit accidentel | 2 | 4 | Etat distant uniquement, bucket prive, versionne et chiffre, `.gitignore`, pas de `terraform output` sensible dans les journaux | CTL-CRY-01, CTL-NET-02 | T1530 Data from Cloud Storage |
| M08 | Etat Terraform | Tampering | Deux executions simultanees corrompent l'etat, ou un attaquant modifie l'etat pour forcer une derive | 2 | 3 | Verrouillage natif par fichier `.tflock`, versionnage du bucket, `concurrency` dans les workflows | CTL-DRF-01 | T1565 Data Manipulation |
| M09 | Images de conteneurs | Tampering | Image substituee entre le scan et le deploiement, ou image non construite par le pipeline deployee sur k3s | 2 | 4 | Reference par digest, signature cosign sans cle, verification de signature par Kyverno a l'admission | CTL-K8S-02 | T1525 Implant Internal Image |
| M10 | Registre d'images | Information disclosure | Image contenant des secrets ou des fichiers de configuration internes | 2 | 3 | `.dockerignore`, Trivy secret scanning sur l'image, image minimale sans shell | CTL-SEC-01, CTL-K8S-02 | T1552 |
| M11 | Evaluation des politiques | Tampering | Un developpeur affaiblit une politique Rego ou son test pour faire passer une configuration non conforme | 3 | 3 | Tests positifs et negatifs obligatoires (CTL-GOV-01), CODEOWNERS sur `policies/`, revue croisee, metadonnees verifiees en CI | CTL-GOV-01 | T1562.001 Impair Defenses |
| M12 | Approbation de production | Repudiation | Un deploiement en production est effectue sans trace de qui l'a approuve | 2 | 4 | Environnement GitHub `production` avec relecteur obligatoire, journal d'approbation archive dans le lot de preuves signe | CTL-CI-01, CTL-GOV-02 | |
| M13 | Lot de preuves | Repudiation, Tampering | Les rapports de scan sont modifies apres coup pour masquer une non-conformite | 2 | 4 | Hachage SHA-256, signature cosign, bucket avec object lock, horodatage | CTL-GOV-02 | T1070 Indicator Removal |
| M14 | Floci et emulateur | Denial of service | Saturation de l'emulateur ou du runner (jobs en boucle) bloque les deploiements | 2 | 2 | `concurrency` avec annulation, delais d'expiration des jobs, ressources Docker limitees | CTL-CI-03 | T1499 Endpoint DoS |
| M15 | Vault | Spoofing | Un job se fait passer pour le pipeline pour obtenir un jeton Vault | 2 | 4 | Role JWT lie au depot, a la branche et a l'environnement (claims `sub`, `aud`), TTL court | CTL-SEC-01 | T1550 Use Alternate Authentication Material |
| M16 | Assistant IA (Ollama) | Information disclosure | Des secrets ou adresses internes sont envoyes au modele, ou le resume de l'IA influence une decision de securite | 2 | 2 | Modele local sans sortie reseau, redaction des champs sensibles avant appel, l'IA n'a aucun pouvoir de blocage ni d'approbation | CTL-SEC-01 | |
| M17 | Detection de derive | Denial of service | Desactivation de la fonction planifiee ou saturation des alertes pour masquer une derive | 2 | 3 | Alerte si la fonction ne s'execute pas (absence de metrique), regles d'alerte versionnees | CTL-DRF-01, CTL-LOG-02 | T1562.008 Disable Cloud Logs |

Echelles identiques a `governance/risques.yaml` (1 a 4). Dix-sept menaces identifiees, douze exigees.

## 3. Synthese par categorie

| Categorie | Menaces | Principales contre-mesures |
|---|---|---|
| Spoofing | M01, M15 | Authentification forte, OIDC avec claims verifies |
| Tampering | M02, M03, M07, M08, M09, M11, M13 | Revue obligatoire, CODEOWNERS, verrouillage et versionnage, signatures |
| Repudiation | M12, M13 | Approbation tracee, preuves signees et immuables |
| Information disclosure | M06, M07, M10, M16 | Aucun secret statique, Gitleaks, chiffrement, modele IA local |
| Denial of service | M14, M17 | Concurrence maitrisee, alerte sur absence de signal |
| Elevation of privilege | M04, M05 | Runner dedie, permissions minimales |

## 4. Menaces residuelles acceptees

- Compromission de GitHub lui-meme (service tiers) : hors perimetre, attenuee par l'archivage local des
  preuves.
- Compromission physique du poste hebergeant le laboratoire : hors perimetre academique.

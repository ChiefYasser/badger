# Chapitre 2 : Conception et architecture

Brouillon de travail (semaines 3 a 5, complete en semaine 6). Les figures renvoient a
`docs/architecture/`, les controles a `governance/controls.yaml`.

Ce chapitre decrit ce que BADGER doit faire (besoins), ce contre quoi il doit proteger (menaces et
risques), comment il est organise (architecture globale) et comment chaque composant est concu
(architecture detaillee). Les choix qui s'ecartent des habitudes sont justifies en fin de chapitre.

## 2.1 Analyse des besoins

### 2.1.1 Besoins fonctionnels

| Reference | Besoin | Source |
|---|---|---|
| BF1 | Decrire l'integralite de l'infrastructure hybride en code, en modules reutilisables, sans creation manuelle | Cahier des charges, section B |
| BF2 | Enchainer sept etapes de controle dans un ordre impose avant tout deploiement | Section C |
| BF3 | Exprimer au moins dix exigences de securite de l'entreprise sous forme de politiques testees | Section D |
| BF4 | Fournir des secrets sans jamais les ecrire dans le code ni dans la CI | Section E |
| BF5 | Superviser les deux sites, le pare-feu et le tunnel ; alerter en cas de derive | Section F |
| BF6 | Injecter cinq non-conformites et mesurer leur detection | Section G |
| BF7 | Relier chaque controle a une exigence normative et produire des preuves pour un auditeur | Contexte (loi 05-20, DNSSI), objectif GRC du binome |
| BF8 | Executer les taches planifiees et evenementielles sans serveur a gerer | Objectif serverless du binome |
| BF9 | Aider les developpeurs a comprendre et corriger les ecarts, sans decision automatique | Objectif IA du binome |

### 2.1.2 Besoins de securite

| Reference | Exigence | Controles |
|---|---|---|
| BS1 | Aucun port d'administration expose a Internet, aucune ressource publique non justifiee | CTL-NET-01, CTL-NET-02, CTL-NET-03 |
| BS2 | Chiffrement au repos et en transit entre les sites | CTL-CRY-01, CTL-NET-04 |
| BS3 | Journalisation complete, conservee au moins un an, centralisee | CTL-LOG-01, CTL-LOG-02 |
| BS4 | Moindre privilege des identites et des jetons de la chaine | CTL-IAM-01, CTL-CI-02 |
| BS5 | Aucun secret statique, identifiants a duree de vie limitee | CTL-SEC-01, CTL-SEC-02 |
| BS6 | Charges Kubernetes non privilegiees et images signees | CTL-K8S-01, CTL-K8S-02 |
| BS7 | Chaine CI/CD protegee : revue, approbation, runner isole | CTL-CI-01, CTL-CI-03 |
| BS8 | Systemes durcis selon un referentiel mesurable | CTL-HRD-01, CTL-HRD-02 |
| BS9 | Derive detectee en moins de quinze minutes | CTL-DRF-01 |
| BS10 | Preuves immuables et politiques testees | CTL-GOV-01, CTL-GOV-02 |

### 2.1.3 Contraintes

Budget nul (aucun service payant, aucune carte bancaire), un seul poste de laboratoire (16 Go de
memoire, 4 coeurs), six semaines, deux etudiants, debit reseau limite (environ 350 Ko/s). Ces
contraintes expliquent l'emulation du cloud, le cluster a un noeud, le modele de langage de petite
taille et la planification stricte des telechargements. Elles ont aussi une vertu : tout ce qui est
decrit ici est reproductible par n'importe quel etudiant sur un portable.

### 2.1.4 Acteurs

| Acteur | Role | Interaction avec la chaine |
|---|---|---|
| Developpeur (binome) | ecrit le code d'infrastructure et les politiques | pull request, lecture des commentaires du pipeline |
| Relecteur (autre membre) | revue croisee, approbation de production | revue GitHub, issue d'approbation |
| Exploitant | reagit aux alertes, descelle Vault | Grafana, Alertmanager, Vault |
| Auditeur | verifie la conformite | matrice des controles, lots de preuves, tableau de bord de conformite |
| Pipeline | identite technique | jeton OIDC vers Vault, jetons GitHub minimaux |

## 2.2 Modele de menaces

### 2.2.1 Methode

Le modele STRIDE est applique a la chaine CI/CD et au laboratoire, element par element : depot,
workflows, actions tierces, runner, jetons, secrets, etat Terraform, images, registre, politiques,
approbation, preuves, emulateur, Vault, assistant IA, detection de derive. Chaque menace recoit une
vraisemblance et un impact de 1 a 4, des contre-mesures, les controles qui les portent et la technique
ATT&CK correspondante. Le modele complet (17 menaces, 12 exigees) est dans
`docs/architecture/menaces-stride.md`.

### 2.2.2 Menaces identifiees

| # | Element | STRIDE | Menace | V | I | Controles |
|---|---|---|---|---|---|---|
| M01 | Depot GitHub | Spoofing | Code pousse en usurpant un membre du binome | 2 | 4 | CTL-CI-03 |
| M02 | Workflows | Tampering | Workflow modifie dans une PR pour exfiltrer des jetons ou sauter une etape | 3 | 4 | CTL-CI-01, CTL-CI-03 |
| M03 | Actions tierces | Tampering | Action GitHub compromise | 2 | 4 | CTL-CI-02 |
| M04 | Runner auto-heberge | Elevation | Job malveillant atteignant le laboratoire | 2 | 4 | CTL-CI-03 |
| M05 | GITHUB_TOKEN | Elevation | Permissions par defaut trop larges | 3 | 3 | CTL-CI-02 |
| M06 | Secrets du pipeline | Disclosure | Secret statique fuyant dans les journaux ou l'historique | 3 | 4 | CTL-SEC-01 |
| M07 | Etat Terraform | Disclosure | Lecture de l'etat par un tiers | 2 | 4 | CTL-CRY-01, CTL-NET-02 |
| M08 | Etat Terraform | Tampering | Corruption ou alteration de l'etat | 2 | 3 | CTL-DRF-01 |
| M09 | Images | Tampering | Image substituee ou non construite par le pipeline | 2 | 4 | CTL-K8S-02 |
| M10 | Registre | Disclosure | Image contenant des secrets | 2 | 3 | CTL-SEC-01, CTL-K8S-02 |
| M11 | Politiques | Tampering | Politique ou test affaibli | 3 | 3 | CTL-GOV-01 |
| M12 | Approbation | Repudiation | Deploiement sans trace de l'approbateur | 2 | 4 | CTL-CI-01, CTL-GOV-02 |
| M13 | Preuves | Repudiation, Tampering | Rapports modifies apres coup | 2 | 4 | CTL-GOV-02 |
| M14 | Emulateur, runner | Denial of service | Saturation bloquant les deploiements | 2 | 2 | CTL-CI-03 |
| M15 | Vault | Spoofing | Job usurpant le pipeline pour obtenir un jeton | 2 | 4 | CTL-SEC-01 |
| M16 | Assistant IA | Disclosure | Donnees sensibles envoyees au modele, decision influencee | 2 | 2 | CTL-SEC-01 |
| M17 | Detection de derive | Denial of service | Fonction desactivee ou alertes saturees | 2 | 3 | CTL-DRF-01, CTL-LOG-02 |

Les menaces structurantes pour la conception sont :

- M06 et M15 (fuite de secret, usurpation aupres de Vault) : elles imposent l'authentification OIDC
  liee au depot et aux environnements, et les identifiants dynamiques.
- M04 (job malveillant sur le runner) : elle impose la separation en deux runners, GitHub pour les
  etapes 1 a 4 et un runner dedie pour les etapes 5 a 7, dans une zone isolee.
- M09 (substitution d'image) : elle impose la signature sans cle et sa verification a l'admission.
- M11 et M13 (affaiblissement d'une politique, alteration des preuves) : elles imposent les tests
  obligatoires de chaque politique et le lot de preuves signe et verrouille.
- M17 (detection de derive reduite au silence) : elle impose une alerte sur l'absence de signal
  (`DriftDetectorSilent`), et non seulement sur la presence d'une derive.

Deux menaces residuelles sont acceptees : la compromission de GitHub lui-meme (service tiers, attenuee
par l'archivage local des preuves) et la compromission physique du poste de laboratoire.

### 2.2.3 Registre des risques

Le registre (`governance/risques.yaml`) deduit du modele de menaces onze risques, evalues selon
ISO/IEC 27005 avec une echelle de vraisemblance et d'impact de 1 a 4 (criticite = produit). Chaque
risque designe les controles qui le traitent, le scenario qui le valide et son proprietaire dans le
binome.

| Risque | Titre | Criticite initiale | Controles | Validation | Criticite residuelle |
|---|---|---|---|---|---|
| R01 | Exposition d'un port d'administration a Internet | 16 | CTL-NET-01, CTL-DRF-01, CTL-GOV-02 | S2 | 3 |
| R02 | Fuite d'un secret dans le depot | 12 | CTL-SEC-01, CTL-SEC-02, CTL-CI-02 | S1 | 2 |
| R03 | Derive de configuration non detectee | 12 | CTL-DRF-01, CTL-LOG-02, CTL-GOV-02 | S4 | 4 |
| R04 | Deploiement d'une image vulnerable | 9 | CTL-K8S-02, CTL-GOV-02 | S3 | 3 |
| R05 | Evasion de conteneur par pod privilegie | 8 | CTL-K8S-01 | S5 | 3 |
| R06 | Compromission du pipeline CI/CD | 8 | CTL-CI-01, CTL-CI-02, CTL-CI-03 | revue | 3 |
| R07 | Donnees au repos non chiffrees | 6 | CTL-CRY-01 | plan | 2 |
| R08 | Interception du trafic inter-sites | 8 | CTL-NET-04, CTL-LOG-02 | supervision | 3 |
| R09 | Systemes non durcis | 9 | CTL-HRD-01 | Lynis | 3 |
| R10 | Perte ou falsification des preuves | 6 | CTL-GOV-01, CTL-GOV-02 | S1 a S5 | 2 |
| R11 | Fuite de donnees vers l'assistant IA | 6 | CTL-SEC-01 | revue | 1 |

La criticite cumulee passe de 100 a 29 apres traitement. Les cinq scenarios du cahier des charges
correspondent exactement aux cinq risques les plus critiques (R01 a R05), ce qui justifie leur choix
comme tests d'acceptation.

## 2.3 Architecture globale

![Figure 2.1 : architecture globale de BADGER, zones de confiance Z0 a Z7 sur les trois bandes (site on-premise, pipeline, cloud emule)](../../architecture/badger-architecture.png)

L'architecture est organisee en huit zones de confiance (Z0 a Z7, `docs/architecture/zones-de-confiance.md`)
reparties sur trois bandes :

1. **Acteurs et chaine CI/CD.** Z0 regroupe ce qui n'est pas de confiance : le developpeur, GitHub en
   tant que service tiers et le client Internet. Z6 est la zone privilegiee et isolee du poste WSL2 :
   runner auto-heberge, Terraform, OPA, Ansible, scanners, emulateur Floci, modele Ollama.
2. **Les deux sites.** Le site on-premise (VMware) porte le coeur bancaire : pare-feu OPNsense,
   zone LAN Z4 (srv-app) et zone donnees Z5 (srv-db). Le site cloud porte le VPC emule
   (sous-reseau public Z1, sous-reseau prive Z2) et la VM k3s-cloud qui execute les charges
   applicatives, Kyverno, Vault et la supervision. Le tunnel WireGuard Z3 relie les deux sites.
3. **Gouvernance.** Z7 contient les preuves (bucket verrouille), le catalogue de controles, le
   registre des risques et les scenarios.

### 2.3.1 Zones de confiance

| Zone | Niveau | Composants | Exigences minimales |
|---|---|---|---|
| Z0 Internet simule | non fiable | VMnet8, trafic entrant | seuls 443/tcp vers l'ingress et 51820/udp entre passerelles |
| Z1 DMZ cloud | faible | sous-reseau public, ingress, groupes web | aucun port d'administration (CTL-NET-01), journaux de flux (CTL-LOG-01) |
| Z2 Cloud prive | moyen | sous-reseau prive, k3s-cloud, pods | aucune IP publique (CTL-NET-02), chiffrement (CTL-CRY-01), Kyverno, Vault |
| Z3 Tunnel | chiffre | WireGuard entre fw-onprem et gw-cloud | cles hors Git, supervision (CTL-NET-04) |
| Z4 LAN on-premise | eleve | srv-app | CIS Level 1 (CTL-HRD-01), SSH par cle depuis Z6 |
| Z5 Donnees | restreint | srv-db (PostgreSQL) | 5432/tcp depuis srv-app et pods autorises, identifiants dynamiques (CTL-SEC-02) |
| Z6 CI/CD | privilegie, isole | runner, Floci, Ollama, poste | runner dedie (CTL-CI-03), jetons minimaux (CTL-CI-02), OIDC vers Vault |
| Z7 Gouvernance | lecture seule | bucket de preuves verrouille, Grafana | preuves immuables et signees (CTL-GOV-02) |

### 2.3.2 Plan d'adressage

Tableau complet dans `docs/architecture/plan-adressage.md`. Resume :

| Reseau | CIDR | Zone | Support |
|---|---|---|---|
| WAN simule | 192.168.100.0/24 | Z0 | VMnet8 (NAT) |
| LAN on-premise | 10.10.10.0/24 | Z4 | VMnet2 |
| Donnees on-premise | 10.10.20.0/24 | Z5 | VMnet3 |
| VPC prod, VPC lab | 10.20.0.0/16, 10.21.0.0/16 | Z1, Z2 | Floci |
| Tunnel | 10.99.0.0/30 | Z3 | WireGuard |
| Pods et services k3s | 10.42.0.0/16, 10.43.0.0/16 | Z2 | k3s-cloud |

| Machine | Adresse | Role | Zone |
|---|---|---|---|
| fw-onprem | 192.168.100.10, 10.10.10.1, 10.10.20.1 | OPNsense, passerelle VPN du site on-premise | Z0, Z4, Z5 |
| srv-app | 10.10.10.20 | API interne, node_exporter, Alloy | Z4 |
| srv-db | 10.10.20.10 | PostgreSQL, cible du moteur `database` de Vault | Z5 |
| gw-cloud | 192.168.100.20, 10.20.2.1 | passerelle WireGuard et routeur du sous-reseau prive cloud | Z0, Z2, Z3 |
| k3s-cloud | 10.20.2.10 | cluster k3s : application, Kyverno, Vault, supervision | Z2 |

Deux environnements Terraform coexistent : `lab`, deploye automatiquement apres les politiques, et
`prod`, deploye seulement apres approbation. Ils partagent les memes modules et ne different que par
leurs variables (CIDR, etiquettes, retention).

### 2.3.3 Flux et segmentation

| Source | Destination | Port | Justification |
|---|---|---|---|
| Internet simule | k3s-cloud (ingress) | 443/tcp | application exposee en HTTPS uniquement |
| k3s-cloud (pods) | srv-db | 5432/tcp via tunnel | l'application cloud lit le coeur de donnees |
| srv-app | srv-db | 5432/tcp | API interne |
| hote (Z6) | toutes les VMs | 22/tcp | Ansible et runner, cles SSH uniquement |
| hote (Z6) | Floci | 4566/tcp | Terraform, Lambda, S3 |
| hote (Z6) | k3s-cloud | 6443/tcp | kubectl, Helm, Kyverno |
| k3s-cloud (Prometheus) | tous les noeuds, fw-onprem | 9100/tcp, 9586/tcp via tunnel | metriques |
| tous les noeuds | k3s-cloud (Loki) | 3100/tcp via tunnel | journaux |
| fw-onprem | gw-cloud | 51820/udp | tunnel WireGuard |

Les flux autorises sont implementes trois fois : dans les groupes de securite cloud (module
`security`), dans les regles OPNsense gerees par Ansible, et dans le pare-feu local `ufw` de chaque VM.
Tout autre flux est refuse et journalise. Toute regle OPNsense porte le prefixe `badger:`, ce qui rend
une regle manuelle identifiable par construction : c'est le principe de la detection de derive du
pare-feu.

## 2.4 Architecture detaillee

### 2.4.1 Infrastructure as Code

Figure 2.2 : arborescence `infra/terraform/` :

```text
infra/terraform/
├── modules/
│   ├── encryption/   cle KMS, politique de cle, rotation
│   ├── network/      VPC, sous-reseaux, routage, SG par defaut vide, journaux de flux
│   ├── security/     buckets logs et preuves, groupes de securite web / app / db
│   ├── compute/      instance applicative privee, IMDSv2, role IAM
│   ├── serverless/   trois fonctions Lambda, EventBridge, SNS, roles minimaux
│   └── vmware_vm/    VMs du laboratoire (ovftool, vmrun, cloud-init)
└── envs/
    ├── lab/          VPC 10.21.0.0/16, apply automatique, backend S3 badger-tfstate
    ├── prod/         VPC 10.20.0.0/16, apply apres approbation
    └── vmware/       cinq VMs du laboratoire
```

| Module | Ressources | Controles |
|---|---|---|
| `encryption` | cle KMS avec rotation et politique explicite | CTL-CRY-01 |
| `network` | VPC, sous-reseaux, routage, groupe par defaut vide, journaux de flux | CTL-NET-02, CTL-NET-03, CTL-LOG-01 |
| `security` | buckets journaux et preuves (chiffres, prives, verrouilles), groupes de securite par couche | CTL-NET-01, CTL-GOV-02 |
| `compute` | instance applicative privee, IMDSv2, volume chiffre, role IAM limite | CTL-HRD-02, CTL-IAM-01 |
| `serverless` | trois fonctions, EventBridge, SNS, roles minimaux | CTL-DRF-01, CTL-GOV-02 |
| `vmware_vm` | VMs du laboratoire depuis l'image cloud Ubuntu et cloud-init | BF1 |

Regles de conception des modules :

- chaque module expose des variables typees et validees, et des sorties utilisees par les autres
  modules (identifiant du VPC, ARN de la cle, nom du bucket de preuves) ;
- les valeurs sures sont les valeurs par defaut (chiffrement actif, IP publique desactivee,
  IMDSv2 obligatoire) : un environnement doit explicitement demander une exception ;
- les etiquettes obligatoires (`Project`, `Environment`, `Owner`, `DataClassification`, `ManagedBy`)
  sont appliquees par `default_tags` du fournisseur et verifiees par une politique ;
- les exceptions aux scanners sont ecrites dans le code (`checkov:skip`) avec leur justification, ce
  qui en fait des decisions de gouvernance tracees.

L'etat est distant (bucket versionne) et verrouille par fichier `.tflock`. Le module `vmware_vm`
assume une limite : il n'existe pas de fournisseur Terraform officiel pour VMware Workstation, les VMs
sont donc creees par `ovftool` et `vmrun` pilotes par `terraform_data`, avec une empreinte de
configuration qui force la recreation en cas de changement.

Ansible configure et durcit les systemes (`infra/ansible/`) :

| Role | Cibles | Contenu |
|---|---|---|
| `base` | toutes les VMs | utilisateur d'exploitation, cles SSH, sudo journalise, mises a jour de securite automatiques, chrony |
| `cis_level1` | toutes les VMs | CIS Ubuntu 24.04 Level 1 : SSH, sysctl, permissions, journaux, modules inutiles (33 taches) |
| `postgresql` | srv-db | base, compte `vault_admin` tourne par Vault, ecoute limitee |
| `app_server` | srv-app | API interne |
| `wireguard_peer` | fw-onprem, gw-cloud | tunnel et exporter |
| `k3s_server` | k3s-cloud | cluster a un noeud, Kyverno |
| `node_exporter`, `alloy` | toutes les VMs | metriques et journaux vers k3s-cloud |
| `opnsense_rules` | fw-onprem | regles de pare-feu par l'API, prefixe `badger:` |

Lynis mesure l'indice de durcissement avant et apres (`lynis.yml`, phase `avant` puis `apres`) ; la
cible du cahier des charges est un gain d'au moins 30 points.

### 2.4.2 Chaine CI/CD

![Figure 2.3 : pipeline en sept etapes, portes de securite et flux des preuves](../../architecture/badger-pipeline.png)

| Etape | Nom | Outils | Runner | Critere bloquant | Artefact |
|---|---|---|---|---|---|
| 1 | Syntaxe et style | `terraform fmt`, `validate`, tflint | GitHub | toute erreur | journal |
| 2 | Detection de secrets | Gitleaks sur l'historique complet | GitHub | tout secret | SARIF |
| 3 | Analyse statique IaC | Checkov, Trivy config | GitHub | severite haute ou critique non justifiee | SARIF |
| 4 | Image | build, Trivy image, Syft, cosign | GitHub | CVE critique corrigeable | SBOM, signature, attestation |
| 5 | Politiques | `opa test`, metadonnees, `kyverno test`, `terraform plan`, Conftest | badger-lab | tout `deny` | plan JSON, resultats OPA |
| 6 | Approbation | issue `manual-approval` | badger-lab | absence d'approbation | journal d'approbation |
| 7 | Deploiement et verification | `terraform apply`, tests post-deploiement, lot de preuves | badger-lab | tout test en echec | lot de preuves signe |

Les sept etapes sont reparties en deux workflows : `ci.yml` (etapes 1 a 5, sur pull request et sur
`main`) et `deploy.yml` (etapes 6 et 7, apres succes de `ci`). Un troisieme workflow, `drift.yml`,
s'execute toutes les dix minutes. Les etapes 1 a 4 n'ont besoin d'aucun acces au laboratoire et
tournent sur les runners GitHub ; les etapes 5 a 7 tournent sur le runner `badger-lab` en zone Z6.
Chaque job declare des permissions minimales (`contents: read` par defaut, `id-token: write` seulement
pour la signature et pour Vault) ; le plan de production approuve est applique tel quel, sans nouveau
plan, afin que ce qui a ete approuve soit exactement ce qui est deploye.

L'environnement `lab` est deploye automatiquement des que les politiques passent : il sert de
pre-production. L'environnement `prod` exige l'approbation de l'autre membre, tracee dans une issue
GitHub dont l'identite et l'horodatage rejoignent le lot de preuves.

### 2.4.3 Policy-as-Code

Onze politiques Rego (`policies/terraform/`, `policies/kubernetes/`) sont evaluees par Conftest sur
le plan Terraform en JSON et sur les manifestes Kubernetes :

| Politique | Controle | Exigence | CIS |
|---|---|---|---|
| `sg_no_admin_from_internet` | CTL-NET-01 | aucun 22, 3389, 5432 depuis 0.0.0.0/0 ou ::/0 | AWS 5.2, 5.3 |
| `ec2_no_public_ip` | CTL-NET-02 | aucune IP publique sur instances et sous-reseaux prives | AWS 5.6 |
| `default_sg_empty` | CTL-NET-03 | groupe par defaut sans regle | AWS 5.4 |
| `s3_no_public_access` | CTL-NET-02 | blocage d'acces public sur tout bucket | AWS 2.1.4 |
| `encryption_at_rest` | CTL-CRY-01 | volumes, buckets, journaux chiffres | AWS 2.1.1, 2.2.1 |
| `logging_enabled` | CTL-LOG-01 | journaux de flux VPC, retention des journaux, journalisation du bucket de preuves | AWS 3.7 |
| `iam_no_wildcard` | CTL-IAM-01 | aucune action ni ressource `*` dans les politiques IAM | AWS 1.16 |
| `mandatory_tags` | CTL-IAM-02 | cinq etiquettes obligatoires | Controls 1.1 |
| `imdsv2_required` | CTL-HRD-02 | IMDSv2 et supervision detaillee | AWS 5.6 |
| `evidence_immutable` | CTL-GOV-02 | bucket de preuves versionne et verrouille | Controls 8.x |
| `lambda_hardened` | CTL-IAM-01 | fonctions avec environnement supporte, variables chiffrees par KMS, tracage, journaux avec retention | Controls 16.x |
| `no_privileged` (Kubernetes) | CTL-K8S-01 | aucun conteneur privilegie ni espace de noms de l'hote | K8s 5.2.x |

Chaque politique porte un bloc de metadonnees (controle, severite, references ISO 27001, CIS, NIST),
un test positif et un test negatif ; un script de CI (`check-policy-metadata.py`) refuse toute
politique incomplete (CTL-GOV-01). Une bibliotheque commune (`lib/tfplan.rego`) fournit les fonctions
d'acces au plan (`resources`, `after`, `covers_port`, `internet_cidrs`) et resout les references entre
ressources a partir de la section `configuration` du plan, car les identifiants calcules sont inconnus
avant l'application.

A l'admission Kubernetes, trois politiques Kyverno en CEL completent la CI :

| Politique | Type | Controle | Effet |
|---|---|---|---|
| `disallow-privileged` | ValidatingPolicy | CTL-K8S-01 | refuse `privileged`, l'escalade de privileges, `hostPID`, `hostIPC`, `hostNetwork` |
| `require-pod-hardening` | ValidatingPolicy | CTL-K8S-01 | exige `runAsNonRoot`, systeme de fichiers en lecture seule, capacites retirees, limites de ressources, seccomp (espaces de noms opt-in) |
| `require-signed-images` | ImageValidatingPolicy | CTL-K8S-02 | exige une signature cosign emise par le workflow du depot |

La CI empeche le code non conforme d'etre fusionne ; l'admission empeche un objet non conforme d'etre
cree, meme par un `kubectl apply` direct. Les deux niveaux evaluent la meme exigence (S5 est detecte
par les deux).

### 2.4.4 Gestion des secrets

Vault s'execute dans k3s en serveur autonome. Trois flux sont concus :

1. **Pipeline (methode `jwt`).** Le workflow demande a GitHub un jeton OIDC, l'echange contre un jeton
   Vault de quinze minutes via le role `badger-pipeline`, qui n'accepte que les jetons dont la
   revendication `repository` est exactement le depot du projet et dont `environment` vaut `lab` ou
   `production`. Aucun secret n'est stocke dans GitHub.
2. **Application (methode `kubernetes`).** Le pod `badger-demo` porte les annotations de l'injecteur.
   L'agent Vault s'authentifie avec le compte de service du pod (role `badger-app`), obtient un
   identifiant PostgreSQL dynamique d'une heure (quatre au maximum) et l'ecrit dans
   `/vault/secrets/db.json`. Rien n'apparait dans les manifestes ni dans les variables d'environnement.
3. **Exploitation (politique `admin-ops`).** Rotation du compte `vault_admin` de PostgreSQL par Vault
   des la configuration, jeton d'exploitation de huit heures, jeton racine revoque apres
   l'initialisation, regenerable par `generate-root` avec trois parts de cle.

| Politique Vault | Sujet | Droits |
|---|---|---|
| `pipeline` | role JWT GitHub | lecture des secrets de deploiement, identifiants dynamiques |
| `badger-app` | compte de service du pod | identifiants dynamiques seulement |
| `admin-ops` | exploitant | rotation racine, audit, descellement documente |

Le journal d'audit Vault est envoye a Loki, ce qui rend chaque obtention d'identifiant tracable.

### 2.4.5 Supervision et detection de derive

| Source | Collecteur | Donnees |
|---|---|---|
| cinq VMs | node_exporter | processeur, memoire, disque, reseau |
| tunnel WireGuard | exporter WireGuard | dernier handshake, octets |
| OPNsense | syslog vers Alloy (UDP 1514) | regles declenchees, blocages |
| pods k3s | Alloy | journaux applicatifs, audit Vault |
| pipeline | Pushgateway | duree, resultat, violations par etape |
| drift-detector, workflow drift | Pushgateway | nombre d'ecarts, derniere execution |

Douze regles d'alerte sont versionnees et etiquetees par controle :

| Alerte | Controle | Condition |
|---|---|---|
| WireGuardHandshakeStale, WireGuardExporterDown | CTL-NET-04 | handshake trop ancien, exporter absent |
| NodeDown, NodeHighCpu, NodeDiskAlmostFull | CTL-LOG-02 | sante des noeuds |
| ConfigurationDriftDetected | CTL-DRF-01 | ecarts > 0 |
| DriftDetectorSilent | CTL-DRF-01 | aucune execution depuis 15 minutes (menace M17) |
| PipelineFailed, PolicyViolationsBlocked | CTL-GOV-01 | resultat du pipeline |
| VaultSealed, VaultDown | CTL-SEC-01 | disponibilite de Vault |
| ComplianceBelowTarget | CTL-GOV-02 | score de conformite sous la cible |

Cinq tableaux de bord Grafana sont generes par script (`monitoring/dashboards/generate.py`) : sante
des noeuds, tunnel VPN, pare-feu, pipeline, conformite.

La derive est detectee par deux mecanismes independants :

- la fonction `drift-detector` (toutes les dix minutes par EventBridge) lit l'etat Terraform dans S3,
  en extrait les attributs de securite attendus (regles des groupes de securite, acces public et
  chiffrement des buckets, IMDSv2 et IP publique des instances), observe les memes ressources par
  l'API, ecrit un rapport dans le bucket de preuves, pousse ses metriques et publie une alerte SNS en
  cas d'ecart ;
- le workflow `drift` (toutes les dix minutes) execute `terraform plan -detailed-exitcode` sur `lab`
  et `prod`, puis compare l'export de l'API OPNsense avec la reference versionnee : toute regle sans
  prefixe `badger:` est une regle manuelle.

Les deux poussent des metriques et publient une alerte, enrichie par la fonction `alert-enricher`.
Le delai maximal de detection est donc de dix minutes, sous la cible de quinze.

### 2.4.6 Gouvernance as code

Le catalogue de controles et le registre des risques sont des fichiers YAML versionnes, inspires du
vocabulaire OSCAL. Chaque controle est decrit ainsi :

```yaml
- id: CTL-NET-01
  titre: "Ports d'administration fermes a Internet"
  exigence: "Aucun groupe de securite ni regle de pare-feu n'autorise 22/tcp, 3389/tcp
    ou 5432/tcp depuis 0.0.0.0/0 ou ::/0."
  type: preventif
  mise_en_oeuvre:
    - "Politique Rego policies/terraform/sg_no_admin_from_internet.rego"
    - "Regles OPNsense gerees par Ansible (infra/ansible/roles/opnsense_rules)"
  preuve: "Resultat Conftest (JSON) dans le lot de preuves ; export config OPNsense"
  referentiels:
    iso27001_2022: ["A.8.20", "A.8.21", "A.8.22"]
    cis: ["CIS AWS Foundations v3.0 5.2", "CIS AWS Foundations v3.0 5.3"]
    nist_800_53: ["SC-7", "AC-17"]
    dnssi: ["Mesure 9 Securite des reseaux"]
    loi_05_20: ["Art. 7 mesures techniques de securite"]
  scenarios: ["S2"]
  statut: implemente
```

Un script (`generate-matrix.py`) genere la matrice de correspondance (ISO/IEC 27001:2022, CIS, NIST SP
800-53, DNSSI, loi 05-20), la vue par referentiel, l'inventaire des politiques et le registre des
risques avec sa cartographie avant et apres traitement. Un second script verifie que chaque politique
cite un controle existant et que chaque controle est couvert.

Chaque execution du pipeline produit un lot de preuves :

| Element du lot | Origine | Protection |
|---|---|---|
| rapports SARIF (Gitleaks, Checkov, Trivy) | etapes 2 a 4 | hachage SHA-256 dans `manifest.json` |
| SBOM SPDX et signature de l'image | etape 4 | signature cosign sans cle |
| plan Terraform et resultats Conftest | etape 5 | hachage |
| journal d'approbation | etape 6 | hachage |
| tests post-deploiement | etape 7 | hachage |
| manifeste | `evidence-bundle.sh` | signature cosign (`sign-blob`), bucket avec verrouillage d'objets 365 jours |

La fonction `evidence-collector`, declenchee par la notification S3 de chaque `manifest.json`, verifie
l'empreinte de chaque fichier et tient l'index des lots. Un tableau de bord Grafana restitue la
conformite (controles implementes, politiques testees, scenarios detectes).

### 2.4.7 Assistance par modele de langage

Le modele Qwen 2.5 (3 milliards de parametres) tourne localement avec Ollama. Il intervient a deux
endroits :

| Usage | Declencheur | Entree | Sortie | Garde-fous |
|---|---|---|---|---|
| Commentaire de pull request (`ai-triage.py`) | fin des etapes 3 a 5 | constats Checkov, Trivy, Conftest | explication en francais, correction suggeree par constat | redaction des IP et secrets, limite de constats, aucun blocage |
| Enrichissement des alertes (`alert-enricher`) | message SNS de derive | rapport de derive | classification (securite ou cosmetique), gravite, action | modele local, `decision_automatique: false` |

Le modele ne prend aucune decision : les politiques bloquent, l'humain approuve, l'IA explique. Ce
partage repond a la menace M16 et au risque R11.

## 2.5 Choix techniques justifies

Le tableau comparatif complet est au chapitre 1 (section 1.10). Les choix qui s'ecartent du reflexe
habituel sont justifies ici :

- **Floci plutot qu'un compte cloud reel.** Le guide autorise l'emulation ; les offres gratuites
  reelles sont limitees dans le temps et exposent a des couts ; l'emulateur est gratuit, sans compte,
  et reproduit les API et les comportements necessaires (Lambda dans de vrais conteneurs).
- **Kyverno en CEL plutot que Gatekeeper.** Meme langage d'expression que l'admission native de
  Kubernetes, verification de signature integree, empreinte memoire plus faible.
- **Deux detecteurs de derive.** Le `terraform plan` planifie repond a la lettre au cahier des
  charges ; la fonction serverless detecte les ecarts du cloud sans dependre du runner et illustre
  l'architecture evenementielle demandee.
- **Approbation par issue plutot que par environnement GitHub.** Les relecteurs d'environnement
  exigent GitHub Pro sur un depot prive ; l'issue laisse une trace equivalente (identite, horodatage,
  commentaire) archivee dans le lot de preuves.
- **IA locale.** Aucune donnee du laboratoire ne doit quitter le perimetre ; une API externe aurait
  contredit la logique de confidentialite du projet.
- **Gouvernance en YAML plutot qu'un outil GRC.** Un outil comme CISO Assistant aurait apporte une
  interface, mais aurait sorti la gouvernance du depot ; en YAML, la matrice est regeneree a chaque
  commit et relue comme du code.

## 2.6 Repartition du travail

| Semaine | Membre A (LAGRINI) | Membre B (NMAR) |
|---|---|---|
| 1 | depot, outillage, module reseau, catalogue de controles, CI etapes 1 a 3 | reseaux VMware, plan d'adressage, zones de confiance |
| 2 | modules securite et calcul, onze politiques Rego, etapes 4 et 5, runner | Ansible, CIS Level 1, Lynis, OPNsense |
| 3 | etapes 6 et 7, environnement prod, Kyverno, schemas, note de cadrage | VMs Terraform, WireGuard, k3s, PostgreSQL |
| 4 | Vault (OIDC, dynamique, injection), preuves signees | supervision des deux sites, exporters, alertes |
| 5 | serverless, assistance IA, scenarios, chapitre 3 | S4 et S5 en laboratoire complet, captures |
| 6 | bootstrap, rapport, soutenance | reproductibilite, mesures finales, relecture |

Chaque membre relit le travail de l'autre par pull request ; les fichiers sensibles (`.github/`,
`policies/`, `governance/`) exigent l'approbation du proprietaire designe dans `CODEOWNERS`.

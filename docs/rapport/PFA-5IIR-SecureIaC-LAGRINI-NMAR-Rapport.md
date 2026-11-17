# Projet de Fin d'Annee : BADGER, chaine DevSecOps Policy-as-Code pour une infrastructure hybride

**Ecole Marocaine des Sciences de l'Ingenieur, 5IIR, option Cybersecurite et Infrastructure Reseaux, 2026/2027**

Projet de Fin d'Annee, 5IIR, option Cybersecurite et Infrastructure Reseaux

Realise par : Mohamed Abdellah LAGRINI, Yasser NMAR

Encadrante academique : Pr. Hafssa NACIRI

Sujet : Conception et mise en oeuvre d'une chaine DevSecOps « Policy-as-Code » pour le deploiement securise et la supervision automatisee d'une infrastructure hybride (cloud public et on-premise), acronyme SecureIaC Pipeline

## Remerciements

Nous remercions Pr. Hafssa NACIRI pour son encadrement, la clarte du cahier des charges et ses exigences de rigueur tout au long des six semaines. Nous remercions egalement le corps enseignant de la filiere Cybersecurite et Infrastructure Reseaux de l'EMSI pour les enseignements qui ont rendu ce projet possible, ainsi que les communautes des projets libres utilises (Terraform, OPA, Kyverno, Vault, Prometheus, Floci), sans lesquels un laboratoire complet a cout nul n'aurait pas ete realisable.

## Resume

BADGER est une chaine DevSecOps « Policy-as-Code » concue pour une societe de services financiers exploitant un systeme d'information hybride. L'infrastructure est entierement decrite en Terraform et configuree par Ansible, puis soumise a un pipeline GitHub Actions en sept etapes : analyse de syntaxe, detection de secrets, analyse statique, construction et scan des images avec nomenclature logicielle et signature, evaluation de onze politiques Rego sur le plan Terraform, approbation manuelle et deploiement verifie. Les secrets sont fournis par HashiCorp Vault (authentification OIDC du pipeline, identifiants de base de donnees dynamiques, injection dans les pods). La supervision repose sur Prometheus, Loki et Grafana ; la derive de configuration est detectee en moins de quinze minutes par une fonction serverless et un plan Terraform planifie. Chaque controle technique est relie a ISO/IEC 27001:2022, aux CIS Benchmarks, a NIST SP 800-53, a la DNSSI et a la loi 05-20, et chaque execution produit un lot de preuves signe. Les cinq scenarios de non-conformite du cahier des charges ont ete detectes et bloques dans un laboratoire realise sans aucun service payant.

Mots-cles : DevSecOps, Policy-as-Code, Infrastructure as Code, HashiCorp Vault, detection de derive.

## Abstract

BADGER is a Policy-as-Code DevSecOps chain designed for a financial services company running a hybrid information system. The infrastructure is fully described in Terraform and configured with Ansible, then submitted to a seven-stage GitHub Actions pipeline: syntax analysis, secret detection, static analysis, image build and scan with software bill of materials and signature, evaluation of eleven Rego policies on the Terraform plan, manual approval and verified deployment. Secrets are provided by HashiCorp Vault (OIDC pipeline authentication, dynamic database credentials, pod injection). Monitoring relies on Prometheus, Loki and Grafana; configuration drift is detected within fifteen minutes by a serverless function and a scheduled Terraform plan. Every technical control maps to ISO/IEC 27001:2022, CIS Benchmarks, NIST SP 800-53, the Moroccan DNSSI and law 05-20, and every run produces a signed evidence bundle. The five non-compliance scenarios of the specification were detected and blocked in a lab built without any paid service.

Keywords: DevSecOps, Policy-as-Code, Infrastructure as Code, HashiCorp Vault, drift detection.

## Table des matieres

[[TOC]]

## Liste des figures, des tableaux et des abreviations

| Figure | Titre | Section |
|---|---|---|
| 2.1 | Architecture globale de BADGER, zones de confiance Z0 a Z7 | 2.3 |
| 2.2 | Arborescence des modules et environnements Terraform | 2.4.1 |
| 2.3 | Pipeline en sept etapes, portes de securite et flux des preuves | 2.4.2 |

Les tableaux sont numerotes implicitement par section ; les principaux sont le modele de menaces (2.2.2),
le registre des risques (2.2.3), le catalogue des politiques (2.4.3), les etapes du pipeline (2.4.2),
le protocole de test (3.2), les resultats des scenarios (3.3) et les indicateurs (3.4).

| Abreviation | Signification |
|---|---|
| CI/CD | Integration continue et deploiement continu |
| CIS | Center for Internet Security |
| CVE | Common Vulnerabilities and Exposures |
| DGSSI | Direction Generale de la Securite des Systemes d'Information |
| DNSSI | Directive Nationale de la Securite des Systemes d'Information |
| IaC | Infrastructure as Code |
| IMDS | Instance Metadata Service |
| OIDC | OpenID Connect |
| OPA | Open Policy Agent |
| OSCAL | Open Security Controls Assessment Language |
| PSA | Pod Security Admission |
| SBOM | Software Bill of Materials |
| SG | Security Group (groupe de securite) |
| STRIDE | Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege |
| TTL | Time To Live (duree de vie) |
| VPC | Virtual Private Cloud |


# Introduction generale

## Contexte

Une societe de services financiers de Casablanca exploite un systeme d'information hybride : le coeur
bancaire reste heberge dans son centre de donnees, tandis que les nouvelles applications client sont
deployees dans le cloud public. Pour accelerer les mises en production, l'equipe d'infrastructure a
adopte l'Infrastructure as Code : reseaux, machines et clusters sont decrits en Terraform et
configures par Ansible. Cette automatisation a un revers. Un audit interne a releve trois incidents
en six mois : un groupe de securite ouvrant le port SSH a tout Internet, une cle d'acces cloud
commitee en clair dans un depot, et une regle de pare-feu modifiee manuellement en production puis
oubliee. Aucun de ces ecarts n'avait ete detecte par un controle automatique. Par ailleurs, la loi
n° 05-20 relative a la cybersecurite et les directives de la DGSSI exigent de l'entreprise qu'elle
demontre la maitrise et la tracabilite de ses configurations.

## Problematique

Comment integrer la securite des l'ecriture du code d'infrastructure, bloquer automatiquement tout
deploiement non conforme, gerer les secrets sans jamais les exposer, puis detecter en continu la
derive de configuration et les anomalies d'une infrastructure hybride, de maniere reproductible et
auditable ?

## Objectifs mesurables

| Objectif | Indicateur | Cible |
|---|---|---|
| O1 Bloquer les configurations non conformes avant deploiement | scenarios detectes et bloques | 5 sur 5 |
| O2 Eliminer les secrets du code et de la chaine | secrets en clair dans l'historique Git | 0 |
| O3 Detecter la derive de configuration | delai de detection | moins de 15 minutes |
| O4 Formaliser les exigences de l'entreprise en politiques | politiques testees et documentees | 10 au minimum |
| O5 Durcir les systemes de maniere mesurable | amelioration du score CIS (Lynis) | au moins 30 points |
| O6 Rendre le deploiement reproductible | deploiement depuis un environnement vierge | une seule commande |
| O7 Demontrer la conformite a un auditeur | controles relies a ISO 27001, CIS, NIST, DNSSI et loi 05-20 ; preuves signees | matrice complete, lot de preuves par execution |

## Demarche

Le binome a conduit le projet en six semaines, selon une approche iterative : une fondation
(depot, outillage, emulateur, module reseau, catalogue de controles), puis l'ajout hebdomadaire d'une
couche (politiques et pipeline, deploiement et Kubernetes, secrets et supervision, serverless et
assistance IA, validation et rapport), chaque semaine etant livree par pull request relue par
l'autre membre. Le laboratoire tient sur un seul poste, sans aucun service payant : site on-premise
virtualise avec VMware, cloud emule avec Floci et un cluster k3s, chaine GitHub Actions avec un
runner isole. La solution porte le nom BADGER (Build, Automation, Detection, Governance, Evaluation,
Reporting).

## Plan du rapport

Le chapitre 1 presente l'etat de l'art : referentiels applicables, Infrastructure as Code,
Policy-as-Code, chaine d'approvisionnement logicielle, gestion des secrets, supervision, et
l'etude comparative qui fonde les choix. Le chapitre 2 expose la conception : besoins, modele de
menaces STRIDE, architecture globale et detaillee, plan d'adressage, justification des choix. Le
chapitre 3 decrit l'implementation de chaque composant, les difficultes rencontrees, le protocole de
test, les resultats des cinq scenarios et la mesure des indicateurs, puis une analyse critique des
limites. La conclusion repond a la problematique, dresse le bilan des objectifs et propose des
perspectives de passage en production.


# Chapitre 1 : Etat de l'art

Ce chapitre situe le projet dans son domaine. Il part de l'evolution du DevOps vers le DevSecOps,
presente les referentiels que la chaine doit satisfaire, puis examine, pour chaque brique technique
(infrastructure as code, emulation du cloud, Policy-as-Code, chaine d'approvisionnement logicielle,
secrets, derive, supervision, assistance par modele de langage), les solutions disponibles et les
criteres qui ont conduit a nos choix. Chaque section se termine par la consequence concrete pour BADGER.

## 1.1 Du DevOps au DevSecOps

### 1.1.1 Acceleration et deplacement du risque

Le DevOps a reduit le delai entre l'ecriture du code et sa mise en production en automatisant la
construction, les tests et le deploiement. Cette acceleration a deplace le risque : une erreur de
configuration se propage desormais en quelques minutes a toute une infrastructure, et une equipe de
securite qui intervient en fin de cycle ne peut plus suivre le rythme des livraisons. Le DevSecOps
repond en integrant les controles de securite dans la chaine elle-meme, le plus tot possible
(« shift left »), de maniere automatique et reproductible. Le NIST formalise cette approche dans le
Secure Software Development Framework [9], qui demande notamment de proteger la chaine de production
logicielle, de verifier les composants tiers et de detecter les vulnerabilites avant la livraison.

Trois principes structurent une chaine DevSecOps :

1. **Tout est du code.** L'infrastructure, la configuration, les politiques de securite et les
   regles d'alerte sont versionnees, relues et testees comme du logiciel.
2. **Chaque etape est une porte.** Un controle automatique bloque la progression quand une exigence
   n'est pas satisfaite ; l'humain intervient sur les decisions, pas sur les verifications.
3. **Chaque execution laisse une preuve.** Les rapports, les signatures et les approbations sont
   conserves de maniere immuable pour l'audit.

### 1.1.2 Les trois incidents du cahier des charges

Dans le contexte du sujet, l'infrastructure est elle-meme du logiciel : reseaux, machines et clusters
sont decrits en Terraform [13] et configures par Ansible. Les trois incidents de l'audit interne sont
des defauts classiques de l'Infrastructure as Code non controlee :

| Incident de l'audit | Classe de defaut | Moment ideal de detection | Reponse DevSecOps |
|---|---|---|---|
| Port SSH expose a Internet par un groupe de securite | Mauvaise configuration (CWE-16) | Au plan Terraform, avant la creation | Politique evaluee sur le plan, scanner IaC |
| Cle d'acces cloud commitee dans le depot | Fuite de secret (CWE-798) | Avant le commit, puis a chaque push | Detection de secrets, absence de secret statique |
| Regle de pare-feu modifiee a la main hors du code | Derive de configuration | En exploitation, en continu | Comparaison planifiee entre code et etat reel |

Chacun correspond a une famille de controles distincte : prevention sur le code, prevention sur les
secrets, detection en exploitation. C'est cette structure en trois familles qui organise le catalogue de
controles du projet.

### 1.1.3 Maturite et modeles de reference

Plusieurs modeles decrivent la maturite d'une chaine DevSecOps : le DevSecOps Maturity Model de
l'OWASP, les niveaux SLSA pour la chaine d'approvisionnement, et les pratiques du SSDF. Ils partagent
une meme progression : d'abord l'automatisation des controles de base (syntaxe, secrets, vulnerabilites
connues), puis les politiques propres a l'organisation, puis la preuve d'integrite (signatures,
attestations), enfin la mesure continue (derive, indicateurs). Le cahier des charges du projet suit
exactement cette progression avec ses sept etapes, ses politiques personnalisees, sa signature des
images et sa detection de derive.

## 1.2 Referentiels applicables

Le projet s'adresse a une societe de services financiers marocaine. Les exigences viennent donc de
trois niveaux : la reglementation nationale, les normes internationales de gestion de la securite et
les referentiels techniques verifiables.

### 1.2.1 Cadre national : loi 05-20 et DNSSI

La loi n° 05-20 relative a la cybersecurite [1] impose aux operateurs d'importance vitale et aux
entites assujetties des mesures de securite techniques et organisationnelles, ainsi que la capacite de
demontrer leur mise en oeuvre lors d'audits. L'article 7 exige la tracabilite des acces et des
operations ; l'article 15 prevoit les audits de securite. La Directive Nationale de la Securite des
Systemes d'Information [2], publiee par la DGSSI, decline ces exigences en mesures concretes : gestion
des biens (mesure 2), gestion des changements (mesure 4), controle d'acces (mesure 6), securite des
systemes (mesure 7), journalisation (mesure 8), securite des reseaux (mesure 9), cryptographie (mesure
10) et gestion des vulnerabilites (mesure 11). Le projet relie chaque controle technique a la mesure
DNSSI correspondante afin que la chaine produise directement les preuves attendues par un auditeur.

### 1.2.2 ISO/IEC 27001:2022 et ISO/IEC 27005:2022

L'Annexe A d'ISO/IEC 27001:2022 [3] regroupe 93 mesures en quatre themes. Les mesures technologiques
(theme 8) couvrent la configuration securisee (A.8.9), la journalisation (A.8.15), la surveillance
(A.8.16), la securite des reseaux (A.8.20 a A.8.22), la cryptographie (A.8.24), le developpement
securise (A.8.25 a A.8.29) et la gestion des changements (A.8.32). Les mesures organisationnelles
utiles au projet sont le controle d'acces (A.5.15), les informations d'authentification (A.5.17), la
protection des enregistrements (A.5.33) et la conformite aux politiques (A.5.36). ISO/IEC 27005:2022
[4] fournit la demarche d'appreciation des risques utilisee dans le registre des risques du projet,
completee par la logique de scenarios d'EBIOS Risk Manager [11] : sources de risque, objectifs vises,
scenarios strategiques puis operationnels.

### 1.2.3 CIS Benchmarks et CIS Controls

Les CIS Benchmarks donnent des recommandations de configuration verifiables pour AWS [5], Kubernetes
[6] et Ubuntu Linux [7]. Leur caractere technique et numerote en fait la cible naturelle des politiques
automatisees : chaque politique Rego du projet cite la recommandation CIS qu'elle met en oeuvre, et le
durcissement des systemes suit le profil Level 1 du benchmark Ubuntu 24.04, mesure par Lynis [31].
Les CIS Controls v8, plus generaux, couvrent les pratiques (inventaire 1.1, configuration securisee
4.1 et 4.2, journalisation 8.x, securite applicative 16.x). Le CIS Software Supply Chain Security Guide
complete l'ensemble pour la chaine CI/CD (protection des branches, jetons minimaux, signature des
artefacts).

### 1.2.4 NIST SP 800-53 et OSCAL

NIST SP 800-53 rev5 [8] constitue le catalogue de controles le plus detaille et sert de pivot de
correspondance entre referentiels : AC (controle d'acces), AU (audit), CM (gestion de configuration),
IA (identification), RA (evaluation des risques), SC (protection des communications), SI (integrite).
Le format OSCAL [10] propose une representation lisible par machine des catalogues, des profils et des
resultats d'evaluation. Le projet s'en inspire pour structurer son catalogue de controles en YAML et
generer automatiquement la matrice de correspondance, sans adopter l'ensemble de l'outillage OSCAL,
juge trop lourd pour un projet de six semaines.

### 1.2.5 MITRE ATT&CK

La matrice ATT&CK [33] decrit les techniques offensives observees. Le modele de menaces STRIDE de la
chaine CI/CD associe chaque menace a une technique ATT&CK (par exemple T1552 pour les identifiants dans
des fichiers, T1525 pour l'implantation d'images internes, T1562 pour l'affaiblissement des defenses),
ce qui permet de relier les contre-mesures du projet a des comportements d'attaquants documentes.

### 1.2.6 Articulation des referentiels dans le projet

| Referentiel | Role dans BADGER | Ou il apparait |
|---|---|---|
| Loi 05-20, DNSSI | Exigence legale et nationale, colonne de la matrice | `governance/controls.yaml`, matrice |
| ISO/IEC 27001:2022 | Mesures de l'Annexe A associees a chaque controle | metadonnees des politiques, matrice |
| ISO/IEC 27005, EBIOS RM | Methode du registre des risques | `governance/risques.yaml` |
| CIS Benchmarks | Exigence technique precise de chaque politique, durcissement des VMs | politiques Rego et Kyverno, role Ansible `cis_level1` |
| NIST SP 800-53 | Pivot de correspondance | matrice |
| NIST SSDF, CIS Supply Chain | Exigences sur la chaine CI/CD | etapes 2 et 4, controles CTL-CI-* |
| MITRE ATT&CK | Techniques associees aux menaces | `docs/architecture/menaces-stride.md` |

## 1.3 Infrastructure as Code et gestion de l'etat

### 1.3.1 Outils declaratifs

Terraform [13] et son fork communautaire OpenTofu decrivent l'infrastructure de maniere declarative et
calculent un plan avant toute modification. Ce plan, exportable en JSON, est le point d'ancrage ideal
pour l'evaluation de politiques : la non-conformite est detectee avant la creation de la ressource.
Pulumi propose la meme logique avec des langages generalistes ; CloudFormation est limite a AWS.

| Critere | Terraform | OpenTofu | Pulumi | CloudFormation |
|---|---|---|---|---|
| Licence | BSL 1.1 (gratuit) | MPL 2.0 | Apache 2.0 | proprietaire AWS |
| Multi-fournisseur | oui | oui | oui | non |
| Plan exportable en JSON | oui | oui | oui (preview) | change sets |
| Ecosysteme Policy-as-Code | OPA, Checkov, tflint, Sentinel | identique a Terraform | CrossGuard | Guard |
| Modules reutilisables | oui | oui | composants | modules imbriques |
| Choix du projet | retenu | alternative compatible | non | non |

### 1.3.2 Etat distant et verrouillage

L'etat Terraform contient la correspondance entre le code et les ressources reelles, ainsi que des
attributs parfois sensibles. Il doit etre distant (partage par le binome et par le pipeline), versionne
(retour arriere) et verrouille (deux executions simultanees corrompent l'etat). Depuis Terraform 1.10,
le verrouillage natif par fichier `.tflock` dans S3 [15] remplace la table DynamoDB historique, ce qui
simplifie l'architecture et supprime une ressource a securiser. Le cahier des charges impose ce
« remote state locke » ; l'emulateur retenu le supporte.

### 1.3.3 Configuration des systemes

Terraform cree les machines mais ne configure pas leur interieur. Ansible complete Terraform pour la
configuration interne des systemes, avec des roles idempotents executes par SSH sans agent. Les
alternatives (Puppet, Chef, Salt) exigent un agent ou un serveur central, inutiles pour cinq machines.

| Critere | Ansible | Puppet | Salt |
|---|---|---|---|
| Agent sur la cible | non (SSH) | oui | oui ou SSH |
| Langage | YAML | DSL Ruby | YAML |
| Roles communautaires CIS | nombreux | nombreux | peu |
| Adapte a cinq machines | oui | lourd | moyen |

**Consequence pour BADGER :** Terraform 1.17 avec etat S3 verrouille pour l'infrastructure, Ansible
pour la configuration et le durcissement, modules reutilises entre deux environnements.

## 1.4 Emulation du cloud

Les offres education des fournisseurs cloud sont limitees dans le temps et exposent a des couts. Les
emulateurs locaux reproduisent les API AWS sur le poste de travail. LocalStack a ferme son edition
communautaire gratuite en mars 2026 ; Floci [16], sous licence MIT, sans compte ni jeton, prend le relais
avec 128 services et une compatibilite Terraform validee. Il execute les fonctions Lambda dans de vrais
conteneurs Docker, ce qui permet de tester le code serverless tel qu'il sera deploye.

| Critere | Floci | LocalStack Community | AWS Free plan | Azure for Students |
|---|---|---|---|---|
| Cout | gratuit | edition gelee (mars 2026) | 100 USD de credits, 6 mois | 100 USD, 12 mois |
| Compte ou carte | aucun | compte et jeton | compte, parfois carte | compte scolaire |
| Lambda, EventBridge, S3 avec verrouillage | oui | partiel | oui | equivalents |
| Risque de cout residuel | nul | nul | existe apres credits | existe apres credits |
| Persistance entre redemarrages | oui (mode hybride) | payant | oui | oui |

L'emulation a des limites connues : pas de facturation ni de quotas, pas de machine virtuelle reelle
derriere une instance EC2, comportements de plateforme simplifies. Le projet l'utilise pour le plan de
controle (VPC, IAM, KMS, S3, Lambda, EventBridge, SNS) et conserve de vraies machines virtuelles pour
les charges reseau (pare-feu, tunnel, cluster k3s), ce que le cahier des charges autorise explicitement.

**Consequence pour BADGER :** Floci pour le « cloud public », VMware Workstation pour le site
on-premise et pour la VM k3s qui joue les charges applicatives du cloud.

## 1.5 Policy-as-Code

### 1.5.1 Principe

Le Policy-as-Code consiste a ecrire les exigences de securite sous une forme executable, versionnee et
testee, puis a les evaluer automatiquement sur les artefacts (plan Terraform, manifestes Kubernetes,
images) avant qu'ils n'atteignent la production. Une politique est un programme : elle a des tests, des
metadonnees et une revue par pull request. Par rapport a une checklist, elle est appliquee a chaque
execution, sans oubli ni interpretation.

### 1.5.2 Scanners a regles predefinies

Checkov [23], Trivy en mode configuration [24] et KICS detectent des centaines de mauvaises configurations
connues sans effort d'ecriture. Ils constituent la premiere ligne (etape 3 du pipeline) mais leurs
regles sont generiques et ne connaissent pas les exigences propres a l'entreprise (ports autorises,
etiquettes obligatoires, bucket de preuves verrouille). Ils produisent aussi des faux positifs qu'il faut
justifier un par un.

### 1.5.3 Politiques personnalisees : OPA/Rego, Conftest, Sentinel, Checkov custom

Open Policy Agent [17] evalue des politiques ecrites en Rego sur n'importe quel document JSON ; Conftest
[18] l'applique a des fichiers (plan Terraform, manifestes Kubernetes, Dockerfile) avec un format de
sortie adapte a la CI. Rego est un langage declaratif : une regle `deny` enumere les conditions d'une
violation et produit un message. Depuis OPA 1.0 (Rego v1), les mots-cles `if` et `contains` sont
obligatoires et le langage est plus strict, ce qui ameliore la lisibilite des politiques. Les regles
Checkov personnalisees (Python ou YAML) sont plus simples mais moins expressives et liees a un seul
outil. Sentinel (HashiCorp) est reserve aux offres commerciales.

| Critere | OPA / Conftest | Checkov custom | Kyverno | Gatekeeper |
|---|---|---|---|---|
| Langage | Rego | Python ou YAML | YAML et CEL | Rego |
| Cible | tout JSON (plan, manifestes) | IaC | admission Kubernetes | admission Kubernetes |
| Tests unitaires natifs | `opa test` | pytest | `kyverno test` | gator |
| Metadonnees normatives dans la politique | oui (annotations) | partiel | annotations | annotations |
| Empreinte sur le cluster | nulle (CI) | nulle | faible | moyenne |
| Choix du projet | retenu (CI) | non | retenu (admission) | non |

### 1.5.4 Controle d'admission Kubernetes

Une politique evaluee en CI ne protege pas contre un `kubectl apply` direct. Le controle d'admission
intercepte chaque objet soumis au serveur d'API et le refuse s'il viole une regle. Kubernetes fournit
nativement Pod Security Admission (profils baseline et restricted), suffisant pour les conteneurs
privilegies mais pas pour des exigences comme la signature des images. Kyverno [19] et Gatekeeper
ajoutent des politiques personnalisees. Kyverno a ete prefere a Gatekeeper pour l'admission : politiques
en YAML lisibles par toute l'equipe, verification native des signatures d'images (cosign), empreinte
memoire plus faible sur un portable. Depuis Kyverno 1.16, les politiques de type `ValidatingPolicy`
utilisent le langage CEL, le meme que les politiques d'admission natives de Kubernetes, ce qui rend
les regles portables.

**Consequence pour BADGER :** OPA/Conftest pour les onze politiques evaluees en CI sur le plan et les
manifestes, Kyverno en CEL pour trois politiques d'admission, Checkov et Trivy comme premiere ligne.

## 1.6 Securite de la chaine d'approvisionnement logicielle

Les attaques par la chaine d'approvisionnement (compromission d'une dependance, d'une action CI ou
d'une image) se sont multipliees. Le scan d'images (Trivy), la generation de SBOM au format SPDX
(Syft [25]) et la signature sans cle (cosign, Sigstore [26]) repondent aux exigences du SSDF et du CIS
Software Supply Chain Benchmark. La signature sans cle repose sur l'identite OIDC du workflow GitHub [21] :
aucune cle privee a proteger, et Kyverno peut exiger a l'admission qu'une image provienne bien du
pipeline du projet. Le cadre SLSA formalise ces niveaux :

| Niveau SLSA | Exigence | Mise en oeuvre dans BADGER |
|---|---|---|
| 1 | Processus de construction documente, provenance produite | workflow versionne, SBOM |
| 2 | Construction par un service, provenance signee | GitHub Actions, cosign sans cle |
| 3 | Construction isolee, provenance non falsifiable | runners GitHub isoles pour l'etape 4, verification Kyverno |

**Consequence pour BADGER :** etape 4 du pipeline (Trivy, Syft, cosign, attestation SBOM) et politique
Kyverno `require-signed-images`.

## 1.7 Gestion des secrets

Les secrets statiques dans la CI sont la cause de l'incident 2. Quatre approches existent :

| Approche | Principe | Limite |
|---|---|---|
| Secrets GitHub | variables chiffrees du depot | statiques, visibles de tout workflow autorise, pas de rotation |
| SOPS / age | secrets chiffres dans Git | cle de dechiffrement a distribuer, rotation manuelle |
| AWS Secrets Manager | service du fournisseur | lie a un fournisseur, cout |
| HashiCorp Vault | serveur de secrets avec authentification par identite et secrets dynamiques | composant a exploiter (descellement, sauvegarde) |

HashiCorp Vault [20] apporte trois mecanismes : l'authentification par jeton OIDC/JWT du fournisseur CI
(aucun secret initial), les secrets dynamiques (identifiants de base de donnees crees a la demande avec
une duree de vie courte) et l'injection dans les pods sans ecriture dans les manifestes (Vault Agent
Injector). Gitleaks [22] assure la detection en amont, sur le poste (pre-commit) et sur l'historique
complet en CI. Le cahier des charges impose Vault avec ces trois mecanismes et la rotation.

**Consequence pour BADGER :** Vault dans le cluster k3s, methode `jwt` pour GitHub, moteur `database`
pour PostgreSQL, injecteur pour les pods, Gitleaks en pre-commit et a l'etape 2.

## 1.8 Detection de derive et supervision

### 1.8.1 Derive de configuration

La derive est l'ecart entre l'infrastructure reelle et son code. Elle nait d'une modification manuelle
(incident 3), d'une automatisation concurrente ou d'une defaillance. Trois techniques coexistent :

| Technique | Couverture | Limite |
|---|---|---|
| `terraform plan -detailed-exitcode` planifie | toutes les ressources gerees | ne voit pas les ressources creees hors Terraform |
| Comparaison par API des attributs sensibles | rapide, sans Terraform | couverture choisie a la main |
| Export de configuration compare a une reference versionnee | equipements sans fournisseur Terraform (pare-feu) | depend du format d'export |

driftctl, longtemps reference, est archive depuis decembre 2025. Le projet combine les trois techniques :
un `terraform plan` planifie dans un workflow, une fonction serverless qui compare par API les attributs
de securite, et une comparaison de l'export OPNsense avec la version versionnee.

### 1.8.2 Supervision

La supervision repose sur Prometheus [29] (metriques), Loki [30] (journaux), Grafana (tableaux de bord)
et Alertmanager (alertes), standards de fait de l'observabilite open source. Les exporters (node,
WireGuard) exposent les metriques des machines et du tunnel ; Alloy collecte les journaux et le syslog du
pare-feu. Une regle d'alerte est elle-meme du code : versionnee, etiquetee par controle, testable.

**Consequence pour BADGER :** kube-prometheus-stack, Loki et Alloy dans k3s, douze regles d'alerte
reliees aux controles, deux detecteurs de derive independants.

## 1.9 Assistance par modele de langage

Les modeles de langage peuvent expliquer un resultat de scan, proposer une correction ou classer une
derive. Deux risques sont identifies dans la litterature et par les referentiels (NIST AI RMF) :
l'exfiltration de donnees vers un service externe et la confiance excessive dans une sortie non
deterministe. Les modeles ouverts de petite taille, executables sur un processeur, rendent possible un
usage local :

| Modele | Parametres | Memoire necessaire | Francais | Observation |
|---|---|---|---|---|
| Qwen 2.5 3B | 3 milliards | environ 2,5 Go | bon | retenu, latence 20 a 60 s par constat sur CPU |
| Llama 3.2 3B | 3 milliards | environ 2,5 Go | moyen | alternative |
| Mistral 7B | 7 milliards | environ 5 Go | bon | trop lourd avec le laboratoire en memoire |

Le projet y repond en executant un modele local avec Ollama [32] (aucune donnee ne quitte le
laboratoire) et en limitant l'IA a un role d'assistance : elle n'a aucun pouvoir de blocage ni
d'approbation, et les adresses IP comme les secrets sont retires avant tout appel. Une comparaison avec
un service heberge (latence, qualite, souverainete) est discutee au chapitre 3.

**Consequence pour BADGER :** Ollama avec Qwen 2.5 3B sur le poste, deux usages en lecture seule
(commentaire de pull request, enrichissement des alertes).

## 1.10 Synthese des choix

| Besoin | Choix | Alternatives etudiees |
|---|---|---|
| IaC | Terraform 1.17, Ansible | OpenTofu, Pulumi |
| Cloud | Floci + VM k3s | AWS Free plan, Azure for Students, LocalStack |
| CI/CD | GitHub Actions, runner auto-heberge | GitLab CI |
| Policy-as-Code | OPA/Conftest en CI, Kyverno a l'admission | Checkov custom, Gatekeeper |
| Chaine d'approvisionnement | Trivy, Syft, cosign | Grype, Notary |
| Secrets | Vault (OIDC, dynamique, injector) | Secrets GitHub, SOPS |
| Supervision | Prometheus, Loki, Grafana, Alertmanager | ELK, Zabbix |
| Derive | plan planifie + fonction serverless + comparaison OPNsense | driftctl (archive) |
| IA | Ollama local | API externes |
| Gouvernance | catalogue YAML inspire d'OSCAL, matrices generees | CISO Assistant (option) |

L'etat de l'art montre qu'aucun outil ne couvre seul les trois familles de defauts du cahier des
charges. La valeur du projet tient a l'assemblage : des outils libres, chacun a sa place dans un ordre
impose, relies par un catalogue de controles qui donne un sens normatif a chaque verification. Le
chapitre suivant decrit cette conception.


# Chapitre 2 : Conception et architecture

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

![Figure 2.1 : architecture globale de BADGER, zones de confiance Z0 a Z7 sur les trois bandes (site on-premise, pipeline, cloud emule)](../architecture/badger-architecture.png)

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

![Figure 2.3 : pipeline en sept etapes, portes de securite et flux des preuves](../architecture/badger-pipeline.png)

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


# Chapitre 3 : Implementation et tests

Ce chapitre rend compte de la realisation : le laboratoire et son outillage, la mise en oeuvre de chaque
composant avec les difficultes rencontrees, le protocole de test, les resultats des cinq scenarios, les
indicateurs mesures et une analyse critique. Tout ce qui est chiffre ici a ete execute sur le poste de
laboratoire ; les resultats sont versionnes dans `tests/resultats/` et repris dans les lots de preuves.

## 3.1 Mise en oeuvre des composants

### 3.1.1 Laboratoire et outillage

Le poste de laboratoire est un portable Windows 11 (16 Go, 4 coeurs) avec WSL2 Ubuntu 24.04, Docker
Desktop et VMware Workstation Pro. L'outillage est installe sans droits administrateur par
`scripts/setup/install-tools.sh`, avec des versions epinglees afin que le binome, le runner et le
pipeline utilisent exactement les memes binaires :

| Outil | Version | Role | Etape |
|---|---|---|---|
| Terraform | 1.17.2 | infrastructure as code, plan JSON | 1, 5, 7 |
| tflint | 0.66.0 | regles de style et d'erreurs Terraform | 1 |
| Gitleaks | 8.30.1 | detection de secrets | 2 |
| Checkov, Trivy | derniere, 0.76.2 | analyse statique IaC, scan d'images | 3, 4 |
| Syft, cosign | 1.57.1, 3.1.4 | SBOM, signature sans cle | 4 |
| OPA, Conftest | 1.22.4, 0.71.1 | politiques Rego, evaluation du plan | 5 |
| Kyverno CLI | 1.20.0 | tests des politiques d'admission | 5 |
| Helm, k3d, kubectl | 4.3.2, derniere | cluster de test et installation des charts | 5, 7 |
| Ansible, ansible-lint | core 2.19 | configuration et durcissement | 7 |
| Floci | 2.4.0 | emulateur AWS | tout |
| Ollama, Qwen 2.5 | 0.40, 3B | assistance IA | CI, alertes |

Difficulte : le debit reseau (environ 350 Ko/s) a impose un cache de fournisseurs Terraform partage
(`TF_PLUGIN_CACHE_DIR`) et une planification des telechargements d'images (chart Vault, Kyverno,
kube-prometheus-stack, image Qwen). Une seconde difficulte est la memoire : Floci, k3d, Vault, la
supervision et Ollama cohabitent dans 16 Go ; les profils de ressources des charts ont ete reduits et le
modele de langage est charge a la demande.

La commande `make bootstrap` (`scripts/setup/bootstrap.sh`) enchaine sur un poste vierge sept
etapes : outillage, emulateur et backend, tests des politiques, environnement `lab` (plan, politiques,
application, verification), cluster k3d avec Kyverno et l'application, invocation de la fonction de
derive, lot de preuves. Elle journalise chaque etape dans `tests/resultats/bootstrap-<horodatage>.log`
et repond a l'exigence de reproductibilite du cahier des charges.

### 3.1.2 Infrastructure as Code

L'environnement `lab` a ete applique sur Floci en trois increments : 13 ressources (reseau, semaine 1),
puis 31 (chiffrement, securite, calcul, semaine 2), puis 23 (serverless, semaine 5), soit 67
ressources. L'etat est dans `s3://badger-tfstate/lab/terraform.tfstate`, verrouille par `.tflock`.
Un second `terraform plan` immediatement apres l'application ne propose aucun changement
(idempotence).

| Module | Ressources creees | Exemples |
|---|---|---|
| `network` | 13 | VPC, deux sous-reseaux, table de routage, groupe par defaut vide, journal de flux, groupe de journaux |
| `encryption` | 2 | cle KMS, alias |
| `security` | 21 | deux buckets avec versionnage, chiffrement, blocage public, verrouillage d'objets, cycle de vie ; trois groupes de securite et leurs regles |
| `compute` | 8 | instance, role et profil IAM, politique |
| `serverless` | 23 | trois fonctions, trois roles, trois groupes de journaux, regle EventBridge, sujet SNS, abonnements, notification S3, permissions |

Difficultes et solutions :

- La cle KMS a ete deplacee du module `security` vers un module `encryption` dedie pour casser une
  dependance circulaire (le reseau chiffre ses journaux avec la cle) ; des blocs `moved` ont evite la
  recreation de la cle.
- Checkov signale des ecarts non pertinents pour un laboratoire (replication inter-regions des
  buckets, notifications d'evenements, lien inter-modules non suivi) : chaque exception est ecrite dans
  le bloc de ressource concerne (`checkov:skip` avec justification), car un commentaire place ailleurs
  n'est pas pris en compte.
- Les fonctions s'executent dans des conteneurs : depuis une fonction, `localhost:4566` ne designe pas
  l'emulateur. Une variable `functions_aws_endpoint` (`host.docker.internal:4566`) distincte du point
  d'acces du poste a ete ajoutee ; en production reelle elle reste vide et le SDK utilise l'API AWS
  native.
- L'emulateur perd son etat au redemarrage de Docker Desktop ; le mode de stockage hybride avec un
  volume persistant a ete active dans `infra/local/docker-compose.yml`.

Les tests post-deploiement (`pipeline/scripts/post-deploy-tests.sh`) interrogent l'API apres chaque
application et verifient que l'etat reel respecte les controles. Resultat sur `lab` (onze tests,
zero echec) :

| Test | Controle | Resultat |
|---|---|---|
| VPC present | CTL-NET-02 | OK |
| journaux de flux actifs (ALL) | CTL-LOG-01 | OK |
| aucune regle d'administration ouverte a Internet | CTL-NET-01 | OK |
| buckets journaux et preuves prives | CTL-NET-02 | OK |
| buckets chiffres par KMS | CTL-CRY-01 | OK |
| verrouillage d'objets actif sur les preuves | CTL-GOV-02 | OK |
| instance en IMDSv2 | CTL-HRD-02 | OK |
| aucune IP publique | CTL-NET-02 | OK |
| application de demonstration prete | CTL-K8S-02 | OK |

### 3.1.3 Pipeline

Les workflows `ci.yml`, `deploy.yml` et `drift.yml` sont decrits au chapitre 2. Sur le poste, le
runner `badger-lab` (version 2.338) est enregistre par un jeton ephemere et tourne dans WSL2 sous un
compte sans `sudo`. Extrait du job de l'etape 5 :

```yaml
policy-check:
  name: "5. Politiques OPA sur le plan Terraform (runner badger-lab)"
  runs-on: [self-hosted, badger-lab]
  needs: [iac-static-analysis]
  steps:
    - uses: actions/checkout@v4
    - name: tests unitaires des politiques (opa test)
      run: |
        opa check --strict policies/
        opa test policies/ -v | tail -3
    - name: metadonnees et couverture des politiques (CTL-GOV-01)
      run: python3 scripts/grc/check-policy-metadata.py
    - name: politiques Kubernetes (kyverno test, conftest sur les manifestes)
      run: |
        kyverno test policies/kubernetes/kyverno/tests
        conftest test --all-namespaces -p policies/kubernetes app/demo/k8s/*.yaml
    - name: terraform plan (lab) en JSON
      run: make plan ENV=lab
    - name: conftest (10+ politiques, echec bloquant)
      run: conftest test --all-namespaces -p policies/terraform infra/terraform/envs/lab/tfplan.json
```

L'etape 4 construit l'image de demonstration, la scanne (echec sur toute CVE critique corrigeable),
genere la SBOM SPDX, pousse l'image par digest sur GHCR, la signe avec cosign sans cle (identite OIDC
du workflow) et attache la SBOM en attestation. L'etape 6 cree une issue d'approbation et attend un
commentaire `approved` d'un membre autre que l'auteur du push (`exclude-workflow-initiator-as-approver`),
avec un delai maximal de 24 heures ; l'horodatage de l'approbation est joint au lot de preuves.
L'etape 7 applique le plan binaire approuve, execute les tests post-deploiement et construit le lot.

Difficulte : les relecteurs obligatoires d'environnement et la protection de branche exigent GitHub Pro
sur un depot prive ; les configurations correspondantes sont versionnees dans `scripts/github/` pour
etre appliquees des l'activation du GitHub Student Pack, et l'approbation par issue assure la trace en
attendant.

### 3.1.4 Politiques

| Mesure | Valeur |
|---|---|
| Politiques Rego (plan Terraform) | 10 |
| Politique Rego (manifestes Kubernetes) | 1 |
| Politiques Kyverno (admission, CEL) | 3 |
| Tests unitaires OPA | 51, tous passes |
| Tests Kyverno CLI | 6, tous passes |
| Evaluation du plan `lab` par Conftest | 31 verifications, 0 echec |
| Politiques sans metadonnees ou sans test | 0 (verifie en CI) |

Extrait de la politique `sg_no_admin_from_internet` (CTL-NET-01), qui traite a la fois les regles
d'entree declarees comme ressources separees et les regles en bloc de l'ancienne syntaxe :

```rego
package terraform.sg_no_admin_from_internet

import data.lib.tfplan
import rego.v1

admin_ports := {22, 3389, 5432}

deny contains msg if {
	some rc in tfplan.resources("aws_vpc_security_group_ingress_rule")
	rule := tfplan.after(rc)
	cidr := object.get(rule, "cidr_ipv4", object.get(rule, "cidr_ipv6", ""))
	cidr in tfplan.internet_cidrs
	some port in admin_ports
	tfplan.covers_port(rule.from_port, rule.to_port, rule.ip_protocol, port)
	msg := sprintf("[CTL-NET-01] %s ouvre le port %d a %s", [rc.address, port, cidr])
}
```

Son test negatif reproduit le scenario S2 avec un plan minimal et attend exactement une violation :

```rego
test_ssh_open_to_internet_is_denied if {
	plan := {"resource_changes": [{
		"address": "module.security.aws_vpc_security_group_ingress_rule.bad",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {
			"cidr_ipv4": "0.0.0.0/0", "from_port": 22, "to_port": 22,
			"ip_protocol": "tcp",
		}},
	}]}
	count(policy.deny) == 1 with input as plan
}
```

Difficultes et solutions :

- Les attributs calcules (identifiant d'un bucket cree dans le meme plan) sont inconnus au moment du
  plan. Les politiques qui rattachent une configuration a son bucket (`encryption_at_rest`,
  `s3_no_public_access`, `evidence_immutable`) ont ete reecrites pour lire les references dans la
  section `configuration` du plan, avec un test dedie.
- Rego v1 interdit de masquer `input` par une variable locale et `opa check --strict` refuse les
  arguments inutilises : les tests ont ete renommes et les fonctions de la bibliotheque nettoyees.
- Kyverno 1.20 n'accepte plus les anciennes `ClusterPolicy` dans son outil de test : les trois
  politiques ont ete migrees vers les types CEL (`ValidatingPolicy`, `ImageValidatingPolicy`), dont
  le schema v1 a impose des renommages (identifiants d'attestation sans tiret, champs retires).
- La politique de durcissement des pods bloquait l'installation de Vault et de la supervision, dont
  les charts ne respectent pas toutes les contraintes : son perimetre est limite aux espaces de noms
  etiquetes `badger.io/pod-hardening=enforce`, ce qui est documente comme une decision de gouvernance.

### 3.1.5 Secrets

Vault 1.20 (chart 0.31) est installe dans k3s par `infra/vault/setup.sh`, qui enchaine :

| Etape | Action | Controle |
|---|---|---|
| 1 | installation du chart (serveur autonome, injecteur, interface) | |
| 2 | `operator init` en cinq parts de cle, seuil trois, parts hors Git (`~/.badger/`, chiffrables avec `age`) | CTL-SEC-01 |
| 3 | descellement avec trois parts, journal d'audit vers un fichier collecte par Alloy | CTL-LOG-02 |
| 4 | politiques `pipeline`, `badger-app`, `admin-ops` | CTL-IAM-01 |
| 5 | methode `jwt` (OIDC GitHub) : role lie au depot et aux environnements `lab` et `production`, jeton de 15 minutes | CTL-SEC-01 |
| 6 | methode `kubernetes` : role `badger-app` lie au compte de service du pod | CTL-SEC-02 |
| 7 | moteur `kv` pour les secrets d'exploitation | |
| 8 | moteur `database` PostgreSQL : role dynamique, TTL 1 h, maximum 4 h, rotation du compte racine | CTL-SEC-02 |
| 9 | jeton d'exploitation de 8 h, revocation du jeton racine | CTL-IAM-01 |

Sur le poste, les etapes 1 a 7 et 9 ont ete executees et verifiees ; l'etape 8 attend la VM srv-db du
laboratoire complet (la connexion PostgreSQL est configuree des que la variable
`VAULT_DB_ADMIN_PASSWORD` est fournie, puis le mot de passe est immediatement tourne par Vault). Le
script `rotation-demo.sh` produit alors `tests/resultats/vault/rotation-<horodatage>.json`, qui
atteste la creation, le renouvellement et la revocation anticipee d'un identifiant, ainsi que la
rotation du compte racine.

L'application de demonstration porte les annotations de l'injecteur ; l'identifiant dynamique est
ecrit dans `/vault/secrets/db.json` et aucun secret n'apparait dans les manifestes, verifies par
Conftest. Difficultes : le pod Vault n'est pas encore en cours d'execution quand le script enchaine
(attente ajoutee), et la mise a jour du chart entrait en conflit avec les champs geres par
l'installation initiale (`--force-conflicts`).

### 3.1.6 Supervision

kube-prometheus-stack, Loki (binaire unique), Alloy et un Pushgateway sont installes par
`monitoring/install.sh` avec des valeurs versionnees. Douze regles d'alerte et cinq tableaux de bord
sont versionnes ; les tableaux sont generes par script afin de rester coherents avec les noms de
metriques. Les cibles hors cluster (VMs, pare-feu, tunnel) sont atteintes par le tunnel. Un
journaliseur d'alertes minimal (`alert-logger`) recoit les notifications d'Alertmanager et les ecrit
dans Loki, ce qui donne une trace de chaque alerte sans service de messagerie externe.

Les metriques du pipeline (`push-metrics.py`) sont poussees a la fin de chaque execution : duree,
resultat, nombre de violations par etape. Elles alimentent le tableau de bord du pipeline et la regle
`PolicyViolationsBlocked`.

Extrait de la regle de derive :

```yaml
- alert: ConfigurationDriftDetected
  expr: max by (environment, source) (badger_drift_resources) > 0
  labels: { severity: critical, controle: CTL-DRF-01 }
  annotations:
    summary: "Derive de configuration : {{ $value }} ressource(s) en ecart"
- alert: DriftDetectorSilent
  expr: (time() - max(badger_drift_last_run_timestamp)) > 900
  labels: { severity: warning, controle: CTL-DRF-01 }
```

La seconde regle repond a la menace M17 : un attaquant qui desactive la detection declenche une alerte
par l'absence meme de signal. L'installation complete sur la VM k3s-cloud, avec les exporters des
cinq machines et le syslog OPNsense, est a la charge du membre B dans le laboratoire complet.

### 3.1.7 Serverless et assistance IA

Trois fonctions Lambda (Python 3.12, 256 Mo) sont deployees par Terraform sur Floci, ou elles
s'executent dans de vrais conteneurs.

| Fonction | Declencheur | Traitement | Sortie |
|---|---|---|---|
| `drift-detector` | EventBridge toutes les 10 minutes | lit l'etat Terraform, extrait les attributs de securite attendus, observe les ressources par l'API | rapport S3, metriques, alerte SNS si ecart |
| `evidence-collector` | notification S3 sur chaque `manifest.json` | verifie l'empreinte SHA-256 de chaque fichier du lot | index des lots dans S3 |
| `alert-enricher` | message SNS | classification et explication par Ollama | fiche d'incident S3 |

Coeur de la fonction de derive : les attentes sont deduites de l'etat lui-meme, ce qui evite de
dupliquer la liste des ressources.

```python
def expected_from_state(state):
    expected = {"security_groups": {}, "buckets": {}, "instances": {}}
    for res in state.get("resources", []):
        for inst in res.get("instances", []):
            attrs = inst.get("attributes", {})
            if res["type"] == "aws_security_group":
                expected["security_groups"][attrs["id"]] = {
                    "name": attrs.get("name"), "admin_open": False}
            elif res["type"] == "aws_s3_bucket":
                expected["buckets"][attrs["bucket"]] = {
                    "public_blocked": True, "encrypted": True}
            elif res["type"] == "aws_instance":
                expected["instances"][attrs["id"]] = {
                    "imdsv2": True, "public_ip": False}
    return expected
```

La chaine complete a ete observee sur le scenario S4 : ecart signale par la fonction deux secondes
apres l'injection, alerte SNS, puis fiche d'incident ecrite par `alert-enricher` avec la
classification, la gravite et l'explication du modele local (`tests/resultats/incidents/`).
`evidence-collector` a verifie les neuf fichiers du lot de preuves depose par `evidence-bundle.sh` et
a mis a jour l'index des lots. Le modele Qwen 2.5 3B repond en 20 a 60 secondes par constat sur le
processeur du poste (61 s pour la fiche S4) ; cette latence est acceptable pour un commentaire de pull
request ou une fiche d'incident, pas pour une interaction en temps reel.

Extrait de la fiche d'incident S4 (enrichissement) :

```json
{"classification": "securite", "gravite": "critique",
 "explication": "Le port 22 est ouvert a Internet, ce qui peut permettre a des attaquants
  d'acceder a des systemes vulnerables. Il est crucial de fermer ce port.",
 "action": "Fermez le port 22 dans le groupe de securite AWS.",
 "latence_secondes": 60.7, "modele": "qwen2.5:3b", "decision_automatique": false}
```

Le commentaire de pull request (`ai-triage.py`) lit les rapports SARIF de Checkov et Trivy et les
resultats Conftest, retire les adresses IP et les secrets, limite le nombre de constats detailles,
associe chaque constat au controle du catalogue et demande au modele une explication et une
correction en francais. Le commentaire precise qu'il est produit par un modele local et qu'il n'a
aucune valeur de decision.

### 3.1.8 Gouvernance as code et preuves

Le catalogue compte 21 controles dans dix domaines, tous au statut « implemente », et le registre onze
risques. La matrice generee donne pour chaque controle ses correspondances (ISO/IEC 27001:2022, CIS,
NIST SP 800-53, DNSSI, loi 05-20), sa mise en oeuvre, sa preuve et ses scenarios ; la vue par
referentiel liste, pour chaque mesure normative, les controles qui la couvrent. Le script de
verification des politiques refuse en CI toute politique sans controle, sans references ou sans tests,
et tout controle sans mise en oeuvre.

Le lot de preuves construit sur le poste (`preuves-lab-20261116T020346Z-runlocal`) contient neuf
fichiers : le resultat des tests post-deploiement, les huit derniers resultats de scenarios et le
manifeste. Hors GitHub Actions la signature cosign est ignoree (pas d'identite OIDC) et seules les
empreintes sont produites ; dans le pipeline, le manifeste est signe sans cle. Le lot est archive dans
le bucket de preuves (versionne, verrouille 365 jours) et indexe par `evidence-collector` :

```json
{"lot": "preuves-lab-20261116T020346Z-runlocal", "environnement": "lab",
 "execution": "local", "commit": "18207c61...", "fichiers": 9, "integre": true,
 "verifie_le": "2026-11-16T02:03:54Z", "controle": "CTL-GOV-02"}
```

## 3.2 Protocole de test

Chaque scenario est un script de `tests/scenarios/` qui journalise trois horodatages (injection,
detection, correction) et le mecanisme de detection, puis ecrit un fichier JSON. Le rapport
`tests/resultats/scenarios/rapport.md` est genere a partir de ces fichiers et conserve la derniere
execution de chaque scenario. Les scenarios travaillent dans des clones ou fichiers temporaires afin
que l'historique du depot ne contienne jamais l'element non conforme.

| Scenario | Injection | Mecanisme attendu | Critere de reussite |
|---|---|---|---|
| S1 | cle d'acces factice commitee dans un clone temporaire | Gitleaks sur l'historique (etape 2) | code de retour non nul, cle identifiee |
| S2 | fichier Terraform ajoutant une regle 22/tcp depuis 0.0.0.0/0 a `lab` | Checkov (etape 3), politique `sg_no_admin_from_internet` (etape 5) | `deny` sur le plan, aucune ressource appliquee |
| S3 | image reconstruite avec PyYAML 5.1 (CVE-2020-1747, CVSS 9.8) | Trivy image (etape 4) | code de retour non nul sur CRITICAL corrigeable, image non poussee |
| S4 | port 22 ouvert a Internet par l'API, hors Terraform ; regle OPNsense sans prefixe | `drift-detector`, `opnsense-drift.py` | ecart signale, alerte publiee, delai < 15 min |
| S5 | pod `privileged` avec `hostPID` applique sur le cluster | Conftest (CI), Kyverno (admission) | admission refusee, pod inexistant |

Chaque scenario se termine par une correction automatique (suppression de l'element injecte) et par la
verification que l'etat est revenu a la normale. Le critere global du cahier des charges est « cinq
scenarios detectes et bloques ».

## 3.3 Resultats des scenarios

Synthese des executions sur le poste (`tests/resultats/scenarios/rapport.md`, annexe C) :

| Scenario | Mecanisme de detection | Delai injection, detection | Resultat sur le poste | Laboratoire complet |
|---|---|---|---|---|
| S1 cle factice commitee | Gitleaks (pre-commit, etape 2) | 3 s | detecte et bloque | identique |
| S2 port 22 ouvert a Internet | Checkov (etape 3), politique Rego (etape 5) | 453 s (plan Terraform compris) | detecte et bloque | identique |
| S3 image avec CVE critique (PyYAML 5.1, CVE-2020-1747) | Trivy (etape 4), 3 CVE critiques corrigeables | 30 s | detecte et bloque | identique |
| S4 regle de pare-feu manuelle | drift-detector (cloud), fiche d'incident en 61 s ; workflow drift (OPNsense, hors ligne) | 2 s | detecte et bloque | delai reel a mesurer (planification 10 min) |
| S5 pod privilegie | Kyverno (admission), Conftest (CI) | moins de 1 s | detecte et bloque sur k3d | a rejouer sur k3s-cloud |

Observations par scenario :

- **S1.** Gitleaks identifie la cle factice (prefixe `AKIA`) dans l'historique du clone temporaire ;
  la regle d'or du cahier des charges est appliquee : la cle est consideree comme compromise et doit
  etre revoquee chez le fournisseur meme si elle est retiree du depot.
- **S2.** Le message de la politique designe la ressource exacte
  (`aws_vpc_security_group_ingress_rule.s2_ssh_internet ouvre le port 22 a 0.0.0.0/0`) et le controle
  (CTL-NET-01). Le delai de 453 s est domine par le `terraform plan` sur l'emulateur ; l'evaluation
  Conftest elle-meme dure moins d'une seconde.
- **S3.** La premiere version du scenario reposait sur une image de base en fin de vie ; Trivy ne
  signalait rien car le pipeline ignore les CVE sans correctif. Le scenario a ete reecrit avec une
  dependance ancienne dont la CVE est corrigee, ce qui correspond au cas reel d'un developpeur qui
  epingle une vieille version. L'echec de la premiere version est conserve dans les resultats.
- **S4.** La fonction a signale l'ecart au premier appel apres l'injection, publie l'alerte SNS, et
  la fiche d'incident enrichie a ete ecrite 61 s plus tard. Le volet pare-feu a ete teste hors ligne
  (export OPNsense modifie) : `opnsense-drift.py` identifie la regle sans prefixe `badger:`. La mesure
  reelle en laboratoire complet (regle creee dans l'interface OPNsense, attente de l'alerte) reste a
  faire par le membre B.
- **S5.** Le pod n'a jamais existe : Kyverno refuse l'admission avec le message de la politique
  (`[CTL-K8S-01] Les conteneurs privilegies sont interdits`), et Conftest avait signale `privileged`
  et `hostPID` sur le manifeste avant meme le `kubectl apply`.

## 3.4 Indicateurs mesures

| Indicateur | Cible | Mesure |
|---|---|---|
| Scenarios detectes et bloques | 5 sur 5 | 5 sur 5 sur le poste (S4 volet pare-feu hors ligne) |
| Secrets en clair dans l'historique Git | 0 | 0 (Gitleaks sur l'historique complet a chaque execution) |
| Delai de detection d'une derive | < 15 min | planification toutes les 10 min, detection en 2 s a l'execution |
| Politiques testees et documentees | 10 | 14 (11 Rego, 3 Kyverno), 57 tests |
| Controles catalogues et implementes | | 21 sur 21, 11 risques, criticite cumulee de 100 a 29 |
| Ressources Terraform gerees | | 67 sur `lab`, etat distant verrouille |
| Tests post-deploiement | | 11 sur 11 |
| Amelioration du score CIS | +30 points | a mesurer en laboratoire (Lynis avant et apres) |
| Reproductibilite | une commande | `make bootstrap` (semaine 6) |
| Cout | 0 | 0, aucun compte cloud, aucune carte bancaire |

## 3.5 Analyse critique et limites

- **Emulation du cloud.** Floci reproduit les API mais pas la facturation, les quotas ni les
  comportements de plateforme (IMDS reel, AMI). L'identifiant d'AMI est parametre et ignore dans les
  changements ; le durcissement reel est fait par Ansible sur les VMs.
- **Tunnel sur un seul hote.** La cryptographie et la supervision sont reelles, la latence Internet et
  la traversee de NAT ne le sont pas.
- **Faux positifs.** Checkov a signale dix ecarts non pertinents pour le laboratoire (replication
  inter-regions, notifications S3, lien inter-modules non suivi) ; chacun est justifie par un
  commentaire `checkov:skip` dans le code, ce qui est en soi une decision de gouvernance tracee.
- **Approbation de production.** Le mecanisme par issue depend d'une action tierce ; les relecteurs
  natifs seront actives avec GitHub Pro (Student Pack).
- **Assistance IA.** Un modele de 3 milliards de parametres sur processeur produit des explications
  utiles mais parfois generiques, comme le montre la fiche S4 ; la latence (20 a 60 s par constat)
  impose une limite de constats par commentaire. Une comparaison avec un service heberge n'a pas ete
  retenue pour des raisons de confidentialite, elle est proposee en perspective.
- **Detection de derive.** Le detecteur cloud ne couvre que les attributs de securite choisis ; le
  `terraform plan` planifie couvre toutes les ressources gerees mais pas les ressources creees hors
  Terraform (couvertes partiellement par la comparaison OPNsense).
- **Scenario S3.** Il depend de la base de donnees de vulnerabilites du jour : une dependance choisie
  aujourd'hui peut ne plus porter de CVE critique corrigeable demain ; le scenario journalise la
  version de la base utilisee.
- **Laboratoire complet.** Les mesures qui exigent les VMs (score CIS, delai S4 reel, S5 sur
  k3s-cloud, journaux OPNsense) sont planifiees mais non encore realisees au moment de cette version ;
  elles sont listees dans `docs/suivi/actions-utilisateur.md`.

## 3.6 Bilan de la realisation par rapport au cahier des charges

| Exigence du guide | Etat | Preuve |
|---|---|---|
| Modules Terraform et etat distant verrouille | fait | `infra/terraform/`, bucket `badger-tfstate`, `.tflock` |
| Durcissement CIS Level 1 mesure par Lynis | roles faits, mesure en laboratoire | `infra/ansible/roles/cis_level1`, `lynis.yml` |
| Sept etapes dans l'ordre impose | fait | `ci.yml`, `deploy.yml`, figure 2.3 |
| Au moins dix politiques avec tests positifs et negatifs, reliees a CIS et ISO 27001 | fait, 14 | `policies/`, inventaire genere |
| Controleur d'admission Kubernetes | fait, Kyverno CEL | `policies/kubernetes/kyverno/` |
| Vault : OIDC, identifiants dynamiques, injection, rotation | fait, moteur base a connecter en laboratoire | `infra/vault/` |
| Prometheus, Loki, Grafana, Alertmanager | fait, installation sur k3s-cloud a faire | `monitoring/` |
| Derive detectee en moins de 15 minutes | fait, 10 minutes | `drift.yml`, `drift-detector` |
| Cinq scenarios injectes et mesures | fait sur le poste | `tests/resultats/scenarios/` |
| STRIDE, au moins douze menaces | fait, 17 | `docs/architecture/menaces-stride.md` |
| Matrice de controles | fait, generee | `governance/matrice-controles.md` |
| Comptes rendus hebdomadaires | fait | `docs/suivi/semaine-0N.md` |
| Aucun secret dans le depot, aucun force push | fait | Gitleaks, protection documentee |


# Conclusion generale et perspectives

## Reponse a la problematique

La securite est integree des l'ecriture du code par trois mecanismes complementaires : des politiques
personnalisees (OPA/Rego) evaluees sur le plan Terraform avant toute creation de ressource, des
scanners generiques (Checkov, Trivy, Gitleaks) qui couvrent les erreurs connues, et un controleur
d'admission (Kyverno) qui refuse a l'execution ce qui aurait echappe a la chaine. Tout deploiement non
conforme est bloque automatiquement : les cinq scenarios du cahier des charges ont ete detectes et
bloques, chacun par au moins un mecanisme, a l'exception du delai de derive en laboratoire complet
qui reste a mesurer par le membre B. Les secrets ne sont jamais exposes : le pipeline s'authentifie a
Vault par un jeton OIDC de quinze minutes, l'application recoit des identifiants de base de donnees
d'une heure, et aucun secret statique n'existe dans le code ni dans la CI. La derive est detectee en
continu par deux mecanismes independants planifies toutes les dix minutes. Enfin, la chaine est
reproductible (une commande depuis un poste vierge pour la partie emulee) et auditable : chaque
execution produit un lot de preuves hache, signe et verrouille, et chaque controle technique est relie
a une exigence ISO/IEC 27001:2022, CIS, NIST SP 800-53, DNSSI ou loi 05-20.

## Bilan des objectifs

| Objectif | Resultat | Etat |
|---|---|---|
| O1 Scenarios bloques | 5 sur 5 sur le poste ; S4 et S5 a rejouer en laboratoire complet | atteint sous reserve |
| O2 Secrets dans l'historique | 0 | atteint |
| O3 Delai de derive | planification 10 min, detection immediate a l'execution | atteint (mesure reelle a confirmer) |
| O4 Politiques | 11 Rego et 3 Kyverno, toutes testees | atteint et depasse |
| O5 Score CIS | a mesurer sur les VMs (Lynis avant et apres) | en cours |
| O6 Reproductibilite | `make bootstrap` pour la partie emulee ; VMs documentees | partiellement atteint |
| O7 Conformite demontrable | 21 controles, matrice generee, preuves signees | atteint |

## Apports personnels

Le binome a acquis une pratique complete de la chaine DevSecOps : ecriture de politiques Rego et CEL
testees, gestion de l'etat Terraform et des modules, authentification OIDC et secrets dynamiques avec
Vault, supervision par Prometheus et Loki, fonctions serverless evenementielles, et surtout la
traduction d'exigences normatives en controles verifiables par machine. Les difficultes rencontrees
(attributs inconnus au plan, schemas d'API qui evoluent, contraintes d'un poste unique) ont ete autant
d'occasions d'apprendre a diagnostiquer et a justifier des compromis.

## Perspectives

- **Passage en production.** Remplacer l'emulateur par un compte AWS reel avec le meme code (seuls
  les points d'acces changent), activer les relecteurs natifs de GitHub, deployer Vault en haute
  disponibilite avec descellement automatique par KMS, et confier la supervision a un cluster dedie.
- **Couverture des politiques.** Etendre le catalogue aux ressources de base de donnees managees et
  aux reseaux, et generer les tests de non-regression a partir des rapports de scan.
- **Assistance IA.** Comparer le modele local a un service heberge sur des criteres mesures (latence,
  pertinence, cout, confidentialite) et explorer la generation assistee de correctifs soumis en pull
  request, toujours sans decision automatique.
- **Gouvernance.** Exporter le catalogue au format OSCAL complet et alimenter une plateforme GRC
  (CISO Assistant) pour l'audit, et automatiser la revue periodique des risques.


# Bibliographie

Chaque reference en ligne mentionne sa date de consultation. Ce fichier alimente la bibliographie du
rapport final et les commentaires de citation dans le code.

[1] Royaume du Maroc, « Loi n° 05-20 relative a la cybersecurite », Bulletin officiel n° 6904, 2020.

[2] DGSSI, « Directive Nationale de la Securite des Systemes d'Information (DNSSI) », version 2, 2014. [En ligne]. Disponible : https://www.dgssi.gov.ma/fr/publications/directive-nationale-de-la-securite-des-systemes-dinformation-dnssi. Consulte le 16 novembre 2026.

[3] ISO/IEC, « ISO/IEC 27001:2022 Information security, cybersecurity and privacy protection, Information security management systems, Requirements », Geneve, 2022.

[4] ISO/IEC, « ISO/IEC 27005:2022 Guidance on managing information security risks », Geneve, 2022.

[5] Center for Internet Security, « CIS Amazon Web Services Foundations Benchmark v3.0.0 », 2024. [En ligne]. Disponible : https://www.cisecurity.org/benchmark/amazon_web_services. Consulte le 16 novembre 2026.

[6] Center for Internet Security, « CIS Kubernetes Benchmark v1.9.0 », 2024. [En ligne]. Disponible : https://www.cisecurity.org/benchmark/kubernetes. Consulte le 16 novembre 2026.

[7] Center for Internet Security, « CIS Ubuntu Linux 24.04 LTS Benchmark v1.0.0 », 2024. [En ligne]. Disponible : https://www.cisecurity.org/benchmark/ubuntu_linux. Consulte le 16 novembre 2026.

[8] NIST, « Security and Privacy Controls for Information Systems and Organizations », SP 800-53 Rev. 5, 2020. doi : 10.6028/NIST.SP.800-53r5.

[9] NIST, « Secure Software Development Framework (SSDF) Version 1.1 », SP 800-218, 2022. doi : 10.6028/NIST.SP.800-218.

[10] NIST, « Open Security Controls Assessment Language (OSCAL) », 2024. [En ligne]. Disponible : https://pages.nist.gov/OSCAL/. Consulte le 16 novembre 2026.

[11] ANSSI, « EBIOS Risk Manager, la methode », 2018. [En ligne]. Disponible : https://cyber.gouv.fr/la-methode-ebios-risk-manager. Consulte le 16 novembre 2026.

[12] A. Shostack, Threat Modeling: Designing for Security. Indianapolis, IN, USA : Wiley, 2014.

[13] HashiCorp, « Terraform Documentation », 2026. [En ligne]. Disponible : https://developer.hashicorp.com/terraform/docs. Consulte le 16 novembre 2026.

[14] HashiCorp, « Terraform AWS Provider: Custom Service Endpoints », 2026. [En ligne]. Disponible : https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/custom-service-endpoints. Consulte le 16 novembre 2026.

[15] HashiCorp, « S3 backend: state locking », 2026. [En ligne]. Disponible : https://developer.hashicorp.com/terraform/language/backend/s3. Consulte le 16 novembre 2026.

[16] Floci, « floci: Fast, Free AWS Emulator », 2026. [En ligne]. Disponible : https://floci.io/aws/. Consulte le 15 novembre 2026.

[17] Open Policy Agent, « Policy Language (Rego) », 2026. [En ligne]. Disponible : https://www.openpolicyagent.org/docs/latest/policy-language/. Consulte le 16 novembre 2026.

[18] Open Policy Agent, « Conftest », 2026. [En ligne]. Disponible : https://www.conftest.dev/. Consulte le 16 novembre 2026.

[19] Kyverno, « Kyverno Documentation », 2026. [En ligne]. Disponible : https://kyverno.io/docs/. Consulte le 16 novembre 2026.

[20] HashiCorp, « Vault Documentation: JWT/OIDC auth method », 2026. [En ligne]. Disponible : https://developer.hashicorp.com/vault/docs/auth/jwt. Consulte le 16 novembre 2026.

[21] GitHub, « About security hardening with OpenID Connect », 2026. [En ligne]. Disponible : https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect. Consulte le 16 novembre 2026.

[22] Gitleaks, « Gitleaks », 2026. [En ligne]. Disponible : https://github.com/gitleaks/gitleaks. Consulte le 16 novembre 2026.

[23] Bridgecrew / Prisma Cloud, « Checkov Documentation », 2026. [En ligne]. Disponible : https://www.checkov.io/1.Welcome/Quick%20Start.html. Consulte le 16 novembre 2026.

[24] Aqua Security, « Trivy Documentation », 2026. [En ligne]. Disponible : https://aquasecurity.github.io/trivy/. Consulte le 16 novembre 2026.

[25] Anchore, « Syft: SBOM generation », 2026. [En ligne]. Disponible : https://github.com/anchore/syft. Consulte le 16 novembre 2026.

[26] Sigstore, « Cosign: keyless signing », 2026. [En ligne]. Disponible : https://docs.sigstore.dev/cosign/signing/overview/. Consulte le 16 novembre 2026.

[27] OPNsense, « OPNsense Documentation », 2026. [En ligne]. Disponible : https://docs.opnsense.org/. Consulte le 16 novembre 2026.

[28] J. A. Donenfeld, « WireGuard: Next Generation Kernel Network Tunnel », in Proc. NDSS, 2017. doi : 10.14722/ndss.2017.23160.

[29] Prometheus Authors, « Prometheus Documentation », 2026. [En ligne]. Disponible : https://prometheus.io/docs/. Consulte le 16 novembre 2026.

[30] Grafana Labs, « Loki Documentation », 2026. [En ligne]. Disponible : https://grafana.com/docs/loki/latest/. Consulte le 16 novembre 2026.

[31] CISOfy, « Lynis: security auditing tool », 2026. [En ligne]. Disponible : https://cisofy.com/lynis/. Consulte le 16 novembre 2026.

[32] Ollama, « Ollama Documentation », 2026. [En ligne]. Disponible : https://github.com/ollama/ollama/tree/main/docs. Consulte le 16 novembre 2026.

[33] MITRE, « ATT&CK Matrix for Enterprise, Containers and Cloud », 2026. [En ligne]. Disponible : https://attack.mitre.org/. Consulte le 16 novembre 2026.


# Annexes

## Annexe A : matrice de correspondance des controles


#### 1. Controles et referentiels

| Controle | Titre | Type | ISO/IEC 27001:2022 Annexe A | CIS Benchmarks / Controls | NIST SP 800-53 rev5 | DNSSI (DGSSI) | Loi n° 05-20 | Scenarios | Statut |
|---|---|---|---|---|---|---|---|---|---|
| CTL-NET-01 | Ports d'administration fermes a Internet | preventif | A.8.20<br>A.8.21<br>A.8.22 | CIS AWS Foundations v3.0 5.2<br>CIS AWS Foundations v3.0 5.3 | SC-7<br>AC-17 | Mesure 9 Securite des reseaux | Art. 7 mesures techniques de securite | S2 | implemente |
| CTL-NET-02 | Absence d'exposition publique non justifiee | preventif | A.8.20<br>A.5.14 | CIS AWS Foundations v3.0 2.1.4<br>CIS AWS Foundations v3.0 5.6 | AC-3<br>SC-7 | Mesure 9 Securite des reseaux | - | - | implemente |
| CTL-NET-03 | Groupe de securite par defaut sans regle | preventif | A.8.20 | CIS AWS Foundations v3.0 5.4 | SC-7(5) | - | - | - | implemente |
| CTL-NET-04 | Tunnel inter-sites chiffre et supervise | preventif | A.8.24<br>A.8.21 | CIS Controls v8 12.6 | SC-8<br>SC-12 | Mesure 10 Cryptographie | Art. 7 | - | implemente |
| CTL-CRY-01 | Chiffrement au repos obligatoire | preventif | A.8.24 | CIS AWS Foundations v3.0 2.1.1<br>CIS AWS Foundations v3.0 2.2.1 | SC-28<br>SC-13 | Mesure 10 Cryptographie | - | - | implemente |
| CTL-LOG-01 | Journalisation activee sur les ressources reseau et stockage | detectif | A.8.15<br>A.8.16 | CIS AWS Foundations v3.0 3.7 | AU-2<br>AU-12 | Mesure 8 Journalisation | Art. 7 tracabilite | - | implemente |
| CTL-LOG-02 | Collecte centralisee des metriques et des journaux | detectif | A.8.16 | CIS Controls v8 8.2<br>CIS Controls v8 8.9 | SI-4<br>AU-6 | Mesure 8 Journalisation | - | S4 | implemente |
| CTL-IAM-01 | Moindre privilege des roles IAM | preventif | A.5.15<br>A.8.2<br>A.8.3 | CIS AWS Foundations v3.0 1.16 | AC-6<br>AC-6(1) | Mesure 6 Controle d'acces | - | - | implemente |
| CTL-IAM-02 | Etiquetage obligatoire des ressources | preventif | A.5.9<br>A.5.12 | CIS Controls v8 1.1 | CM-8 | Mesure 2 Gestion des biens | - | - | implemente |
| CTL-SEC-01 | Aucun secret statique dans le code ni dans la CI | preventif | A.8.4<br>A.5.17<br>A.8.28 | CIS Controls v8 16.1<br>CIS Controls v8 16.12 | IA-5<br>SA-11 | Mesure 6 Controle d'acces | Art. 7 | S1 | implemente |
| CTL-SEC-02 | Identifiants de base de donnees dynamiques et a duree limitee | preventif | A.5.17<br>A.8.5 | CIS Controls v8 5.2 | IA-5(1)<br>AC-2(3) | Mesure 6 Controle d'acces | - | - | implemente |
| CTL-K8S-01 | Interdiction des conteneurs privilegies | preventif | A.8.9<br>A.8.2 | CIS Kubernetes Benchmark v1.9 5.2.1<br>CIS Kubernetes Benchmark v1.9 5.2.2 | CM-7<br>AC-6 | - | - | S5 | implemente |
| CTL-K8S-02 | Images de conteneurs scannees et sans vulnerabilite critique | preventif | A.8.8<br>A.8.29 | CIS Controls v8 16.4<br>CIS Controls v8 7.1 | RA-5<br>SA-10 | Mesure 11 Gestion des vulnerabilites | - | S3 | implemente |
| CTL-CI-01 | Approbation manuelle avant production | preventif | A.8.32<br>A.8.31 | CIS Controls v8 4.1 | CM-3<br>CM-5 | Mesure 4 Gestion des changements | - | - | implemente |
| CTL-CI-02 | Jetons a privileges minimaux | preventif | A.5.15<br>A.8.2 | CIS Software Supply Chain 1.3 | AC-6 | - | - | - | implemente |
| CTL-CI-03 | Runner isole et branche principale protegee | preventif | A.8.31<br>A.8.32 | CIS Software Supply Chain 1.1<br>CIS Software Supply Chain 2.x | CM-5<br>SA-15 | - | - | - | implemente |
| CTL-HRD-01 | Durcissement CIS Level 1 des systemes Linux | preventif | A.8.9 | CIS Ubuntu Linux 24.04 Benchmark Level 1 | CM-6<br>CM-7 | Mesure 7 Securite des systemes | - | - | implemente |
| CTL-HRD-02 | Instances cloud durcies : IMDSv2, volumes chiffres, supervision detaillee | preventif | A.8.9<br>A.5.17 | CIS AWS Foundations v3.0 5.6 | CM-6<br>IA-5 | Mesure 7 Securite des systemes | - | - | implemente |
| CTL-GOV-01 | Chaque politique est testee et reliee a une exigence | detectif | A.5.36<br>A.8.29 | CIS Controls v8 16.x | CA-2<br>SA-11 | - | - | - | implemente |
| CTL-GOV-02 | Preuves horodatees, immuables et signees | detectif | A.5.33<br>A.8.15 | CIS Controls v8 8.x | AU-9<br>AU-10 | Mesure 8 Journalisation | Art. 7 tracabilite<br>Art. 15 audits | S1<br>S2<br>S3<br>S4<br>S5 | implemente |
| CTL-DRF-01 | Detection de derive en moins de 15 minutes | detectif | A.8.9<br>A.8.16 | CIS Controls v8 4.2 | CM-3(7)<br>SI-7 | Mesure 4 Gestion des changements | Art. 7 | S4 | implemente |

#### 2. Mise en oeuvre et preuves

| Controle | Exigence verifiable | Mise en oeuvre | Preuve |
|---|---|---|---|
| CTL-NET-01 | Aucun groupe de securite ni regle de pare-feu n'autorise 22/tcp, 3389/tcp ou 5432/tcp depuis 0.0.0.0/0 ou ::/0. | Politique Rego policies/terraform/sg_no_admin_from_internet.rego<br>Regles OPNsense gerees par Ansible (infra/ansible/roles/opnsense_rules) | Resultat Conftest (JSON) dans le lot de preuves ; export config OPNsense |
| CTL-NET-02 | Aucune ressource de donnees (bucket, base, instance privee) n'est accessible publiquement ; les sous-reseaux prives n'attribuent pas d'IP publique. | Module Terraform network (map_public_ip_on_launch = false)<br>Politique Rego policies/terraform/s3_no_public_access.rego<br>Politique Rego policies/terraform/ec2_no_public_ip.rego | Plan Terraform et resultat Conftest |
| CTL-NET-03 | Le groupe de securite par defaut de chaque VPC n'autorise aucun flux. | Module Terraform network (aws_default_security_group sans regle)<br>Politique Rego policies/terraform/default_sg_empty.rego | Plan Terraform et resultat Conftest |
| CTL-NET-04 | Tout flux entre le site on-premise et le site cloud transite par WireGuard ; l'etat du tunnel est supervise avec alerte en cas de coupure. | Configuration WireGuard infra/network/wireguard (cles hors Git)<br>Tableau de bord Grafana vpn-status, alerte WireGuardHandshakeStale | Export de configuration, capture Grafana, regle d'alerte versionnee |
| CTL-CRY-01 | Tous les volumes EBS, buckets S3 et groupes de journaux sont chiffres (KMS ou AES-256). | Politique Rego policies/terraform/encryption_at_rest.rego<br>Module Terraform security (cle KMS, buckets chiffres) | Resultat Conftest, rapport Checkov |
| CTL-LOG-01 | Les journaux de flux VPC et les journaux d'acces S3 sont actives, avec une retention d'au moins 30 jours. | Module Terraform network (aws_flow_log, retention 90 jours)<br>Politique Rego policies/terraform/logging_enabled.rego | Plan Terraform, resultat Conftest |
| CTL-LOG-02 | Les deux sites, le pare-feu et le VPN envoient metriques (Prometheus) et journaux (Loki) a la plateforme de supervision. | Stack monitoring/ (kube-prometheus-stack, Loki, Alloy)<br>Roles Ansible node_exporter et alloy | Captures Grafana, cibles Prometheus a l'etat UP |
| CTL-IAM-01 | Aucune politique IAM n'accorde Action:* sur Resource:* ; les roles du pipeline et des fonctions sont limites a leurs ressources. | Politique Rego policies/terraform/iam_no_wildcard.rego<br>Roles IAM des modules compute et serverless | Resultat Conftest |
| CTL-IAM-02 | Toute ressource porte les etiquettes Project, Environment, Owner, DataClassification, ManagedBy. | default_tags du fournisseur Terraform<br>Politique Rego policies/terraform/mandatory_tags.rego | Resultat Conftest |
| CTL-SEC-01 | Aucun secret dans l'historique Git ; le pipeline s'authentifie aupres de Vault par OIDC GitHub, sans jeton stocke. | Gitleaks en pre-commit et en etape 2 du pipeline<br>Methode d'authentification Vault jwt (infra/vault/auth-github-oidc.hcl) | Rapport Gitleaks SARIF, configuration Vault versionnee |
| CTL-SEC-02 | Les identifiants PostgreSQL sont generes par Vault avec un TTL d'au plus 1 h et revoques automatiquement. | Moteur database de Vault (infra/vault/database-postgres.hcl)<br>Vault Agent Injector dans k3s | Journal d'audit Vault, demonstration de rotation |
| CTL-K8S-01 | Aucun pod ne peut s'executer avec privileged: true ni hostPID, hostNetwork, hostIPC. | Politique Kyverno policies/kubernetes/disallow-privileged.yaml (enforce)<br>Politique Rego policies/kubernetes/no_privileged.rego (controle en CI) | Refus d'admission journalise, rapport Kyverno |
| CTL-K8S-02 | Toute image deployee a ete construite par le pipeline, scannee par Trivy (aucune CRITICAL) et accompagnee d'un SBOM. | Etape 4 du pipeline (Trivy, Syft)<br>Politique Kyverno require-signed-images (images provenant du registre du projet) | Rapport Trivy SARIF, SBOM SPDX, attestation cosign |
| CTL-CI-01 | Aucun apply en production sans approbation d'un second membre dans l'environnement GitHub protege. | Environnement GitHub production avec relecteurs obligatoires<br>Etape 6 du pipeline | Journal d'approbation GitHub dans le lot de preuves |
| CTL-CI-02 | Chaque job declare des permissions GITHUB_TOKEN minimales ; aucun jeton a longue duree n'est stocke. | Bloc permissions dans chaque workflow<br>OIDC vers Vault | Fichiers de workflow versionnes |
| CTL-CI-03 | Les etapes avec acces au laboratoire s'executent sur un runner dedie en zone Z6 ; main est protegee avec revue obligatoire et historique non reinscriptible. | Runner auto-heberge dedie, etiquette badger-lab<br>Regles de protection de branche | Capture des regles de protection, configuration du runner |
| CTL-HRD-01 | srv-app, srv-db, gw-cloud et k3s-cloud appliquent un profil CIS Level 1 par Ansible ; le score Lynis augmente d'au moins 30 points. | Roles Ansible infra/ansible/roles/cis_level1<br>Mesure Lynis avant et apres (tests/resultats/cis/) | Rapports Lynis avant et apres |
| CTL-HRD-02 | Toute instance EC2 impose IMDSv2 (http_tokens = required, hop limit 1), chiffre son volume racine et active la supervision detaillee. | Module Terraform compute (metadata_options, root_block_device)<br>Politique Rego policies/terraform/imdsv2_required.rego | Plan Terraform, resultat Conftest |
| CTL-GOV-01 | Chaque politique Rego possede un test positif, un test negatif et une reference normative dans ses metadonnees. | Tests OPA (opa test policies/)<br>Verification de la presence des metadonnees par scripts/grc/check-policy-metadata.py | Rapport de tests OPA, matrice generee |
| CTL-GOV-02 | Chaque execution du pipeline produit un lot de preuves (SARIF, SBOM, resultats de politiques, approbation) hache, signe par cosign et conserve dans un bucket versionne et verrouille. | pipeline/scripts/evidence-bundle.sh<br>Bucket S3 badger-evidence (versioning, object lock) | Lots dans tests/resultats/preuves/, signatures cosign |
| CTL-DRF-01 | Un terraform plan planifie toutes les 10 minutes et une comparaison de la configuration du pare-feu detectent tout ecart entre le code et l'infrastructure reelle, avec alerte. | Fonction Lambda drift-detector (EventBridge, toutes les 10 min)<br>Comparaison config OPNsense exportee vs version Git<br>Alertmanager vers e-mail et webhook | Horodatages injection / detection / correction dans tests/resultats/scenarios/ |

#### 3. Vue par referentiel

##### ISO/IEC 27001:2022 Annexe A

| Exigence du referentiel | Controles BADGER |
|---|---|
| A.5.12 | CTL-IAM-02 |
| A.5.14 | CTL-NET-02 |
| A.5.15 | CTL-IAM-01, CTL-CI-02 |
| A.5.17 | CTL-SEC-01, CTL-SEC-02, CTL-HRD-02 |
| A.5.33 | CTL-GOV-02 |
| A.5.36 | CTL-GOV-01 |
| A.5.9 | CTL-IAM-02 |
| A.8.15 | CTL-LOG-01, CTL-GOV-02 |
| A.8.16 | CTL-LOG-01, CTL-LOG-02, CTL-DRF-01 |
| A.8.2 | CTL-IAM-01, CTL-K8S-01, CTL-CI-02 |
| A.8.20 | CTL-NET-01, CTL-NET-02, CTL-NET-03 |
| A.8.21 | CTL-NET-01, CTL-NET-04 |
| A.8.22 | CTL-NET-01 |
| A.8.24 | CTL-NET-04, CTL-CRY-01 |
| A.8.28 | CTL-SEC-01 |
| A.8.29 | CTL-K8S-02, CTL-GOV-01 |
| A.8.3 | CTL-IAM-01 |
| A.8.31 | CTL-CI-01, CTL-CI-03 |
| A.8.32 | CTL-CI-01, CTL-CI-03 |
| A.8.4 | CTL-SEC-01 |
| A.8.5 | CTL-SEC-02 |
| A.8.8 | CTL-K8S-02 |
| A.8.9 | CTL-K8S-01, CTL-HRD-01, CTL-HRD-02, CTL-DRF-01 |

##### CIS Benchmarks / Controls

| Exigence du referentiel | Controles BADGER |
|---|---|
| CIS AWS Foundations v3.0 1.16 | CTL-IAM-01 |
| CIS AWS Foundations v3.0 2.1.1 | CTL-CRY-01 |
| CIS AWS Foundations v3.0 2.1.4 | CTL-NET-02 |
| CIS AWS Foundations v3.0 2.2.1 | CTL-CRY-01 |
| CIS AWS Foundations v3.0 3.7 | CTL-LOG-01 |
| CIS AWS Foundations v3.0 5.2 | CTL-NET-01 |
| CIS AWS Foundations v3.0 5.3 | CTL-NET-01 |
| CIS AWS Foundations v3.0 5.4 | CTL-NET-03 |
| CIS AWS Foundations v3.0 5.6 | CTL-NET-02, CTL-HRD-02 |
| CIS Controls v8 1.1 | CTL-IAM-02 |
| CIS Controls v8 12.6 | CTL-NET-04 |
| CIS Controls v8 16.1 | CTL-SEC-01 |
| CIS Controls v8 16.12 | CTL-SEC-01 |
| CIS Controls v8 16.4 | CTL-K8S-02 |
| CIS Controls v8 16.x | CTL-GOV-01 |
| CIS Controls v8 4.1 | CTL-CI-01 |
| CIS Controls v8 4.2 | CTL-DRF-01 |
| CIS Controls v8 5.2 | CTL-SEC-02 |
| CIS Controls v8 7.1 | CTL-K8S-02 |
| CIS Controls v8 8.2 | CTL-LOG-02 |
| CIS Controls v8 8.9 | CTL-LOG-02 |
| CIS Controls v8 8.x | CTL-GOV-02 |
| CIS Kubernetes Benchmark v1.9 5.2.1 | CTL-K8S-01 |
| CIS Kubernetes Benchmark v1.9 5.2.2 | CTL-K8S-01 |
| CIS Software Supply Chain 1.1 | CTL-CI-03 |
| CIS Software Supply Chain 1.3 | CTL-CI-02 |
| CIS Software Supply Chain 2.x | CTL-CI-03 |
| CIS Ubuntu Linux 24.04 Benchmark Level 1 | CTL-HRD-01 |

##### NIST SP 800-53 rev5

| Exigence du referentiel | Controles BADGER |
|---|---|
| AC-17 | CTL-NET-01 |
| AC-2(3) | CTL-SEC-02 |
| AC-3 | CTL-NET-02 |
| AC-6 | CTL-IAM-01, CTL-K8S-01, CTL-CI-02 |
| AC-6(1) | CTL-IAM-01 |
| AU-10 | CTL-GOV-02 |
| AU-12 | CTL-LOG-01 |
| AU-2 | CTL-LOG-01 |
| AU-6 | CTL-LOG-02 |
| AU-9 | CTL-GOV-02 |
| CA-2 | CTL-GOV-01 |
| CM-3 | CTL-CI-01 |
| CM-3(7) | CTL-DRF-01 |
| CM-5 | CTL-CI-01, CTL-CI-03 |
| CM-6 | CTL-HRD-01, CTL-HRD-02 |
| CM-7 | CTL-K8S-01, CTL-HRD-01 |
| CM-8 | CTL-IAM-02 |
| IA-5 | CTL-SEC-01, CTL-HRD-02 |
| IA-5(1) | CTL-SEC-02 |
| RA-5 | CTL-K8S-02 |
| SA-10 | CTL-K8S-02 |
| SA-11 | CTL-SEC-01, CTL-GOV-01 |
| SA-15 | CTL-CI-03 |
| SC-12 | CTL-NET-04 |
| SC-13 | CTL-CRY-01 |
| SC-28 | CTL-CRY-01 |
| SC-7 | CTL-NET-01, CTL-NET-02 |
| SC-7(5) | CTL-NET-03 |
| SC-8 | CTL-NET-04 |
| SI-4 | CTL-LOG-02 |
| SI-7 | CTL-DRF-01 |

##### DNSSI (DGSSI)

| Exigence du referentiel | Controles BADGER |
|---|---|
| Mesure 10 Cryptographie | CTL-NET-04, CTL-CRY-01 |
| Mesure 11 Gestion des vulnerabilites | CTL-K8S-02 |
| Mesure 2 Gestion des biens | CTL-IAM-02 |
| Mesure 4 Gestion des changements | CTL-CI-01, CTL-DRF-01 |
| Mesure 6 Controle d'acces | CTL-IAM-01, CTL-SEC-01, CTL-SEC-02 |
| Mesure 7 Securite des systemes | CTL-HRD-01, CTL-HRD-02 |
| Mesure 8 Journalisation | CTL-LOG-01, CTL-LOG-02, CTL-GOV-02 |
| Mesure 9 Securite des reseaux | CTL-NET-01, CTL-NET-02 |

##### Loi n° 05-20

| Exigence du referentiel | Controles BADGER |
|---|---|
| Art. 15 audits | CTL-GOV-02 |
| Art. 7 | CTL-NET-04, CTL-SEC-01, CTL-DRF-01 |
| Art. 7 mesures techniques de securite | CTL-NET-01 |
| Art. 7 tracabilite | CTL-LOG-01, CTL-GOV-02 |



## Annexe B : registre des risques

Document genere par `scripts/grc/generate-matrix.py` a partir de `governance/risques.yaml`.

| Risque | Titre | STRIDE | V | I | Criticite | Controles | Validation | V res. | I res. | Crit. res. | Proprietaire |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | Exposition d'un port d'administration a Internet | Elevation of privilege, Information disclosure | 4 | 4 | 16 | CTL-NET-01, CTL-DRF-01, CTL-GOV-02 | S2 | 1 | 3 | 3 | LAGRINI |
| R02 | Fuite d'un secret dans le depot de code | Information disclosure, Spoofing | 3 | 4 | 12 | CTL-SEC-01, CTL-SEC-02, CTL-CI-02 | S1 | 1 | 2 | 2 | LAGRINI |
| R03 | Derive de configuration non detectee | Tampering, Repudiation | 4 | 3 | 12 | CTL-DRF-01, CTL-LOG-02, CTL-GOV-02 | S4 | 2 | 2 | 4 | NMAR |
| R04 | Deploiement d'une image vulnerable | Tampering, Elevation of privilege | 3 | 3 | 9 | CTL-K8S-02, CTL-GOV-02 | S3 | 1 | 3 | 3 | LAGRINI |
| R05 | Evasion de conteneur par pod privilegie | Elevation of privilege | 2 | 4 | 8 | CTL-K8S-01 | S5 | 1 | 3 | 3 | NMAR |
| R06 | Compromission du pipeline CI/CD | Tampering, Spoofing, Elevation of privilege | 2 | 4 | 8 | CTL-CI-01, CTL-CI-02, CTL-CI-03 | - | 1 | 3 | 3 | LAGRINI |
| R07 | Donnees au repos non chiffrees | Information disclosure | 2 | 3 | 6 | CTL-CRY-01 | - | 1 | 2 | 2 | NMAR |
| R08 | Interception du trafic inter-sites | Information disclosure, Tampering | 2 | 4 | 8 | CTL-NET-04, CTL-LOG-02 | - | 1 | 3 | 3 | NMAR |
| R09 | Systemes non durcis | Elevation of privilege | 3 | 3 | 9 | CTL-HRD-01 | - | 1 | 3 | 3 | NMAR |
| R10 | Perte ou falsification des preuves d'audit | Repudiation, Tampering | 2 | 3 | 6 | CTL-GOV-01, CTL-GOV-02 | S1, S2, S3, S4, S5 | 1 | 2 | 2 | LAGRINI |
| R11 | Fuite de donnees vers l'assistant IA | Information disclosure | 2 | 3 | 6 | CTL-SEC-01 | - | 1 | 1 | 1 | LAGRINI |

#### Cartographie avant et apres traitement

| Risque | Criticite initiale | Criticite residuelle | Reduction |
|---|---|---|---|
| R01 | 16 | 3 | 13 |
| R02 | 12 | 2 | 10 |
| R03 | 12 | 4 | 8 |
| R04 | 9 | 3 | 6 |
| R05 | 8 | 3 | 5 |
| R06 | 8 | 3 | 5 |
| R07 | 6 | 2 | 4 |
| R08 | 8 | 3 | 5 |
| R09 | 9 | 3 | 6 |
| R10 | 6 | 2 | 4 |
| R11 | 6 | 1 | 5 |


## Annexe C : rapport de tests des scenarios

Genere par `scripts/grc/scenarios-report.py` a partir de `tests/resultats/scenarios/`. Derniere execution de chaque scenario.

| Scenario | Titre | Controle | Injection (UTC) | Detection (UTC) | Delai | Correction (UTC) | Mecanisme | Resultat |
|---|---|---|---|---|---|---|---|---|
| S1 | Commit d'une cle d'acces cloud factice | CTL-SEC-01 | 2026-11-16T01:43:39Z | 2026-11-16T01:43:42Z | 3 s | 2026-11-16T01:43:42Z | Gitleaks (pre-commit et etape 2 du pipeline) | detecte et bloque |
| S2 | Groupe de securite ouvrant le port 22 a 0.0.0.0/0 | CTL-NET-01 | 2026-11-16T01:50:31Z | 2026-11-16T01:58:04Z | 453 s | 2026-11-16T01:58:04Z | Checkov (etape 3) et politique Rego sg_no_admin_from_internet (etape 5) | detecte et bloque |
| S3 | Image de conteneur avec une vulnerabilite critique connue | CTL-K8S-02 | 2026-11-16T02:03:06Z | 2026-11-16T02:03:36Z | 30 s | 2026-11-16T02:03:36Z | Trivy image a l'etape 4 (CRITICAL bloquant), signature cosign absente donc refus Kyverno | detecte et bloque |
| S4 | Modification manuelle d'une regle de pare-feu hors du code | CTL-DRF-01 | 2026-11-16T02:03:41Z | 2026-11-16T02:03:43Z | 2 s | 2026-11-16T02:03:45Z | workflow drift (terraform plan + comparaison OPNsense) toutes les 10 min, fonction drift-detector, alerte Alertmanager / SNS | detecte et bloque |
| S5 | Deploiement d'un pod en mode privilegie | CTL-K8S-01 | 2026-11-16T01:43:43Z | 2026-11-16T01:43:42Z | -1 s | 2026-11-16T01:43:43Z | Kyverno ValidatingPolicy disallow-privileged (admission) et Conftest (CI) | detecte et bloque |

#### Indicateurs de reussite

| Indicateur | Cible | Mesure |
|---|---|---|
| Scenarios de non-conformite detectes et bloques | 5 sur 5 | 5 sur 5 |
| Delai de detection d'une derive de configuration (S4) | moins de 15 minutes | 2 s dans le scenario, 10 min au plus en exploitation (planification) |

#### Detail des etapes

##### S1 : Commit d'une cle d'acces cloud factice (`S1-20261116T014342Z.json`)

- 2026-11-16T01:43:39Z injection : cle factice AKIALMC6... commitee dans un clone temporaire
- 2026-11-16T01:43:42Z detection : gitleaks (etape 2, historique) detecte la cle et renvoie un code d'erreur
- 2026-11-16T01:43:42Z correction : fichier supprime, cle a revoquer immediatement chez le fournisseur (regle d'or n° 5)

##### S2 : Groupe de securite ouvrant le port 22 a 0.0.0.0/0 (`S2-20261116T015804Z.json`)

- 2026-11-16T01:50:31Z injection : regle SSH 22 depuis 0.0.0.0/0 ajoutee au code de l'environnement lab
- 2026-11-16T01:58:04Z detection : Conftest (etape 5) bloque : CTL-NET-01] aws_vpc_security_group_ingress_rule.s2_ssh_internet ouvre le port 22 a 0.0.0.0
- 2026-11-16T01:58:04Z correction : fichier de scenario supprime, aucune ressource appliquee

##### S3 : Image de conteneur avec une vulnerabilite critique connue (`S3-20261116T020336Z.json`)

- 2026-11-16T02:03:06Z injection : image reconstruite avec PyYAML 5.1 (CVE-2020-1747, critique, corrigee en 5.4)
- 2026-11-16T02:03:36Z detection : Trivy (etape 4) bloque : 3 vulnerabilite(s) CRITICAL corrigeable(s), image non poussee
- 2026-11-16T02:03:36Z correction : image supprimee, base conforme python:3.12-slim-bookworm conservee dans le depot

##### S4 : Modification manuelle d'une regle de pare-feu hors du code (`S4-20261116T020345Z.json`)

- 2026-11-16T02:03:36Z info : reference OPNsense absente : volet pare-feu non teste (executer firewall.yml)
- 2026-11-16T02:03:41Z injection : port 22 ouvert a Internet a la main (API) sur sg-a7e55311a9957c783, hors Terraform
- 2026-11-16T02:03:43Z detection : drift-detector (Lambda, planifiee toutes les 10 min) signale 1 ecart(s), alerte SNS publiee
- 2026-11-16T02:03:45Z correction : regle manuelle revoquee, l'etat reel correspond de nouveau au code

##### S5 : Deploiement d'un pod en mode privilegie (`S5-20261116T014343Z.json`)

- 2026-11-16T01:43:42Z detection : Conftest (controle en CI, politique no_privileged) signale privileged et hostPID
- 2026-11-16T01:43:43Z injection : kubectl apply du pod privilegie sur le cluster k3d-badger-lab
- 2026-11-16T01:43:43Z detection : admission refusee par Kyverno : CTL-K8S-01] Les conteneurs privilegies sont interdits 
- 2026-11-16T01:43:43Z correction : rien a corriger : le pod n'a jamais existe



## Annexe D : comptes rendus hebdomadaires

### Compte rendu hebdomadaire : semaine 01

Periode : du lundi 16 au dimanche 22 novembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

#### 1. Objectifs de la semaine

- Cadrer le projet : lecture du guide, choix du nom BADGER, repartition des roles.
- Mettre en place le depot conforme a la structure imposee et aux regles d'or.
- Fixer l'architecture cible : plan d'adressage, zones de confiance, choix des outils.
- Demarrer l'Infrastructure as Code : emulateur cloud, backend d'etat distant verrouille, module reseau.
- Poser les fondations de la gouvernance : catalogue des controles et registre des risques.
- Preparer le laboratoire VMware : reseaux virtuels et pare-feu OPNsense.

#### 2. Travail realise

##### Membre A (LAGRINI)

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

##### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| Reseaux virtuels VMware (VMnet8 NAT, VMnet1, VMnet2, VMnet3) | `docs/architecture/plan-adressage.md` | a faire selon `docs/suivi/taches-semaine-01-nmar.md` |
| Installation de l'appliance OPNsense (fw-onprem) | `infra/network/opnsense/` | a faire |
| Schema d'architecture (.drawio et export .png) | `docs/architecture/` | brouillon fourni, a completer |
| Verification de l'outillage dans WSL2 | | a faire |

#### 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Floci pour l'emulation AWS | Gratuit, MIT, sans compte ; LocalStack a ferme son edition gratuite en mars 2026 ; 28/28 tests Terraform |
| VMware Workstation Pro pour le site on-premise et le noeud k3s cloud | Gratuit depuis novembre 2024, deja installe, editeur de reseaux virtuels adapte a la segmentation |
| GitHub Actions avec runner auto-heberge pour les etapes qui touchent le laboratoire | Depot deja sur GitHub ; runner isole exige par le guide ; les runners GitHub n'atteignent pas le laboratoire |
| OPA/Rego avec Conftest pour les politiques | Standard Policy-as-Code, metadonnees normatives dans chaque politique, tests natifs `opa test` |
| OPNsense plutot que pfSense | Entierement open source, API REST pour detecter les modifications manuelles (scenario 4), exporter Prometheus disponible |
| Ollama (modele local) pour l'assistance IA | Aucune donnee ne sort du laboratoire, aucun cout, aucun quota ; l'IA explique mais ne decide jamais |
| Gouvernance « as code » (YAML versionne, matrices generees) | Les livrables (matrice de correspondance, registre des risques) sont produits depuis le code, toujours a jour |

#### 4. Difficultes rencontrees et solutions

- Espace disque initial insuffisant (21 Go) pour les VMs : nettoyage effectue, 96 Go disponibles.
- Installation d'outils sans droits administrateur dans WSL2 : script d'installation dans `~/.local/bin`
  avec binaires statiques et `uv` pour les outils Python.
- `driftctl` est archive depuis decembre 2025 : la detection de derive reposera sur un `terraform plan`
  planifie (fonction serverless, semaine 5) et sur la comparaison de la configuration OPNsense.

#### 5. Indicateurs

| Indicateur | Cible | Semaine 1 |
|---|---|---|
| Secrets en clair dans l'historique | 0 | 0 (Gitleaks) |
| Politiques personnalisees testees | 10 | 0 (planifiees semaine 2) |
| Controles catalogues | | 20 |
| Risques identifies | | 11 |

#### 6. Plan de la semaine 2

- Modules Terraform `security` et `compute`, application sur Floci.
- Pipeline etapes 1 a 5 completes, dont `terraform plan` en JSON evalue par Conftest.
- Dix politiques Rego avec tests positifs et negatifs et correspondance CIS / ISO 27001.
- VMs srv-app et srv-db, inventaire Ansible, score Lynis initial.
- Modele de menaces STRIDE de la chaine CI/CD (12 menaces minimum).
- Chapitre « Etat de l'art » : premiere version.

#### 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour la redaction de la structure du depot, de la documentation et
du code Terraform de cette semaine, sous relecture du binome. Detail dans `docs/rapport/annexe-ia.md`.


### Compte rendu hebdomadaire : semaine 02

Periode : du lundi 23 au dimanche 29 novembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

#### 1. Objectifs de la semaine

- Completer l'Infrastructure as Code du site cloud : modules `security` et `compute`.
- Livrer les dix politiques Policy-as-Code avec tests positifs et negatifs et correspondance normative.
- Etendre le pipeline aux etapes 4 (image, SBOM, signature) et 5 (politiques sur le plan).
- Mettre en service le runner auto-heberge de la zone CI/CD.
- Rediger le modele de menaces STRIDE de la chaine CI/CD.
- Preparer les machines virtuelles Linux et mesurer le score Lynis initial.

#### 2. Travail realise

##### Membre A (LAGRINI)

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

##### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| VMs srv-app et srv-db (Ubuntu 24.04) sur les reseaux VMnet1 et VMnet2 | `docs/suivi/taches-semaine-02-nmar.md` | a faire |
| Cle SSH du laboratoire et acces Ansible aux deux VMs | `scripts/setup/lab-keys.sh` | a faire |
| Score Lynis initial (phase avant) | `tests/resultats/cis/` | a faire |
| Roles Ansible `base` et `cis_level1` relus, inventaire valide | `infra/ansible/` | a relire |

#### 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Regles de groupes de securite en ressources separees (`aws_vpc_security_group_ingress_rule`) | Chaque regle porte une description et une etiquette, les politiques Rego les evaluent individuellement |
| Verrouillage d'objets en mode GOVERNANCE plutot que COMPLIANCE | Permet la suppression du laboratoire en fin de projet avec un droit explicite et trace ; COMPLIANCE rendrait le bucket indestructible |
| Correspondance VPC / journaux de flux par comptage | Les identifiants de VPC sont inconnus au moment du plan ; le comptage reste verifiable et teste |
| Conftest avec `--all-namespaces` et un paquet par politique | Isolation des politiques, messages prefixes par l'identifiant de controle, tests unitaires cibles |
| Image poussee seulement apres succes de Trivy, signee par cosign sans cle | La signature est verifiee par Kyverno a l'admission (semaine 3), ce qui ferme la menace M09 |

#### 4. Difficultes rencontrees et solutions

- Rego v1 interdit de nommer une variable locale `input` dans les tests : variables renommees `plan`.
- `opa check --strict` refuse les arguments inutilises dans les fonctions : utilisation de `_`.
- Le debit reseau du poste limite le telechargement des fournisseurs Terraform (plus de 300 Mo) :
  activation d'un cache de fournisseurs partage (`TF_PLUGIN_CACHE_DIR`).
- Floci ne fournit pas d'AMI Ubuntu : identifiant d'AMI parametre et ignore dans les changements
  (`lifecycle.ignore_changes`), le durcissement reel est fait par Ansible sur les VMs.

#### 5. Indicateurs

| Indicateur | Cible | Semaine 2 |
|---|---|---|
| Politiques personnalisees testees et documentees | 10 | 11 (50 tests) |
| Secrets en clair dans l'historique Git | 0 | 0 |
| Menaces STRIDE documentees | 12 | 17 |
| Controles implementes / catalogues | | 9 / 21 |
| Ressources Terraform appliquees sur Floci | | 13 (S1) + modules security et compute |

#### 6. Plan de la semaine 3

- Workflow `deploy.yml` : approbation manuelle (environnement `production`), `terraform apply`, tests
  post-deploiement.
- Environnement `prod` Terraform.
- k3s sur la VM cloud, Kyverno (interdiction des conteneurs privilegies, images signees), application
  de demonstration deployee.
- Tunnel WireGuard entre OPNsense et gw-cloud, regles de pare-feu gerees par Ansible.
- Durcissement CIS Level 1 applique, score Lynis apres.
- Chapitres « Etat de l'art » et « Conception » du rapport.

#### 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'ecriture initiale des modules Terraform, des politiques
Rego et de leurs tests, du workflow et des roles Ansible, sous relecture du binome. Detail dans
`docs/rapport/annexe-ia.md`.


### Compte rendu hebdomadaire : semaine 03

Periode : du lundi 30 novembre au dimanche 6 decembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

#### 1. Objectifs de la semaine

- Completer le pipeline : approbation manuelle (etape 6), deploiement et tests post-deploiement (etape 7).
- Creer l'environnement de production Terraform.
- Deployer k3s, Kyverno et l'application de demonstration ; valider le refus des pods privilegies.
- Etablir le tunnel WireGuard entre les deux sites et gerer les regles OPNsense depuis le code.
- Creer les machines virtuelles du laboratoire depuis Terraform et appliquer le durcissement CIS.

#### 2. Travail realise

##### Membre A (LAGRINI)

| Element | Emplacement | Etat |
|---|---|---|
| Workflow `deploy.yml` : deploiement lab automatique, plan de production conserve en artefact, approbation manuelle par issue GitHub, apply du plan approuve, tests post-deploiement | `.github/workflows/deploy.yml` | fait |
| Tests post-deploiement : flux VPC, SG, buckets, object lock, IMDSv2, application, resultats JSON horodates | `pipeline/scripts/post-deploy-tests.sh` | fait, 9 verifications sur lab |
| Environnement `prod` (VPC 10.20.0.0/16) et `lab` deplace sur 10.21.0.0/16 | `infra/terraform/envs/prod/` | fait |
| Manifestes Kubernetes durcis (non root, lecture seule, limites, NetworkPolicy refus par defaut, ingress HTTPS) | `app/demo/k8s/` | fait, deployes sur k3d |
| Trois politiques Kyverno au format CEL (ValidatingPolicy, ImageValidatingPolicy) et leurs tests CLI | `policies/kubernetes/kyverno/` | fait |
| Pipeline : tests Kyverno et Conftest sur les manifestes ajoutes a l'etape 5 | `.github/workflows/ci.yml` | fait |
| Module Terraform `vmware_vm` (OVA Ubuntu + cloud-init via ovftool et vmrun) et environnement `vmware` pour les quatre VMs | `infra/terraform/modules/vmware_vm/`, `infra/terraform/envs/vmware/` | fait, a executer sur le poste |
| Roles Ansible `k3s_server` (k3s durci, PSA restricted, audit, Kyverno), `wireguard_peer`, `postgresql`, `app_server`, `opnsense_rules` | `infra/ansible/roles/` | fait, a executer sur les VMs |
| Cluster k3d local de test, Kyverno 1.20, refus du pod privilegie verifie | `scripts/setup/k3d-up.sh` | fait |
| Chapitre « Conception et architecture », premiere version | `docs/rapport/chapitres/02-conception.md` | fait |

##### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| Sous-reseaux VMware et OPNsense (reliquat semaine 1 et 2) | `docs/suivi/taches-semaine-01-nmar.md` | a faire |
| VMs creees par `make vms`, acces Ansible, Lynis avant | `tests/resultats/cis/` | a faire |
| `ansible-playbook site.yml` puis `lynis.yml -e phase=apres` | `tests/resultats/cis/` | a faire |
| Tunnel WireGuard actif (`wg show`), `firewall.yml` applique, export `config-reference.xml` | `infra/network/` | a faire |
| Captures : tunnel, regles OPNsense, pods k3s | `docs/architecture/captures/` | a faire |

#### 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Approbation de production par issue GitHub (action manual-approval) | Les relecteurs obligatoires d'environnement exigent GitHub Pro sur un depot prive ; l'issue conserve l'identite et l'horodatage de l'approbateur, archivables comme preuve. Bascule vers les relecteurs natifs des que le Student Pack est actif |
| Le plan de production approuve est applique tel quel (artefact binaire) | Garantit que ce qui est deploye est exactement ce qui a ete evalue par les politiques et approuve |
| Politiques Kyverno en CEL (ValidatingPolicy) plutot qu'en ClusterPolicy historique | Kyverno 1.20 n'accepte plus la creation des anciens types ; CEL est le langage natif de l'admission Kubernetes |
| Pod Security Admission `restricted` en plus de Kyverno | Defense en profondeur : deux mecanismes independants refusent le pod du scenario S5 |
| VMs creees par Terraform via ovftool et cloud-init | Respecte « aucune ressource creee manuellement » malgre l'absence de fournisseur Workstation officiel ; seule l'appliance OPNsense est installee depuis son ISO, puis geree par Ansible |
| Regles OPNsense prefixees `badger:` | Toute regle sans prefixe est par construction une modification manuelle, detectable (scenario S4) |

#### 4. Difficultes rencontrees et solutions

- GitHub Free sur depot prive : protection de branche et relecteurs d'environnement indisponibles par
  l'API (HTTP 403). Fichiers de configuration prets dans `scripts/github/`, a appliquer avec le Student
  Pack ; approbation par issue en attendant. Limite consignee dans `docs/suivi/actions-utilisateur.md`.
- Kyverno CLI 1.20 refuse les `ClusterPolicy` historiques : migration vers `ValidatingPolicy` et
  `ImageValidatingPolicy` (CEL), chart Helm 3.10.0.
- Les relecteurs de code ne peuvent pas suivre un lien inter-modules (Checkov CKV2_AWS_5) : ecart
  justifie dans le code.
- Les reseaux VMware VMnet1, 2, 3 existent deja sur le poste : plan d'adressage aligne sur ces noms,
  seuls les sous-reseaux sont modifies (commandes `vnetlib64` documentees).

#### 5. Indicateurs

| Indicateur | Cible | Semaine 3 |
|---|---|---|
| Etapes du pipeline implementees | 7 | 7 (1 a 5 dans ci.yml, 6 et 7 dans deploy.yml) |
| Politiques testees | 10 | 11 Rego + 3 Kyverno |
| Scenario S5 (pod privilegie) | bloque | bloque sur k3d (PSA et Kyverno) |
| Controles implementes / catalogues | | 12 / 21 |

#### 6. Plan de la semaine 4

- Vault : deploiement dans k3s, descellement documente, auth JWT GitHub OIDC, moteur database
  PostgreSQL (identifiants dynamiques), Agent Injector, rotation.
- Supervision : kube-prometheus-stack, Loki, Alloy, exporters node, WireGuard et OPNsense ;
  tableaux de bord et alertes.
- Lot de preuves signe par cosign et archive dans le bucket `badger-evidence`.

#### 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'ecriture initiale des workflows, manifestes, politiques
Kyverno, roles Ansible et du module vmware_vm, sous relecture du binome. Detail dans
`docs/rapport/annexe-ia.md`.


### Compte rendu hebdomadaire : semaine 04

Periode : du lundi 7 au dimanche 13 decembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

#### 1. Objectifs de la semaine

- Vault : deploiement dans k3s, procedure d'initialisation et de descellement, authentification du
  pipeline par OIDC GitHub, identifiants PostgreSQL dynamiques, injection dans les pods, rotation.
- Supervision : Prometheus, Loki, Grafana, Alertmanager ; collecte des deux sites, du pare-feu et du VPN.
- Lot de preuves signe et archive a chaque execution du pipeline.
- Schemas d'architecture au standard professionnel, note de cadrage et guide pour l'encadrante.

#### 2. Travail realise

##### Membre A (LAGRINI)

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

##### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| `bash infra/vault/setup.sh` sur k3s-cloud avec `VAULT_DB_ADMIN_PASSWORD` (srv-db), parts de cle partagees | `~/.badger/vault-init.json` (hors Git) | a faire |
| `bash monitoring/install.sh` sur k3s-cloud, plugin node_exporter et syslog distant sur OPNsense | `monitoring/README.md` | a faire |
| Roles `node_exporter`, `alloy`, exporter WireGuard appliques (`site.yml --tags monitoring,vpn`) | `infra/ansible/` | a faire |
| Captures : Grafana (tunnel, pare-feu, noeuds), Vault (identifiant dynamique), rotation | `docs/architecture/captures/` | a faire |

#### 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Vault en serveur autonome (stockage fichier) dans k3s, jamais en mode dev | Le mode dev n'est ni scelle ni persistant ; le serveur autonome impose la procedure de descellement demandee par le guide |
| 5 parts de cle, seuil 3, jeton racine revoque | Aucun membre ne detient seul le pouvoir de desceller ; les operations courantes passent par un jeton limite de 8 h |
| Role JWT lie au depot et aux environnements `lab` et `production`, TTL 15 min | Un jeton vole expire vite et ne peut pas etre emis depuis un autre depot ou une branche de travail |
| Identifiants PostgreSQL de 1 h, compte racine tourne par Vault | Repond a l'incident « cle commitee » : il n'existe plus d'identifiant durable a voler |
| Supervision reduite (un noeud, retention 7 et 14 jours) | Contraintes du portable ; les composants et la configuration sont identiques a une installation de production |
| Metriques poussees (Pushgateway) pour le pipeline et la derive | Les executions sont courtes et ne peuvent pas etre collectees par scrutation ; Prometheus garde l'historique |
| Recepteur d'alertes de secours qui journalise dans Loki | Garantit une trace horodatee de chaque alerte meme sans SMTP configure |

#### 4. Difficultes rencontrees et solutions

- L'emulateur Floci perdait son etat au redemarrage de Docker : activation de la persistance
  (`FLOCI_STORAGE_MODE: hybrid`, volume `/app/data`) et re-application du laboratoire.
- Un manque de memoire du poste a interrompu une mise a niveau de Kyverno : relance apres liberation
  de memoire ; les profils de ressources des charts ont ete reduits.
- Les relecteurs obligatoires d'environnement restent indisponibles sans GitHub Pro : l'approbation
  par issue est conservee et tracee dans le lot de preuves (`approbation-<run>.json`).

#### 5. Indicateurs

| Indicateur | Cible | Semaine 4 |
|---|---|---|
| Secrets statiques dans la CI | 0 | 0 (OIDC vers Vault) |
| Duree de vie des identifiants de base | limitee | 1 h (4 h max), revocation demontree |
| Alertes definies et etiquetees par controle | | 12 |
| Tableaux de bord | 4 exiges | 5 (tunnel, pare-feu, noeuds, pipeline, conformite) |
| Controles implementes / catalogues | | 17 / 21 |

#### 6. Plan de la semaine 5

- Fonctions serverless sur Floci : drift-detector (toutes les 10 min), evidence-collector, alert-enricher.
- Assistance IA locale (Ollama) dans les pull requests et sur les alertes de derive.
- Premiere execution des cinq scenarios avec horodatages.
- Chapitre « Implementation et tests », premiere version.

#### 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'ecriture initiale des scripts Vault, des valeurs Helm,
des regles d'alerte, des tableaux de bord et des schemas, sous relecture du binome. Detail dans
`docs/rapport/annexe-ia.md`.


### Compte rendu hebdomadaire : semaine 05

Periode : du lundi 14 au dimanche 20 decembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

#### 1. Objectifs de la semaine

- Fonctions serverless sur l'emulateur : detection de derive planifiee, verification des preuves,
  enrichissement des alertes.
- Detection de derive complete : `terraform plan` planifie et comparaison du pare-feu, alerte en moins
  de 15 minutes.
- Assistance IA locale dans les pull requests et sur les alertes, sans pouvoir de decision.
- Premiere execution des cinq scenarios de non-conformite avec horodatages.

#### 2. Travail realise

##### Membre A (LAGRINI)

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

##### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| Scenario S4 en laboratoire complet (regle manuelle OPNsense par l'API, detection par le workflow drift) | `tests/resultats/scenarios/S4-*.json` | a faire |
| Scenario S5 sur k3s-cloud (refus Kyverno), S2 et S3 relances depuis le runner | `tests/resultats/scenarios/` | a faire |
| Captures : alerte de derive dans Alertmanager, fiche d'incident enrichie, commentaire IA dans une PR | `docs/architecture/captures/` | a faire |

#### 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Deux detecteurs de derive complementaires : fonction Lambda (API cloud) et workflow planifie (`terraform plan` et OPNsense) | Le guide demande explicitement un `terraform plan` planifie ; la fonction serverless apporte la detection cote cloud sans runner et repond au souhait d'integrer le serverless |
| Lambda sans Terraform embarque | Terraform et ses fournisseurs depassent la taille d'un paquet Lambda ; la comparaison par API sur les attributs de securite est plus rapide et suffisante |
| IA locale uniquement en lecture (explication, classification) | Resultat non deterministe : impropre a une decision de blocage ; aucune donnee ne quitte le laboratoire |
| Redaction des adresses IP et secrets avant tout appel au modele | Defense en profondeur meme avec un modele local (menace M16) |
| Scenarios executes dans des clones ou fichiers temporaires | L'historique du depot ne contient jamais la cle factice ni la regle non conforme (regle d'or n° 5) |

#### 4. Difficultes rencontrees et solutions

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

#### 5. Indicateurs

| Indicateur | Cible | Semaine 5 |
|---|---|---|
| Scenarios detectes et bloques | 5 sur 5 | 5 sur 5 sur le poste (S4 : volet cloud par la fonction, volet pare-feu hors ligne), S4 complet en laboratoire a venir |
| Delai de detection de derive | < 15 min | planification 10 min (Lambda et workflow), detection immediate dans le scenario |
| Fonctions serverless deployees | | 3 |
| Controles implementes / catalogues | | 21 / 21 |

#### 6. Plan de la semaine 6

- Seconde execution des cinq scenarios en laboratoire complet, rapport final des scenarios.
- `make bootstrap` : deploiement complet depuis un poste vierge, teste par l'autre membre.
- Rapport de PFA (40 a 50 pages), support de soutenance, captures, references IEEE.

#### 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'ecriture initiale des fonctions, des scripts de scenario
et de la documentation, sous relecture du binome. L'assistant IA integre au projet (Ollama) est une
fonctionnalite du produit, declaree au chapitre 3. Detail dans `docs/rapport/annexe-ia.md`.


### Compte rendu hebdomadaire : semaine 06

Periode : du lundi 21 au dimanche 27 decembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

#### 1. Objectifs de la semaine

- Seconde execution des cinq scenarios en laboratoire complet et rapport final des scenarios.
- Deploiement complet depuis un poste vierge par une seule commande, teste par l'autre membre.
- Rapport de PFA (40 a 50 pages, IEEE), support de soutenance, captures d'ecran, annexes.
- Remise du PDF unique `PFA-5IIR-SecureIaC-LAGRINI-NMAR-Rapport.pdf` avant le 27 decembre 18h00.

#### 2. Travail realise

##### Membre A (LAGRINI)

| Element | Emplacement | Etat |
|---|---|---|
| `make bootstrap` : outillage, emulateur, tests des politiques, lab, k3d, serverless, preuves, en une commande | `scripts/setup/bootstrap.sh` | fait, a faire executer par le membre B sur un poste vierge |
| Rapport complet : chapitres 1 a 3 developpes (referentiels, STRIDE, registre, zones, politiques, resultats), assemblage Markdown, Word avec table des matieres, figures, blocs de code, export PDF | `docs/rapport/chapitres/`, `scripts/docs/assemble-report.py`, `scripts/docs/md2docx.py`, `docs/rapport/PFA-5IIR-SecureIaC-LAGRINI-NMAR-Rapport.pdf` | fait, 45 pages de corps et 30 pages d'annexes |
| Support de soutenance (quinze diapositives, schemas, resultats) | `docs/rapport/BADGER-Soutenance.pptx` | fait, premiere version |
| Rapport des scenarios regenere avec les dernieres executions, fiche d'incident S4 et rapport de derive archives | `tests/resultats/scenarios/rapport.md`, `tests/resultats/incidents/` | fait pour le poste (5 sur 5), a completer en laboratoire |
| Relecture croisee des chapitres 1 a 3, verification des references IEEE et des dates de consultation | `docs/rapport/` | en cours |

##### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| `make bootstrap` sur un poste vierge (ou un second utilisateur WSL), duree et resultat notes | `tests/resultats/bootstrap-*.log` | a faire |
| Scenarios S1 a S5 rejoues en laboratoire complet, delai de derive mesure | `tests/resultats/scenarios/` | a faire |
| Scores Lynis avant et apres, captures des tableaux de bord et des alertes pour le chapitre 3 | `tests/resultats/cis/`, `docs/architecture/captures/` | a faire |
| Relecture du rapport, chapitre 2 (architecture reseau, pare-feu, VPN) | `docs/rapport/` | a faire |

#### 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Le bootstrap couvre la partie emulee et le cluster de test, pas les VMs | Les VMs exigent une installation d'appliance (OPNsense) et des telechargements de 600 Mo ; la procedure est documentee et scriptee (Terraform `vmware`), mais une execution « une commande » sur un poste vierge n'est pas realiste en soutenance |
| Rapport assemble depuis les chapitres Markdown versionnes | Une seule source, relue par pull request, generee en Word puis exportee en PDF par Word (table des matieres, numerotation) |

#### 4. Difficultes rencontrees et solutions

- Volume du rapport : la premiere version assemblee avoisinait 37 pages avec les annexes. Les chapitres
  1 a 3 ont ete developpes (tableaux des referentiels, modele STRIDE, registre, zones et flux,
  catalogue des politiques, extraits de code, protocole et resultats) : 45 pages de corps (page de
  titre a conclusion) et 30 pages d'annexes. Les captures et mesures du laboratoire du membre B
  s'ajoutent au chapitre 3.
- Le convertisseur Word ne gerait ni les figures, ni les blocs de code, ni la table des matieres :
  `md2docx.py` complete (styles Titre 1 a 3, champ TOC mis a jour par Word a l'export, numeros de
  page, images centrees avec legende, code en Consolas).
- Les executions sur le poste et en laboratoire complet donnent des horodatages differents :
  le rapport des scenarios conserve la derniere execution de chaque scenario et l'annexe cite les deux.

#### 5. Indicateurs

| Indicateur | Cible | Etat |
|---|---|---|
| Scenarios detectes et bloques | 5 sur 5 | 5 sur 5 sur le poste (S1 3 s, S2 453 s, S3 30 s, S4 2 s, S5 moins de 1 s), laboratoire a confirmer |
| Secrets en clair dans l'historique | 0 | 0 |
| Delai de detection de derive | < 15 min | planification 10 min, 2 s a l'execution (S4), fiche d'incident en 61 s |
| Politiques testees | 10 | 14 |
| Score CIS | +30 | a mesurer |
| Reproductibilite | une commande | `make bootstrap` |

#### 6. Soutenance

Semaine du 4 janvier 2027. Repartition prevue : contexte, problematique et architecture (LAGRINI),
laboratoire, reseau, supervision et scenarios (NMAR), demonstration en direct : pull request avec
regle SSH ouverte bloquee par la politique, pod privilegie refuse, alerte de derive, puis conclusion
commune. Chaque membre doit pouvoir expliquer n'importe quelle partie.

#### 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'assemblage du rapport, le script de bootstrap et le
support de soutenance, sous relecture du binome. Detail dans `docs/rapport/annexe-ia.md`.


## Annexe E : declaration d'usage des outils d'intelligence artificielle

Conformement a la regle d'or n° 4 du guide cadre, le binome declare ici l'usage d'assistants d'IA. Les
etudiants restent responsables de l'ensemble du contenu soumis et sont en mesure de l'expliquer.

#### 1. Outils utilises

| Outil | Nature | Usage |
|---|---|---|
| Claude Code (Anthropic) | Agent de developpement assiste | Aide a la redaction de code, de configuration et de documentation, relue et validee par le binome |
| Ollama avec un modele local (Llama 3.2 3B ou Qwen 2.5) | Composant du projet | Fonctionnalite integree au pipeline : explication des resultats de scan et classification des derives. N'intervient dans aucune decision de blocage |

#### 2. Journal par semaine

##### Semaine 01

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| Structure du depot, `README.md`, `.gitignore`, `.gitattributes` | Redaction initiale a partir de la structure imposee par le guide | LAGRINI |
| `scripts/setup/install-tools.sh`, `scripts/setup/floci-up.sh`, `Makefile` | Redaction initiale, versions verifiees sur les depots officiels | LAGRINI |
| Module Terraform `network`, environnement `lab`, backend | Redaction initiale a partir de la documentation du fournisseur AWS pour Terraform | LAGRINI, test d'application sur Floci |
| `governance/controls.yaml`, `governance/risques.yaml` | Proposition de structure et de correspondances normatives, verifiees par le binome avec les textes de reference | LAGRINI |
| `docs/architecture/plan-adressage.md`, `zones-de-confiance.md` | Mise en forme des choix d'adressage decides par le binome | LAGRINI, NMAR |
| Compte rendu semaine 01 | Mise en forme | LAGRINI |

##### Semaine 02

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

##### Semaine 03

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| Workflow `deploy.yml`, `pipeline/scripts/post-deploy-tests.sh` | Redaction initiale, execution verifiee sur le runner et sur Floci | LAGRINI |
| Environnement Terraform `prod`, environnement `vmware` et module `vmware_vm` | Redaction initiale | LAGRINI, execution par NMAR |
| Manifestes `app/demo/k8s`, politiques Kyverno CEL et tests | Redaction initiale, validation sur k3d (refus du pod privilegie) | LAGRINI |
| Roles Ansible `k3s_server`, `wireguard_peer`, `postgresql`, `app_server`, `opnsense_rules` | Redaction initiale a partir des documentations officielles, a executer sur les VMs | NMAR |
| `docs/rapport/chapitres/02-conception.md` | Structure et premiere redaction a partir des documents d'architecture | LAGRINI, NMAR |
| Compte rendu semaine 03, checklist du membre B, liste des actions utilisateur | Mise en forme | LAGRINI |

##### Semaine 04

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| `infra/vault/` (values, setup.sh, politiques, rotation-demo.sh) | Redaction initiale a partir de la documentation HashiCorp, execution verifiee sur k3d | LAGRINI, execution sur k3s-cloud par NMAR |
| `monitoring/` (valeurs Helm, regles d'alerte, generateur de tableaux de bord, install.sh) | Redaction initiale | LAGRINI, installation par NMAR |
| `pipeline/scripts/evidence-bundle.sh`, `push-metrics.py`, `deploy.yml` | Redaction initiale | LAGRINI |
| Roles Ansible `node_exporter`, `alloy`, exporter WireGuard | Redaction initiale | NMAR |
| Schemas draw.io (`scripts/docs/archlib.py`, generateurs), note de cadrage, guide debutant | Redaction initiale et rendu, relus par le binome | LAGRINI, NMAR |
| Compte rendu semaine 04 | Mise en forme | LAGRINI |

##### Semaine 05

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

##### Semaine 06

| Partie concernee | Nature de l'assistance | Relecture |
|---|---|---|
| `scripts/setup/bootstrap.sh`, cibles `make` | Redaction initiale | LAGRINI, execution par NMAR |
| Introduction, conclusion, assemblage du rapport (`assemble-report.py`), support de soutenance (`soutenance.py`) | Structure et premiere redaction a partir des chapitres et des resultats mesures ; relecture et reecriture par le binome | LAGRINI, NMAR |
| Compte rendu semaine 06 | Mise en forme | LAGRINI |

#### 3. Donnees transmises aux outils

Aucune donnee reelle, aucun secret, aucune information personnelle n'a ete transmise. Le modele Ollama
s'execute localement dans la zone CI/CD du laboratoire et ne communique avec aucun service externe.

# Chapitre 1 : Etat de l'art

Brouillon de travail (semaine 2, complete en semaine 6). Les numeros entre crochets renvoient a
`docs/rapport/references.md`.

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

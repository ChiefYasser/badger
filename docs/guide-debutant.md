# Guide BADGER pour debutant : chaque outil, a quoi il sert, pourquoi nous l'avons choisi

Ce guide s'adresse a quelqu'un qui n'a jamais programme. Il explique, outil par outil, ce que nous
utilisons dans le projet, le probleme que chaque outil resout, et une image simple pour le retenir.
Les mots techniques sont expliques la premiere fois qu'ils apparaissent.

## 0. L'idee generale en une page

Imagine une banque. Ses serveurs sont des ordinateurs qui tournent jour et nuit. Avant, un technicien les
installait a la main, un par un. Aujourd'hui, on **decrit** les serveurs dans des fichiers texte, et un
programme les cree a notre place. On appelle cela l'**Infrastructure as Code** (l'infrastructure ecrite
sous forme de code).

Le danger : si quelqu'un ecrit une betise dans ces fichiers (par exemple « ouvrir la porte SSH a tout
Internet »), le programme l'applique sans discuter. BADGER est une **chaine de controle** qui lit ces
fichiers avant qu'ils ne soient appliques, refuse ce qui est dangereux, garde une preuve de chaque
decision, puis surveille que personne ne modifie les serveurs a la main ensuite.

Le projet se compose de quatre grandes parties :

| Partie | Question a laquelle elle repond | Outils principaux |
|---|---|---|
| Le laboratoire | Ou tournent nos serveurs de test ? | VMware, Floci, k3s, OPNsense, WireGuard |
| Le code d'infrastructure | Comment decrit-on les serveurs ? | Terraform, Ansible |
| La chaine de controle | Comment verifie-t-on chaque changement ? | GitHub Actions, Gitleaks, Checkov, Trivy, OPA, Kyverno, Vault |
| La gouvernance | Comment prouve-t-on la conformite ? | Catalogue de controles, Prometheus, Grafana, preuves signees |

## 1. Les bases a connaitre

**Serveur.** Un ordinateur sans ecran qui rend un service (site web, base de donnees). Il tourne sous
Linux, un systeme d'exploitation gratuit, comme Windows mais pour les serveurs.

**Machine virtuelle (VM).** Un ordinateur simule a l'interieur d'un autre ordinateur. Notre portable fait
tourner cinq machines virtuelles qui se croient chacune un vrai serveur. **VMware Workstation** est le
logiciel qui les fait tourner. Il est gratuit depuis 2024.

**Reseau et adresse IP.** Chaque machine a une adresse, par exemple 10.10.10.20, comme un numero de
telephone. Un **sous-reseau** est un groupe d'adresses qui se parlent directement (10.10.10.x). Un
**pare-feu** est le gardien entre deux sous-reseaux : il laisse passer ou bloque selon des regles.

**Port.** Une porte numerotee sur une machine. Le port 443 sert aux sites web securises (https), le port
22 a l'administration a distance (SSH), le port 5432 a la base de donnees PostgreSQL. « Ouvrir le port 22
a Internet » veut dire laisser n'importe qui sur Terre frapper a la porte d'administration.

**Cloud.** Louer des serveurs chez un fournisseur (Amazon AWS, Microsoft Azure) au lieu de les acheter.
On les pilote par des commandes envoyees a une interface de programmation (**API**).

**Conteneur.** Une boite legere qui contient une application et tout ce dont elle a besoin pour tourner.
Plus leger qu'une machine virtuelle. **Docker** fabrique ces boites, **Kubernetes** les fait tourner a
grande echelle. Une **image** est le moule d'un conteneur.

**Git et GitHub.** Git est un carnet de bord qui garde chaque version de chaque fichier et qui l'a
modifie. GitHub est le site qui heberge ce carnet pour qu'une equipe travaille ensemble. Un **commit** est
une entree dans le carnet. Une **pull request** (PR) est une demande de relecture avant d'accepter des
modifications.

**Pipeline.** Une chaine de montage automatique. A chaque modification du code, une suite d'etapes
s'execute toute seule : verifier, tester, construire, deployer. Si une etape echoue, la chaine s'arrete.

**Secret.** Un mot de passe, une cle, un jeton d'acces. La regle numero un : un secret ne doit jamais
etre ecrit dans le code.

## 2. Le laboratoire : ou tout tourne

### VMware Workstation Pro

- **Ce que c'est.** Le logiciel qui fait tourner nos machines virtuelles sur le portable.
- **Pourquoi lui.** Gratuit, deja installe, et il sait creer plusieurs reseaux virtuels separes, ce dont
  nous avons besoin pour simuler un site d'entreprise avec des zones isolees.
- **Image.** Un immeuble ou chaque appartement est un serveur, avec des couloirs (reseaux) que nous
  dessinons nous-memes.

### Floci

- **Ce que c'est.** Un imitateur d'AWS qui tourne sur le portable. Il repond exactement comme le vrai
  AWS quand on lui demande de creer un reseau, un coffre de stockage ou une fonction, mais rien ne
  quitte la machine et rien n'est facture.
- **Pourquoi lui.** Le projet doit rester a zero euro. Le vrai AWS demande une carte bancaire et peut
  facturer par erreur. L'ancien imitateur gratuit (LocalStack) a ferme son edition gratuite en mars 2026.
  Le guide du professeur autorise explicitement l'emulation locale.
- **Image.** Un simulateur de vol : les commandes sont reelles, l'avion ne decolle pas.

### k3s (Kubernetes leger) et k3d

- **Ce que c'est.** Kubernetes est le chef d'orchestre des conteneurs : il les demarre, les redemarre
  s'ils tombent, les expose sur le reseau. k3s en est une version allegee qui tient sur une seule
  machine virtuelle. k3d est la meme chose en plus petit, a l'interieur de Docker, pour tester sur le
  portable avant d'installer sur la VM.
- **Pourquoi.** Le guide exige une application de demonstration sur un cluster k3s.
- **Image.** Un chef de salle qui place les serveurs (conteneurs) et remplace immediatement celui qui
  s'absente.

### OPNsense

- **Ce que c'est.** Un pare-feu open source, installe dans une machine virtuelle, qui separe le reseau
  des serveurs (LAN) du reseau des donnees et d'Internet.
- **Pourquoi lui.** Gratuit, et il possede une API : nous pouvons lire sa configuration par programme et
  detecter qu'une regle a ete ajoutee a la main (c'est l'un des cinq scenarios de test).
- **Image.** Le gardien a l'entree, avec une liste ecrite de qui peut entrer ou.

### WireGuard

- **Ce que c'est.** Un tunnel chiffre (VPN) entre le site « on-premise » et le site « cloud ». Tout ce qui
  passe dans le tunnel est illisible pour un intrus.
- **Pourquoi lui.** Moderne, simple, rapide, integre a Linux et a OPNsense. Le guide propose WireGuard
  ou IPsec ; WireGuard est bien plus court a configurer et aussi sur.
- **Image.** Un tube blinde entre deux batiments.

### Ubuntu Server

- **Ce que c'est.** Le systeme Linux installe sur nos serveurs virtuels.
- **Pourquoi lui.** Gratuit, tres repandu, et le CIS (une organisation qui publie des recommandations de
  securite) fournit une liste precise de reglages a appliquer pour le durcir.

## 3. Le code d'infrastructure

### Terraform

- **Ce que c'est.** L'outil qui lit nos fichiers de description (« je veux un reseau 10.20.0.0/16, un
  coffre de stockage chiffre, un serveur dans le sous-reseau prive ») et qui cree tout cela dans le
  cloud. Avant d'agir, il montre un **plan** : la liste exacte de ce qu'il va creer, modifier ou
  supprimer. C'est ce plan que nos politiques inspectent.
- **Pourquoi lui.** Standard de l'industrie, impose par le guide, et son plan est lisible par programme.
- **Deux notions importantes.** L'**etat** est le fichier ou Terraform note ce qu'il a cree ; nous le
  stockons dans un coffre distant verrouille pour que deux personnes ne l'ecrasent pas en meme temps.
  Un **module** est un bloc reutilisable (reseau, securite, calcul) que l'on assemble.
- **Image.** Un architecte qui dessine le plan, le montre, attend le feu vert, puis fait construire.

### Ansible

- **Ce que c'est.** Une fois le serveur cree, il faut le configurer : installer des logiciels, regler
  les mots de passe, fermer les portes inutiles. Ansible se connecte a chaque serveur et applique une
  liste de taches ecrite dans des fichiers (les **roles**).
- **Pourquoi lui.** Impose par le guide, sans agent a installer sur les serveurs, et tres lisible.
- **Durcissement CIS Level 1.** Le CIS publie un benchmark : une liste de reglages recommandes. Notre
  role Ansible en applique une centaine (mots de passe, SSH, journaux, pare-feu local). **Lynis**, un
  auditeur gratuit, donne une note avant et apres. Objectif : gagner au moins 30 points.
- **Image.** Un technicien qui suit une check-list identique sur chaque machine, sans jamais oublier
  une ligne.

## 4. La chaine de controle (le pipeline)

### GitHub Actions et le runner

- **Ce que c'est.** GitHub Actions execute automatiquement nos etapes de controle a chaque modification
  du code. Un **runner** est la machine qui execute ces etapes. GitHub en prete gratuitement, mais elles
  ne peuvent pas atteindre notre laboratoire. Nous avons donc aussi un runner a nous, sur le portable,
  dans une zone isolee, pour les etapes qui touchent les serveurs.
- **Pourquoi.** Le depot est deja sur GitHub, et le guide exige un runner isole.
- **Image.** Une chaine de montage avec des postes de controle ; les postes sensibles sont dans une salle
  fermee a cle.

### Les sept etapes, dans l'ordre impose

| Etape | Outil | Ce qu'il fait en une phrase |
|---|---|---|
| 1 | terraform fmt, validate, tflint | Verifie que le code est bien ecrit, coherent et documente |
| 2 | Gitleaks | Cherche des mots de passe ou des cles oublies dans le code et dans tout l'historique |
| 3 | Checkov, Trivy | Compare le code a des centaines d'erreurs de configuration connues |
| 4 | Docker, Trivy, Syft, cosign | Construit l'image de l'application, cherche ses failles connues, dresse la liste de ses composants (SBOM), la signe |
| 5 | OPA et Conftest | Applique nos propres regles au plan Terraform et bloque si une regle est violee |
| 6 | Approbation manuelle | Un humain, autre que l'auteur, dit oui avant la production |
| 7 | terraform apply et tests | Applique exactement le plan approuve, puis verifie que le resultat correspond |

### Gitleaks

- **Ce que c'est.** Un detecteur de secrets. Il reconnait la forme d'une cle AWS, d'un jeton GitHub,
  d'un mot de passe, et refuse le commit.
- **Pourquoi.** Le deuxieme incident de l'audit (cle commitee en clair) et le scenario 1 du guide. Il
  tourne deux fois : sur le poste avant le commit, et dans le pipeline sur tout l'historique.

### Checkov et Trivy

- **Ce que c'est.** Deux scanners. Checkov lit le code Terraform et signale les mauvaises pratiques (par
  exemple un coffre de stockage sans chiffrement). Trivy fait pareil, et sait aussi analyser une image de
  conteneur pour y trouver des failles connues (les **CVE**, des vulnerabilites publiees avec un numero).
- **Pourquoi.** Ils connaissent des centaines de regles que nous n'avons pas a ecrire. Ce sont la
  premiere ligne ; nos propres regles viennent ensuite.

### Syft et cosign

- **Syft** dresse la liste de tous les composants contenus dans une image : c'est le **SBOM** (nomenclature
  logicielle), l'equivalent de la liste des ingredients sur un emballage.
- **cosign** appose une signature electronique sur l'image. Plus tard, Kubernetes refuse toute image qui
  n'a pas ete signee par notre pipeline. Personne ne peut glisser une image modifiee.

### OPA, Rego et Conftest (Policy-as-Code)

- **Ce que c'est.** OPA (Open Policy Agent) est un moteur qui evalue des regles ecrites dans un petit
  langage appele Rego. Conftest est l'outil qui applique ces regles a un fichier, ici le plan Terraform.
  Nous avons ecrit onze regles : « aucun port d'administration ouvert a Internet », « tout stockage est
  chiffre », « toute ressource porte une etiquette », « les preuves sont immuables »...
- **Pourquoi.** Les scanners generiques ne connaissent pas les exigences de notre entreprise. Avec Rego,
  nous ecrivons nos propres exigences, chacune citant le controle ISO 27001 ou CIS qu'elle met en oeuvre,
  et chacune livree avec un test « doit passer » et un test « doit bloquer ».
- **Image.** Le reglement interieur de la banque, traduit en regles qu'une machine verifie en une
  seconde, a chaque changement.

### Kyverno

- **Ce que c'est.** Le meme principe, mais a l'interieur de Kubernetes. Kyverno est un controleur
  d'admission : avant qu'un conteneur ne demarre, il verifie la demande et refuse par exemple un
  conteneur **privilegie** (qui aurait tous les droits sur la machine) ou une image non signee.
- **Pourquoi.** Impose par le guide (Kyverno ou Gatekeeper) ; Kyverno est plus leger et ses regles sont
  lisibles. C'est lui qui bloque le scenario 5.

### HashiCorp Vault

- **Ce que c'est.** Un coffre-fort pour les secrets. Il fait trois choses importantes pour nous :
  1. le pipeline s'identifie aupres de Vault avec un jeton temporaire fourni par GitHub (OIDC), donc
     aucun mot de passe n'est stocke nulle part ;
  2. il fabrique des identifiants de base de donnees a la demande, valables une heure, puis les detruit ;
  3. il les depose directement dans le conteneur de l'application, sans qu'ils apparaissent dans les
     fichiers.
- **Pourquoi.** Impose par le guide, et c'est la reponse definitive a l'incident « cle commitee » : il n'y
  a plus de cle a commettre.
- **Image.** Un coffre qui fabrique des cles a usage unique et qui tient le registre de qui les a demandees.

## 5. La supervision et la gouvernance

### Prometheus, Loki, Grafana, Alertmanager

- **Prometheus** collecte des chiffres (mesures) sur chaque machine toutes les quinze secondes :
  processeur, memoire, etat du tunnel.
- **Loki** collecte les journaux (les lignes de texte que chaque programme ecrit quand il fait quelque
  chose).
- **Grafana** affiche tout cela dans des tableaux de bord : etat du tunnel VPN, trafic bloque par le
  pare-feu, sante des serveurs, resultats du pipeline, et notre tableau de conformite.
- **Alertmanager** envoie une alerte (e-mail ou message) quand un seuil est franchi, par exemple quand
  une derive est detectee.
- **Pourquoi.** Imposes par le guide ; ce sont les standards gratuits de l'observabilite.

### Detection de derive et fonctions serverless (AWS Lambda sur Floci)

- **Derive.** Quand la realite ne correspond plus au code, parce que quelqu'un a modifie un serveur ou
  une regle de pare-feu a la main. Troisieme incident de l'audit, scenario 4 du guide.
- **Fonction serverless.** Un petit programme que le cloud execute a la demande, sans serveur a gerer.
  La notre s'appelle « drift-detector » : toutes les dix minutes, elle demande a Terraform « y a-t-il un
  ecart ? » et compare la configuration du pare-feu a la version de reference. Si oui, alerte en moins de
  quinze minutes.
- **Pourquoi serverless.** Yasser souhaitait integrer cette technologie, elle correspond bien a une tache
  planifiee et courte, et elle est gratuite sur l'emulateur.

### Ollama (assistance par intelligence artificielle)

- **Ce que c'est.** Un logiciel qui fait tourner un modele de langage (comme ChatGPT, en beaucoup plus
  petit) sur le portable, sans connexion a un service externe.
- **Ce qu'il fait chez nous.** Quand le pipeline trouve des problemes, le modele les explique en francais
  clair dans la pull request et propose une correction. Quand une derive est detectee, il classe si elle
  est grave ou cosmetique.
- **Ce qu'il ne fait pas.** Il ne decide jamais de bloquer ou d'approuver. Les decisions restent
  deterministes (OPA, Kyverno, un humain). Aucune donnee ne sort du laboratoire.

### GRC as code : catalogue de controles, registre des risques, preuves

- **GRC** signifie gouvernance, risque et conformite : la partie qui repond a l'auditeur et au
  regulateur.
- **Catalogue de controles.** Un fichier qui liste nos 21 controles de securite et, pour chacun, l'article
  ISO/IEC 27001, la recommandation CIS, le controle NIST et la mesure DNSSI ou l'article de la loi 05-20
  qu'il satisfait. La matrice demandee par le guide est generee automatiquement a partir de ce fichier.
- **Registre des risques.** Les 11 risques identifies (les trois incidents, les cinq scenarios, et
  d'autres), notes en vraisemblance et impact, avec le risque restant apres nos controles.
- **Modele STRIDE.** Une methode pour lister les menaces sur la chaine elle-meme (usurpation,
  falsification, repudiation, divulgation, deni de service, elevation de privileges) : 17 menaces et leurs
  contre-mesures.
- **Preuves.** A chaque execution du pipeline, tous les rapports sont rassembles, horodates, haches
  (empreinte numerique) et signes, puis deposes dans un coffre de stockage verrouille ou rien ne peut etre
  modifie pendant un an. C'est ce qu'un auditeur veut voir.

## 6. Les cinq scenarios de test du guide

| Scenario | Ce que nous injectons volontairement | Qui doit le bloquer |
|---|---|---|
| S1 | Une fausse cle d'acces cloud dans un commit | Gitleaks, sur le poste puis dans le pipeline |
| S2 | Une regle ouvrant le port 22 a tout Internet | Checkov puis notre politique Rego |
| S3 | Une image de conteneur avec une faille critique connue | Trivy a l'etape 4 |
| S4 | Une regle de pare-feu modifiee a la main hors du code | La fonction de detection de derive, alerte en moins de 15 minutes |
| S5 | Un conteneur privilegie | Kyverno et la securite integree de Kubernetes |

## 7. Petit lexique

| Mot | Sens simple |
|---|---|
| API | Une facon pour deux programmes de se parler |
| CIDR, 10.20.0.0/16 | Une plage d'adresses IP ; le /16 indique la taille de la plage |
| CVE | Une faille de securite publiee avec un numero |
| Durcissement | Fermer tout ce qui n'est pas indispensable sur un serveur |
| IaC | Infrastructure as Code, l'infrastructure decrite dans des fichiers |
| OIDC | Une facon de prouver son identite avec un jeton temporaire, sans mot de passe |
| Plan Terraform | La liste de ce que Terraform va faire, avant de le faire |
| Pod | La plus petite unite dans Kubernetes, un ou plusieurs conteneurs ensemble |
| SBOM | La liste des composants d'un logiciel |
| SSH | La porte d'administration a distance d'un serveur (port 22) |
| TLS, HTTPS | Le chiffrement des echanges sur le web (le cadenas du navigateur) |
| VPC | Un reseau prive dans le cloud |

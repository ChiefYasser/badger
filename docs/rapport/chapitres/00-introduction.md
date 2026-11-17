# Introduction generale

Brouillon (semaine 6). Volume cible : 2 a 3 pages.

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

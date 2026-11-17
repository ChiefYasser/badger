# Conclusion generale et perspectives

Brouillon (semaine 6). Volume cible : 2 a 3 pages. A completer avec les mesures finales du laboratoire.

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

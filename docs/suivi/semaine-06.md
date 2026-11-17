# Compte rendu hebdomadaire : semaine 06

Periode : du lundi 21 au dimanche 27 decembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

## 1. Objectifs de la semaine

- Seconde execution des cinq scenarios en laboratoire complet et rapport final des scenarios.
- Deploiement complet depuis un poste vierge par une seule commande, teste par l'autre membre.
- Rapport de PFA (40 a 50 pages, IEEE), support de soutenance, captures d'ecran, annexes.
- Remise du PDF unique `PFA-5IIR-SecureIaC-LAGRINI-NMAR-Rapport.pdf` avant le 27 decembre 18h00.

## 2. Travail realise

### Membre A (LAGRINI)

| Element | Emplacement | Etat |
|---|---|---|
| `make bootstrap` : outillage, emulateur, tests des politiques, lab, k3d, serverless, preuves, en une commande | `scripts/setup/bootstrap.sh` | fait, a faire executer par le membre B sur un poste vierge |
| Rapport complet : chapitres 1 a 3 developpes (referentiels, STRIDE, registre, zones, politiques, resultats), assemblage Markdown, Word avec table des matieres, figures, blocs de code, export PDF | `docs/rapport/chapitres/`, `scripts/docs/assemble-report.py`, `scripts/docs/md2docx.py`, `docs/rapport/PFA-5IIR-SecureIaC-LAGRINI-NMAR-Rapport.pdf` | fait, 45 pages de corps et 30 pages d'annexes |
| Support de soutenance (quinze diapositives, schemas, resultats) | `docs/rapport/BADGER-Soutenance.pptx` | fait, premiere version |
| Rapport des scenarios regenere avec les dernieres executions, fiche d'incident S4 et rapport de derive archives | `tests/resultats/scenarios/rapport.md`, `tests/resultats/incidents/` | fait pour le poste (5 sur 5), a completer en laboratoire |
| Relecture croisee des chapitres 1 a 3, verification des references IEEE et des dates de consultation | `docs/rapport/` | en cours |

### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| `make bootstrap` sur un poste vierge (ou un second utilisateur WSL), duree et resultat notes | `tests/resultats/bootstrap-*.log` | a faire |
| Scenarios S1 a S5 rejoues en laboratoire complet, delai de derive mesure | `tests/resultats/scenarios/` | a faire |
| Scores Lynis avant et apres, captures des tableaux de bord et des alertes pour le chapitre 3 | `tests/resultats/cis/`, `docs/architecture/captures/` | a faire |
| Relecture du rapport, chapitre 2 (architecture reseau, pare-feu, VPN) | `docs/rapport/` | a faire |

## 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Le bootstrap couvre la partie emulee et le cluster de test, pas les VMs | Les VMs exigent une installation d'appliance (OPNsense) et des telechargements de 600 Mo ; la procedure est documentee et scriptee (Terraform `vmware`), mais une execution « une commande » sur un poste vierge n'est pas realiste en soutenance |
| Rapport assemble depuis les chapitres Markdown versionnes | Une seule source, relue par pull request, generee en Word puis exportee en PDF par Word (table des matieres, numerotation) |

## 4. Difficultes rencontrees et solutions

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

## 5. Indicateurs

| Indicateur | Cible | Etat |
|---|---|---|
| Scenarios detectes et bloques | 5 sur 5 | 5 sur 5 sur le poste (S1 3 s, S2 453 s, S3 30 s, S4 2 s, S5 moins de 1 s), laboratoire a confirmer |
| Secrets en clair dans l'historique | 0 | 0 |
| Delai de detection de derive | < 15 min | planification 10 min, 2 s a l'execution (S4), fiche d'incident en 61 s |
| Politiques testees | 10 | 14 |
| Score CIS | +30 | a mesurer |
| Reproductibilite | une commande | `make bootstrap` |

## 6. Soutenance

Semaine du 4 janvier 2027. Repartition prevue : contexte, problematique et architecture (LAGRINI),
laboratoire, reseau, supervision et scenarios (NMAR), demonstration en direct : pull request avec
regle SSH ouverte bloquee par la politique, pod privilegie refuse, alerte de derive, puis conclusion
commune. Chaque membre doit pouvoir expliquer n'importe quelle partie.

## 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'assemblage du rapport, le script de bootstrap et le
support de soutenance, sous relecture du binome. Detail dans `docs/rapport/annexe-ia.md`.

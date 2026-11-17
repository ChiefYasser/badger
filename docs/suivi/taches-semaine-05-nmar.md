# Taches de la semaine 05 pour Yasser NMAR (membre B)

Duree estimee : 2 h. Branche : `s05/nmar-scenarios`. Prerequis : laboratoire complet (semaines 1 a 4).

## 1. Scenario S4 en laboratoire (40 min)

```bash
export OPNSENSE_API_KEY=... OPNSENSE_API_SECRET=... OPNSENSE_URL=https://10.10.10.1
bash tests/scenarios/s4-firewall-drift.sh
```

Le script ajoute une regle sans prefixe `badger:` par l'API, lance la comparaison, puis supprime la
regle. Ensuite, pour mesurer le delai reel en exploitation : ajouter une regle a la main dans
l'interface web d'OPNsense, noter l'heure, attendre l'execution planifiee du workflow `drift`
(toutes les 10 minutes, onglet Actions) et l'alerte `ConfigurationDriftDetected` dans Alertmanager.
Noter l'heure de l'alerte : le delai doit etre inferieur a 15 minutes. Supprimer la regle.

Captures : `s05-s4-regle-manuelle.png`, `s05-s4-alerte.png`, `s05-s4-incident-enrichi.png`
(fichier `incidents/...json` dans le bucket de preuves : `aws --endpoint-url http://localhost:4566 s3 ls s3://badger-lab-evidence/incidents/`).

## 2. Scenarios S2, S3, S5 depuis le laboratoire (30 min)

```bash
export KUBECONFIG=~/.kube/badger-k3s-cloud.yaml
bash tests/scenarios/s5-privileged-pod.sh      # refus Kyverno sur k3s-cloud
bash tests/scenarios/s2-ssh-open.sh
bash tests/scenarios/s3-vulnerable-image.sh
python3 scripts/grc/scenarios-report.py
```

## 3. Commentaire IA dans une pull request (20 min)

Ouvrir une petite pull request de test (par exemple une modification de commentaire dans un module
Terraform) et verifier le commentaire « Assistance IA locale » poste par le job `ai-triage`. Capture :
`s05-ia-commentaire-pr.png`. Noter la latence affichee : elle sert a l'analyse critique du chapitre 3.

## 4. Commit (10 min)

```bash
git add tests/resultats/scenarios/ docs/architecture/captures/s05-*.png
git commit -m "s05: scenarios en laboratoire, delai de derive mesure, commentaire IA verifie"
git push -u origin s05/nmar-scenarios
```

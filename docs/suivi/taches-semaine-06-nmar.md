# Taches de la semaine 06 pour Yasser NMAR (membre B)

Duree estimee : 4 h. Branche : `s06/nmar-validation`. Derniere semaine : tout ce qui est mesure ici
entre dans le chapitre 3 et dans la soutenance.

## 1. Reproductibilite (45 min)

Sur un poste vierge (ou un nouvel utilisateur WSL2 : `wsl --install -d Ubuntu-24.04` puis clone du
depot) :

```bash
time make bootstrap 2>&1 | tee ~/bootstrap.txt
```

Noter la duree totale et les eventuelles erreurs dans `docs/suivi/semaine-06.md` (section 4). Copier
le journal `tests/resultats/bootstrap-*.log` dans le depot.

## 2. Scenarios en laboratoire complet (60 min)

```bash
export KUBECONFIG=~/.kube/badger-k3s-cloud.yaml
export OPNSENSE_API_KEY=... OPNSENSE_API_SECRET=... OPNSENSE_URL=https://10.10.10.1
make scenarios
```

Puis la mesure reelle du delai de derive (S4) : regle manuelle dans l'interface OPNsense, heure
notee, attente de l'alerte `ConfigurationDriftDetected`, heure de l'alerte notee, regle supprimee.
Ajouter les deux heures dans `tests/resultats/scenarios/S4-mesure-laboratoire.json` :

```json
{"scenario": "S4", "injection_manuelle": "2026-12-22T10:00:00Z", "alerte": "2026-12-22T10:08:30Z", "delai_secondes": 510}
```

## 3. Scores CIS (20 min)

```bash
cd infra/ansible && ansible-playbook lynis.yml -e phase=apres
```

Verifier que chaque `tests/resultats/cis/<hote>-apres.json` depasse `<hote>-avant.json` d'au moins
30 points. Sinon, relever les suggestions Lynis et les traiter ou les justifier dans le rapport.

## 4. Captures pour le rapport (45 min)

Toutes dans `docs/architecture/captures/`, lisibles a l'impression (fenetre agrandie, zoom 125 %) :

| Fichier | Contenu |
|---|---|
| `s06-pr-bloquee-s2.png` | pull request avec l'etape 5 en echec sur la politique CTL-NET-01 |
| `s06-pr-ia.png` | commentaire de l'assistance IA sur la meme pull request |
| `s06-approbation.png` | issue d'approbation de production avec le commentaire « approved » |
| `s06-grafana-conformite.png` | tableau de bord de conformite |
| `s06-grafana-derive.png` | tableau de bord pare-feu avec l'alerte de derive |
| `s06-vault-creds.png` | `vault read database/creds/badger-app` (mot de passe masque) |
| `s06-kyverno-refus.png` | refus du pod privilegie sur k3s-cloud |
| `s06-lynis.png` | scores Lynis avant et apres |

## 5. Rapport et remise (90 min)

1. Relire le chapitre 2 (reseau, pare-feu, VPN, VMs) et corriger ce qui ne correspond pas au
   laboratoire reel. Ajouter les captures et les mesures au chapitre 3.
2. `python3 scripts/docs/assemble-report.py` (Markdown et Word, table des matieres et figures incluses),
   puis sous Windows `powershell -ExecutionPolicy Bypass -File scripts/docs/export-pdf.ps1` qui met a
   jour la table des matieres et ecrit `PFA-5IIR-SecureIaC-LAGRINI-NMAR-Rapport.pdf` dans
   `docs/rapport/`. Relire le PDF page par page avant la remise.
3. Deposer le PDF sur la plateforme de l'ecole et dans le depot avant le dimanche 27 decembre 18h00.

```bash
git add tests/resultats/ docs/architecture/captures/ docs/rapport/
git commit -m "s06: validation en laboratoire, captures, rapport final"
git push -u origin s06/nmar-validation
```

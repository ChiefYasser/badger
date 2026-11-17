# Parametres GitHub appliques par l'API

| Fichier | Usage | Prerequis |
|---|---|---|
| `protection-main.json` | Protection de `main` : pull request et une approbation obligatoires, verifications de statut, pas de force push ni suppression | GitHub Pro (Student Pack) ou depot public |
| `environment-production.json` | Environnement `production` : relecteurs obligatoires (binome, auto-approbation interdite), branches protegees seulement | GitHub Pro |

```bash
REPO=abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR
gh api -X PUT "repos/${REPO}/branches/main/protection" --input scripts/github/protection-main.json
gh api -X PUT "repos/${REPO}/environments/production" --input scripts/github/environment-production.json
```

Les identifiants numeriques des relecteurs : `gh api users/ChiefYasser --jq .id` et `gh api users/abedellah --jq .id`.

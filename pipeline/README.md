# Pipeline CI/CD

La definition complete se trouve dans `.github/workflows/` : `ci.yml` (etapes 1 a 5, sur pull request et sur main) et `deploy.yml` (etapes 6 et 7, apres succes de `ci` sur main, ou a la demande). Ce dossier contient les scripts appeles par les
workflows et la documentation du pipeline.

## Etapes (ordre impose par le cahier des charges)

| Etape | Outils | Runner | Semaine |
|---|---|---|---|
| 1. Syntaxe et style | terraform fmt, terraform validate, tflint | GitHub | 1 |
| 2. Detection de secrets | Gitleaks sur le code et l'historique | GitHub | 1 |
| 3. Analyse statique IaC | Checkov, Trivy (mode configuration) | GitHub | 1 |
| 4. Construction et scan des images | Docker build, Trivy image, Syft (SBOM SPDX), cosign | GitHub | 2 |
| 5. Politiques sur le plan Terraform | terraform plan en JSON, Conftest (OPA) | auto-heberge (zone Z6) | 2 |
| 6. Approbation manuelle | Issue GitHub (action manual-approval, approbateur autre que l'auteur) ; relecteurs d'environnement natifs des que GitHub Pro est actif | GitHub | 3 |
| 7. Deploiement et verification | terraform apply du plan approuve, `pipeline/scripts/post-deploy-tests.sh` | auto-heberge | 3 |
| Preuves | `pipeline/scripts/evidence-bundle.sh` : lot hache, signe par cosign, archive dans S3 verrouille ; verifie par la fonction evidence-collector | auto-heberge | 4 et 5 |
| Assistance IA | `pipeline/scripts/ai-triage.py` : explication des constats par Ollama en commentaire de pull request, sans pouvoir de blocage | auto-heberge | 5 |
| Derive | `drift.yml` toutes les 10 min : `terraform plan -detailed-exitcode`, comparaison OPNsense, metriques, alerte SNS ; fonction drift-detector cote cloud | auto-heberge | 5 |
| Metriques | `pipeline/scripts/push-metrics.py` vers le Pushgateway (resultat, violations, conformite) | auto-heberge | 4 |

## Securite du pipeline

- Branche `main` protegee, revue obligatoire, historique non reinscriptible.
- `permissions:` minimales dans chaque workflow, elargies job par job (CTL-CI-02).
- Les etapes qui touchent le laboratoire s'executent sur un runner dedie, etiquette `badger-lab`,
  installe dans WSL2 en zone Z6 (CTL-CI-03).
- Authentification a Vault par OIDC GitHub, sans secret statique (CTL-SEC-01).

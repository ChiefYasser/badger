# Tests et resultats

```
tests/
├── scenarios/      # les 5 scenarios de non-conformite du cahier des charges (scripts d'injection et de mesure)
└── resultats/
    ├── gitleaks/   # rapports SARIF de detection de secrets
    ├── checkov/    # rapports SARIF d'analyse statique IaC
    ├── trivy/      # rapports SARIF (configuration et images) et SBOM
    ├── cis/        # scores Lynis avant et apres durcissement
    ├── preuves/    # lots de preuves horodates et signes par execution du pipeline
    └── scenarios/  # horodatages injection / detection / correction par scenario
```

| Scenario | Non-conformite injectee | Detection attendue | Controle |
|---|---|---|---|
| S1 | Commit d'une cle d'acces cloud factice | Gitleaks en pre-commit puis en etape 2, pipeline bloque | CTL-SEC-01 |
| S2 | Groupe de securite ouvrant 22/tcp a 0.0.0.0/0 | Checkov en etape 3 et politique Rego en etape 5, pipeline bloque | CTL-NET-01 |
| S3 | Image de conteneur avec une vulnerabilite critique connue | Trivy en etape 4, pipeline bloque | CTL-K8S-02 |
| S4 | Modification manuelle d'une regle de pare-feu hors du code | Detection de derive en moins de 15 minutes, alerte | CTL-DRF-01 |
| S5 | Deploiement d'un pod en mode privilegie | Refus d'admission Kyverno, journal d'audit | CTL-K8S-01 |

Les scripts de scenario sont livres en semaine 5 et rejoues en semaine 6.

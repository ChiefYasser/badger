# Catalogue des politiques (Policy-as-Code)

Les politiques sont ecrites en Rego (Open Policy Agent) et evaluees par Conftest sur le plan Terraform au
format JSON (etape 5 du pipeline) et par Kyverno a l'admission dans k3s.

```
policies/
├── terraform/            # politiques Rego sur le plan Terraform (tfplan.json)
│   ├── lib/              # fonctions communes (acces aux ressources du plan)
│   ├── <politique>.rego  # une regle par fichier, metadonnees normatives en tete
│   └── <politique>_test.rego  # test positif (conforme) et test negatif (violation)
├── kubernetes/           # politiques Kyverno (ClusterPolicy) et leurs tests kyverno-cli
└── fixtures/             # plans et manifestes d'exemple utilises par les tests
```

Chaque politique porte un bloc de metadonnees :

```rego
# METADATA
# title: Ports d'administration fermes a Internet
# description: Aucun groupe de securite n'autorise 22, 3389 ou 5432 depuis 0.0.0.0/0.
# custom:
#   controle: CTL-NET-01
#   severite: critique
#   iso27001: ["A.8.20", "A.8.21"]
#   cis: ["CIS AWS Foundations v3.0 5.2"]
```

Le script `scripts/grc/check-policy-metadata.py` verifie que chaque politique possede un controle, un
test positif et un test negatif (controle CTL-GOV-01). Les dix politiques sont livrees en semaine 2.

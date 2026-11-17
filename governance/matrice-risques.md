# Registre des risques

Document genere par `scripts/grc/generate-matrix.py` a partir de `governance/risques.yaml`.

| Risque | Titre | STRIDE | V | I | Criticite | Controles | Validation | V res. | I res. | Crit. res. | Proprietaire |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | Exposition d'un port d'administration a Internet | Elevation of privilege, Information disclosure | 4 | 4 | 16 | CTL-NET-01, CTL-DRF-01, CTL-GOV-02 | S2 | 1 | 3 | 3 | LAGRINI |
| R02 | Fuite d'un secret dans le depot de code | Information disclosure, Spoofing | 3 | 4 | 12 | CTL-SEC-01, CTL-SEC-02, CTL-CI-02 | S1 | 1 | 2 | 2 | LAGRINI |
| R03 | Derive de configuration non detectee | Tampering, Repudiation | 4 | 3 | 12 | CTL-DRF-01, CTL-LOG-02, CTL-GOV-02 | S4 | 2 | 2 | 4 | NMAR |
| R04 | Deploiement d'une image vulnerable | Tampering, Elevation of privilege | 3 | 3 | 9 | CTL-K8S-02, CTL-GOV-02 | S3 | 1 | 3 | 3 | LAGRINI |
| R05 | Evasion de conteneur par pod privilegie | Elevation of privilege | 2 | 4 | 8 | CTL-K8S-01 | S5 | 1 | 3 | 3 | NMAR |
| R06 | Compromission du pipeline CI/CD | Tampering, Spoofing, Elevation of privilege | 2 | 4 | 8 | CTL-CI-01, CTL-CI-02, CTL-CI-03 | - | 1 | 3 | 3 | LAGRINI |
| R07 | Donnees au repos non chiffrees | Information disclosure | 2 | 3 | 6 | CTL-CRY-01 | - | 1 | 2 | 2 | NMAR |
| R08 | Interception du trafic inter-sites | Information disclosure, Tampering | 2 | 4 | 8 | CTL-NET-04, CTL-LOG-02 | - | 1 | 3 | 3 | NMAR |
| R09 | Systemes non durcis | Elevation of privilege | 3 | 3 | 9 | CTL-HRD-01 | - | 1 | 3 | 3 | NMAR |
| R10 | Perte ou falsification des preuves d'audit | Repudiation, Tampering | 2 | 3 | 6 | CTL-GOV-01, CTL-GOV-02 | S1, S2, S3, S4, S5 | 1 | 2 | 2 | LAGRINI |
| R11 | Fuite de donnees vers l'assistant IA | Information disclosure | 2 | 3 | 6 | CTL-SEC-01 | - | 1 | 1 | 1 | LAGRINI |

## Cartographie avant et apres traitement

| Risque | Criticite initiale | Criticite residuelle | Reduction |
|---|---|---|---|
| R01 | 16 | 3 | 13 |
| R02 | 12 | 2 | 10 |
| R03 | 12 | 4 | 8 |
| R04 | 9 | 3 | 6 |
| R05 | 8 | 3 | 5 |
| R06 | 8 | 3 | 5 |
| R07 | 6 | 2 | 4 |
| R08 | 8 | 3 | 5 |
| R09 | 9 | 3 | 6 |
| R10 | 6 | 2 | 4 |
| R11 | 6 | 1 | 5 |

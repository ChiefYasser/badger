# Matrice de correspondance des controles

Document genere par `scripts/grc/generate-matrix.py` a partir de `governance/controls.yaml`.
Ne pas modifier a la main.

## 1. Controles et referentiels

| Controle | Titre | Type | ISO/IEC 27001:2022 Annexe A | CIS Benchmarks / Controls | NIST SP 800-53 rev5 | DNSSI (DGSSI) | Loi n° 05-20 | Scenarios | Statut |
|---|---|---|---|---|---|---|---|---|---|
| CTL-NET-01 | Ports d'administration fermes a Internet | preventif | A.8.20<br>A.8.21<br>A.8.22 | CIS AWS Foundations v3.0 5.2<br>CIS AWS Foundations v3.0 5.3 | SC-7<br>AC-17 | Mesure 9 Securite des reseaux | Art. 7 mesures techniques de securite | S2 | implemente |
| CTL-NET-02 | Absence d'exposition publique non justifiee | preventif | A.8.20<br>A.5.14 | CIS AWS Foundations v3.0 2.1.4<br>CIS AWS Foundations v3.0 5.6 | AC-3<br>SC-7 | Mesure 9 Securite des reseaux | - | - | implemente |
| CTL-NET-03 | Groupe de securite par defaut sans regle | preventif | A.8.20 | CIS AWS Foundations v3.0 5.4 | SC-7(5) | - | - | - | implemente |
| CTL-NET-04 | Tunnel inter-sites chiffre et supervise | preventif | A.8.24<br>A.8.21 | CIS Controls v8 12.6 | SC-8<br>SC-12 | Mesure 10 Cryptographie | Art. 7 | - | implemente |
| CTL-CRY-01 | Chiffrement au repos obligatoire | preventif | A.8.24 | CIS AWS Foundations v3.0 2.1.1<br>CIS AWS Foundations v3.0 2.2.1 | SC-28<br>SC-13 | Mesure 10 Cryptographie | - | - | implemente |
| CTL-LOG-01 | Journalisation activee sur les ressources reseau et stockage | detectif | A.8.15<br>A.8.16 | CIS AWS Foundations v3.0 3.7 | AU-2<br>AU-12 | Mesure 8 Journalisation | Art. 7 tracabilite | - | implemente |
| CTL-LOG-02 | Collecte centralisee des metriques et des journaux | detectif | A.8.16 | CIS Controls v8 8.2<br>CIS Controls v8 8.9 | SI-4<br>AU-6 | Mesure 8 Journalisation | - | S4 | implemente |
| CTL-IAM-01 | Moindre privilege des roles IAM | preventif | A.5.15<br>A.8.2<br>A.8.3 | CIS AWS Foundations v3.0 1.16 | AC-6<br>AC-6(1) | Mesure 6 Controle d'acces | - | - | implemente |
| CTL-IAM-02 | Etiquetage obligatoire des ressources | preventif | A.5.9<br>A.5.12 | CIS Controls v8 1.1 | CM-8 | Mesure 2 Gestion des biens | - | - | implemente |
| CTL-SEC-01 | Aucun secret statique dans le code ni dans la CI | preventif | A.8.4<br>A.5.17<br>A.8.28 | CIS Controls v8 16.1<br>CIS Controls v8 16.12 | IA-5<br>SA-11 | Mesure 6 Controle d'acces | Art. 7 | S1 | implemente |
| CTL-SEC-02 | Identifiants de base de donnees dynamiques et a duree limitee | preventif | A.5.17<br>A.8.5 | CIS Controls v8 5.2 | IA-5(1)<br>AC-2(3) | Mesure 6 Controle d'acces | - | - | implemente |
| CTL-K8S-01 | Interdiction des conteneurs privilegies | preventif | A.8.9<br>A.8.2 | CIS Kubernetes Benchmark v1.9 5.2.1<br>CIS Kubernetes Benchmark v1.9 5.2.2 | CM-7<br>AC-6 | - | - | S5 | implemente |
| CTL-K8S-02 | Images de conteneurs scannees et sans vulnerabilite critique | preventif | A.8.8<br>A.8.29 | CIS Controls v8 16.4<br>CIS Controls v8 7.1 | RA-5<br>SA-10 | Mesure 11 Gestion des vulnerabilites | - | S3 | implemente |
| CTL-CI-01 | Approbation manuelle avant production | preventif | A.8.32<br>A.8.31 | CIS Controls v8 4.1 | CM-3<br>CM-5 | Mesure 4 Gestion des changements | - | - | implemente |
| CTL-CI-02 | Jetons a privileges minimaux | preventif | A.5.15<br>A.8.2 | CIS Software Supply Chain 1.3 | AC-6 | - | - | - | implemente |
| CTL-CI-03 | Runner isole et branche principale protegee | preventif | A.8.31<br>A.8.32 | CIS Software Supply Chain 1.1<br>CIS Software Supply Chain 2.x | CM-5<br>SA-15 | - | - | - | implemente |
| CTL-HRD-01 | Durcissement CIS Level 1 des systemes Linux | preventif | A.8.9 | CIS Ubuntu Linux 24.04 Benchmark Level 1 | CM-6<br>CM-7 | Mesure 7 Securite des systemes | - | - | implemente |
| CTL-HRD-02 | Instances cloud durcies : IMDSv2, volumes chiffres, supervision detaillee | preventif | A.8.9<br>A.5.17 | CIS AWS Foundations v3.0 5.6 | CM-6<br>IA-5 | Mesure 7 Securite des systemes | - | - | implemente |
| CTL-GOV-01 | Chaque politique est testee et reliee a une exigence | detectif | A.5.36<br>A.8.29 | CIS Controls v8 16.x | CA-2<br>SA-11 | - | - | - | implemente |
| CTL-GOV-02 | Preuves horodatees, immuables et signees | detectif | A.5.33<br>A.8.15 | CIS Controls v8 8.x | AU-9<br>AU-10 | Mesure 8 Journalisation | Art. 7 tracabilite<br>Art. 15 audits | S1<br>S2<br>S3<br>S4<br>S5 | implemente |
| CTL-DRF-01 | Detection de derive en moins de 15 minutes | detectif | A.8.9<br>A.8.16 | CIS Controls v8 4.2 | CM-3(7)<br>SI-7 | Mesure 4 Gestion des changements | Art. 7 | S4 | implemente |

## 2. Mise en oeuvre et preuves

| Controle | Exigence verifiable | Mise en oeuvre | Preuve |
|---|---|---|---|
| CTL-NET-01 | Aucun groupe de securite ni regle de pare-feu n'autorise 22/tcp, 3389/tcp ou 5432/tcp depuis 0.0.0.0/0 ou ::/0. | Politique Rego policies/terraform/sg_no_admin_from_internet.rego<br>Regles OPNsense gerees par Ansible (infra/ansible/roles/opnsense_rules) | Resultat Conftest (JSON) dans le lot de preuves ; export config OPNsense |
| CTL-NET-02 | Aucune ressource de donnees (bucket, base, instance privee) n'est accessible publiquement ; les sous-reseaux prives n'attribuent pas d'IP publique. | Module Terraform network (map_public_ip_on_launch = false)<br>Politique Rego policies/terraform/s3_no_public_access.rego<br>Politique Rego policies/terraform/ec2_no_public_ip.rego | Plan Terraform et resultat Conftest |
| CTL-NET-03 | Le groupe de securite par defaut de chaque VPC n'autorise aucun flux. | Module Terraform network (aws_default_security_group sans regle)<br>Politique Rego policies/terraform/default_sg_empty.rego | Plan Terraform et resultat Conftest |
| CTL-NET-04 | Tout flux entre le site on-premise et le site cloud transite par WireGuard ; l'etat du tunnel est supervise avec alerte en cas de coupure. | Configuration WireGuard infra/network/wireguard (cles hors Git)<br>Tableau de bord Grafana vpn-status, alerte WireGuardHandshakeStale | Export de configuration, capture Grafana, regle d'alerte versionnee |
| CTL-CRY-01 | Tous les volumes EBS, buckets S3 et groupes de journaux sont chiffres (KMS ou AES-256). | Politique Rego policies/terraform/encryption_at_rest.rego<br>Module Terraform security (cle KMS, buckets chiffres) | Resultat Conftest, rapport Checkov |
| CTL-LOG-01 | Les journaux de flux VPC et les journaux d'acces S3 sont actives, avec une retention d'au moins 30 jours. | Module Terraform network (aws_flow_log, retention 90 jours)<br>Politique Rego policies/terraform/logging_enabled.rego | Plan Terraform, resultat Conftest |
| CTL-LOG-02 | Les deux sites, le pare-feu et le VPN envoient metriques (Prometheus) et journaux (Loki) a la plateforme de supervision. | Stack monitoring/ (kube-prometheus-stack, Loki, Alloy)<br>Roles Ansible node_exporter et alloy | Captures Grafana, cibles Prometheus a l'etat UP |
| CTL-IAM-01 | Aucune politique IAM n'accorde Action:* sur Resource:* ; les roles du pipeline et des fonctions sont limites a leurs ressources. | Politique Rego policies/terraform/iam_no_wildcard.rego<br>Roles IAM des modules compute et serverless | Resultat Conftest |
| CTL-IAM-02 | Toute ressource porte les etiquettes Project, Environment, Owner, DataClassification, ManagedBy. | default_tags du fournisseur Terraform<br>Politique Rego policies/terraform/mandatory_tags.rego | Resultat Conftest |
| CTL-SEC-01 | Aucun secret dans l'historique Git ; le pipeline s'authentifie aupres de Vault par OIDC GitHub, sans jeton stocke. | Gitleaks en pre-commit et en etape 2 du pipeline<br>Methode d'authentification Vault jwt (infra/vault/auth-github-oidc.hcl) | Rapport Gitleaks SARIF, configuration Vault versionnee |
| CTL-SEC-02 | Les identifiants PostgreSQL sont generes par Vault avec un TTL d'au plus 1 h et revoques automatiquement. | Moteur database de Vault (infra/vault/database-postgres.hcl)<br>Vault Agent Injector dans k3s | Journal d'audit Vault, demonstration de rotation |
| CTL-K8S-01 | Aucun pod ne peut s'executer avec privileged: true ni hostPID, hostNetwork, hostIPC. | Politique Kyverno policies/kubernetes/disallow-privileged.yaml (enforce)<br>Politique Rego policies/kubernetes/no_privileged.rego (controle en CI) | Refus d'admission journalise, rapport Kyverno |
| CTL-K8S-02 | Toute image deployee a ete construite par le pipeline, scannee par Trivy (aucune CRITICAL) et accompagnee d'un SBOM. | Etape 4 du pipeline (Trivy, Syft)<br>Politique Kyverno require-signed-images (images provenant du registre du projet) | Rapport Trivy SARIF, SBOM SPDX, attestation cosign |
| CTL-CI-01 | Aucun apply en production sans approbation d'un second membre dans l'environnement GitHub protege. | Environnement GitHub production avec relecteurs obligatoires<br>Etape 6 du pipeline | Journal d'approbation GitHub dans le lot de preuves |
| CTL-CI-02 | Chaque job declare des permissions GITHUB_TOKEN minimales ; aucun jeton a longue duree n'est stocke. | Bloc permissions dans chaque workflow<br>OIDC vers Vault | Fichiers de workflow versionnes |
| CTL-CI-03 | Les etapes avec acces au laboratoire s'executent sur un runner dedie en zone Z6 ; main est protegee avec revue obligatoire et historique non reinscriptible. | Runner auto-heberge dedie, etiquette badger-lab<br>Regles de protection de branche | Capture des regles de protection, configuration du runner |
| CTL-HRD-01 | srv-app, srv-db, gw-cloud et k3s-cloud appliquent un profil CIS Level 1 par Ansible ; le score Lynis augmente d'au moins 30 points. | Roles Ansible infra/ansible/roles/cis_level1<br>Mesure Lynis avant et apres (tests/resultats/cis/) | Rapports Lynis avant et apres |
| CTL-HRD-02 | Toute instance EC2 impose IMDSv2 (http_tokens = required, hop limit 1), chiffre son volume racine et active la supervision detaillee. | Module Terraform compute (metadata_options, root_block_device)<br>Politique Rego policies/terraform/imdsv2_required.rego | Plan Terraform, resultat Conftest |
| CTL-GOV-01 | Chaque politique Rego possede un test positif, un test negatif et une reference normative dans ses metadonnees. | Tests OPA (opa test policies/)<br>Verification de la presence des metadonnees par scripts/grc/check-policy-metadata.py | Rapport de tests OPA, matrice generee |
| CTL-GOV-02 | Chaque execution du pipeline produit un lot de preuves (SARIF, SBOM, resultats de politiques, approbation) hache, signe par cosign et conserve dans un bucket versionne et verrouille. | pipeline/scripts/evidence-bundle.sh<br>Bucket S3 badger-evidence (versioning, object lock) | Lots dans tests/resultats/preuves/, signatures cosign |
| CTL-DRF-01 | Un terraform plan planifie toutes les 10 minutes et une comparaison de la configuration du pare-feu detectent tout ecart entre le code et l'infrastructure reelle, avec alerte. | Fonction Lambda drift-detector (EventBridge, toutes les 10 min)<br>Comparaison config OPNsense exportee vs version Git<br>Alertmanager vers e-mail et webhook | Horodatages injection / detection / correction dans tests/resultats/scenarios/ |

## 3. Vue par referentiel

### ISO/IEC 27001:2022 Annexe A

| Exigence du referentiel | Controles BADGER |
|---|---|
| A.5.12 | CTL-IAM-02 |
| A.5.14 | CTL-NET-02 |
| A.5.15 | CTL-IAM-01, CTL-CI-02 |
| A.5.17 | CTL-SEC-01, CTL-SEC-02, CTL-HRD-02 |
| A.5.33 | CTL-GOV-02 |
| A.5.36 | CTL-GOV-01 |
| A.5.9 | CTL-IAM-02 |
| A.8.15 | CTL-LOG-01, CTL-GOV-02 |
| A.8.16 | CTL-LOG-01, CTL-LOG-02, CTL-DRF-01 |
| A.8.2 | CTL-IAM-01, CTL-K8S-01, CTL-CI-02 |
| A.8.20 | CTL-NET-01, CTL-NET-02, CTL-NET-03 |
| A.8.21 | CTL-NET-01, CTL-NET-04 |
| A.8.22 | CTL-NET-01 |
| A.8.24 | CTL-NET-04, CTL-CRY-01 |
| A.8.28 | CTL-SEC-01 |
| A.8.29 | CTL-K8S-02, CTL-GOV-01 |
| A.8.3 | CTL-IAM-01 |
| A.8.31 | CTL-CI-01, CTL-CI-03 |
| A.8.32 | CTL-CI-01, CTL-CI-03 |
| A.8.4 | CTL-SEC-01 |
| A.8.5 | CTL-SEC-02 |
| A.8.8 | CTL-K8S-02 |
| A.8.9 | CTL-K8S-01, CTL-HRD-01, CTL-HRD-02, CTL-DRF-01 |

### CIS Benchmarks / Controls

| Exigence du referentiel | Controles BADGER |
|---|---|
| CIS AWS Foundations v3.0 1.16 | CTL-IAM-01 |
| CIS AWS Foundations v3.0 2.1.1 | CTL-CRY-01 |
| CIS AWS Foundations v3.0 2.1.4 | CTL-NET-02 |
| CIS AWS Foundations v3.0 2.2.1 | CTL-CRY-01 |
| CIS AWS Foundations v3.0 3.7 | CTL-LOG-01 |
| CIS AWS Foundations v3.0 5.2 | CTL-NET-01 |
| CIS AWS Foundations v3.0 5.3 | CTL-NET-01 |
| CIS AWS Foundations v3.0 5.4 | CTL-NET-03 |
| CIS AWS Foundations v3.0 5.6 | CTL-NET-02, CTL-HRD-02 |
| CIS Controls v8 1.1 | CTL-IAM-02 |
| CIS Controls v8 12.6 | CTL-NET-04 |
| CIS Controls v8 16.1 | CTL-SEC-01 |
| CIS Controls v8 16.12 | CTL-SEC-01 |
| CIS Controls v8 16.4 | CTL-K8S-02 |
| CIS Controls v8 16.x | CTL-GOV-01 |
| CIS Controls v8 4.1 | CTL-CI-01 |
| CIS Controls v8 4.2 | CTL-DRF-01 |
| CIS Controls v8 5.2 | CTL-SEC-02 |
| CIS Controls v8 7.1 | CTL-K8S-02 |
| CIS Controls v8 8.2 | CTL-LOG-02 |
| CIS Controls v8 8.9 | CTL-LOG-02 |
| CIS Controls v8 8.x | CTL-GOV-02 |
| CIS Kubernetes Benchmark v1.9 5.2.1 | CTL-K8S-01 |
| CIS Kubernetes Benchmark v1.9 5.2.2 | CTL-K8S-01 |
| CIS Software Supply Chain 1.1 | CTL-CI-03 |
| CIS Software Supply Chain 1.3 | CTL-CI-02 |
| CIS Software Supply Chain 2.x | CTL-CI-03 |
| CIS Ubuntu Linux 24.04 Benchmark Level 1 | CTL-HRD-01 |

### NIST SP 800-53 rev5

| Exigence du referentiel | Controles BADGER |
|---|---|
| AC-17 | CTL-NET-01 |
| AC-2(3) | CTL-SEC-02 |
| AC-3 | CTL-NET-02 |
| AC-6 | CTL-IAM-01, CTL-K8S-01, CTL-CI-02 |
| AC-6(1) | CTL-IAM-01 |
| AU-10 | CTL-GOV-02 |
| AU-12 | CTL-LOG-01 |
| AU-2 | CTL-LOG-01 |
| AU-6 | CTL-LOG-02 |
| AU-9 | CTL-GOV-02 |
| CA-2 | CTL-GOV-01 |
| CM-3 | CTL-CI-01 |
| CM-3(7) | CTL-DRF-01 |
| CM-5 | CTL-CI-01, CTL-CI-03 |
| CM-6 | CTL-HRD-01, CTL-HRD-02 |
| CM-7 | CTL-K8S-01, CTL-HRD-01 |
| CM-8 | CTL-IAM-02 |
| IA-5 | CTL-SEC-01, CTL-HRD-02 |
| IA-5(1) | CTL-SEC-02 |
| RA-5 | CTL-K8S-02 |
| SA-10 | CTL-K8S-02 |
| SA-11 | CTL-SEC-01, CTL-GOV-01 |
| SA-15 | CTL-CI-03 |
| SC-12 | CTL-NET-04 |
| SC-13 | CTL-CRY-01 |
| SC-28 | CTL-CRY-01 |
| SC-7 | CTL-NET-01, CTL-NET-02 |
| SC-7(5) | CTL-NET-03 |
| SC-8 | CTL-NET-04 |
| SI-4 | CTL-LOG-02 |
| SI-7 | CTL-DRF-01 |

### DNSSI (DGSSI)

| Exigence du referentiel | Controles BADGER |
|---|---|
| Mesure 10 Cryptographie | CTL-NET-04, CTL-CRY-01 |
| Mesure 11 Gestion des vulnerabilites | CTL-K8S-02 |
| Mesure 2 Gestion des biens | CTL-IAM-02 |
| Mesure 4 Gestion des changements | CTL-CI-01, CTL-DRF-01 |
| Mesure 6 Controle d'acces | CTL-IAM-01, CTL-SEC-01, CTL-SEC-02 |
| Mesure 7 Securite des systemes | CTL-HRD-01, CTL-HRD-02 |
| Mesure 8 Journalisation | CTL-LOG-01, CTL-LOG-02, CTL-GOV-02 |
| Mesure 9 Securite des reseaux | CTL-NET-01, CTL-NET-02 |

### Loi n° 05-20

| Exigence du referentiel | Controles BADGER |
|---|---|
| Art. 15 audits | CTL-GOV-02 |
| Art. 7 | CTL-NET-04, CTL-SEC-01, CTL-DRF-01 |
| Art. 7 mesures techniques de securite | CTL-NET-01 |
| Art. 7 tracabilite | CTL-LOG-01, CTL-GOV-02 |


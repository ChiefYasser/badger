# Compte rendu hebdomadaire : semaine 03

Periode : du lundi 30 novembre au dimanche 6 decembre 2026
Binome : Mohamed Abdellah LAGRINI (membre A), Yasser NMAR (membre B)
Encadrante : Pr. Hafssa NACIRI

## 1. Objectifs de la semaine

- Completer le pipeline : approbation manuelle (etape 6), deploiement et tests post-deploiement (etape 7).
- Creer l'environnement de production Terraform.
- Deployer k3s, Kyverno et l'application de demonstration ; valider le refus des pods privilegies.
- Etablir le tunnel WireGuard entre les deux sites et gerer les regles OPNsense depuis le code.
- Creer les machines virtuelles du laboratoire depuis Terraform et appliquer le durcissement CIS.

## 2. Travail realise

### Membre A (LAGRINI)

| Element | Emplacement | Etat |
|---|---|---|
| Workflow `deploy.yml` : deploiement lab automatique, plan de production conserve en artefact, approbation manuelle par issue GitHub, apply du plan approuve, tests post-deploiement | `.github/workflows/deploy.yml` | fait |
| Tests post-deploiement : flux VPC, SG, buckets, object lock, IMDSv2, application, resultats JSON horodates | `pipeline/scripts/post-deploy-tests.sh` | fait, 9 verifications sur lab |
| Environnement `prod` (VPC 10.20.0.0/16) et `lab` deplace sur 10.21.0.0/16 | `infra/terraform/envs/prod/` | fait |
| Manifestes Kubernetes durcis (non root, lecture seule, limites, NetworkPolicy refus par defaut, ingress HTTPS) | `app/demo/k8s/` | fait, deployes sur k3d |
| Trois politiques Kyverno au format CEL (ValidatingPolicy, ImageValidatingPolicy) et leurs tests CLI | `policies/kubernetes/kyverno/` | fait |
| Pipeline : tests Kyverno et Conftest sur les manifestes ajoutes a l'etape 5 | `.github/workflows/ci.yml` | fait |
| Module Terraform `vmware_vm` (OVA Ubuntu + cloud-init via ovftool et vmrun) et environnement `vmware` pour les quatre VMs | `infra/terraform/modules/vmware_vm/`, `infra/terraform/envs/vmware/` | fait, a executer sur le poste |
| Roles Ansible `k3s_server` (k3s durci, PSA restricted, audit, Kyverno), `wireguard_peer`, `postgresql`, `app_server`, `opnsense_rules` | `infra/ansible/roles/` | fait, a executer sur les VMs |
| Cluster k3d local de test, Kyverno 1.20, refus du pod privilegie verifie | `scripts/setup/k3d-up.sh` | fait |
| Chapitre « Conception et architecture », premiere version | `docs/rapport/chapitres/02-conception.md` | fait |

### Membre B (NMAR)

| Element | Emplacement | Etat |
|---|---|---|
| Sous-reseaux VMware et OPNsense (reliquat semaine 1 et 2) | `docs/suivi/taches-semaine-01-nmar.md` | a faire |
| VMs creees par `make vms`, acces Ansible, Lynis avant | `tests/resultats/cis/` | a faire |
| `ansible-playbook site.yml` puis `lynis.yml -e phase=apres` | `tests/resultats/cis/` | a faire |
| Tunnel WireGuard actif (`wg show`), `firewall.yml` applique, export `config-reference.xml` | `infra/network/` | a faire |
| Captures : tunnel, regles OPNsense, pods k3s | `docs/architecture/captures/` | a faire |

## 3. Decisions techniques

| Decision | Justification courte |
|---|---|
| Approbation de production par issue GitHub (action manual-approval) | Les relecteurs obligatoires d'environnement exigent GitHub Pro sur un depot prive ; l'issue conserve l'identite et l'horodatage de l'approbateur, archivables comme preuve. Bascule vers les relecteurs natifs des que le Student Pack est actif |
| Le plan de production approuve est applique tel quel (artefact binaire) | Garantit que ce qui est deploye est exactement ce qui a ete evalue par les politiques et approuve |
| Politiques Kyverno en CEL (ValidatingPolicy) plutot qu'en ClusterPolicy historique | Kyverno 1.20 n'accepte plus la creation des anciens types ; CEL est le langage natif de l'admission Kubernetes |
| Pod Security Admission `restricted` en plus de Kyverno | Defense en profondeur : deux mecanismes independants refusent le pod du scenario S5 |
| VMs creees par Terraform via ovftool et cloud-init | Respecte « aucune ressource creee manuellement » malgre l'absence de fournisseur Workstation officiel ; seule l'appliance OPNsense est installee depuis son ISO, puis geree par Ansible |
| Regles OPNsense prefixees `badger:` | Toute regle sans prefixe est par construction une modification manuelle, detectable (scenario S4) |

## 4. Difficultes rencontrees et solutions

- GitHub Free sur depot prive : protection de branche et relecteurs d'environnement indisponibles par
  l'API (HTTP 403). Fichiers de configuration prets dans `scripts/github/`, a appliquer avec le Student
  Pack ; approbation par issue en attendant. Limite consignee dans `docs/suivi/actions-utilisateur.md`.
- Kyverno CLI 1.20 refuse les `ClusterPolicy` historiques : migration vers `ValidatingPolicy` et
  `ImageValidatingPolicy` (CEL), chart Helm 3.10.0.
- Les relecteurs de code ne peuvent pas suivre un lien inter-modules (Checkov CKV2_AWS_5) : ecart
  justifie dans le code.
- Les reseaux VMware VMnet1, 2, 3 existent deja sur le poste : plan d'adressage aligne sur ces noms,
  seuls les sous-reseaux sont modifies (commandes `vnetlib64` documentees).

## 5. Indicateurs

| Indicateur | Cible | Semaine 3 |
|---|---|---|
| Etapes du pipeline implementees | 7 | 7 (1 a 5 dans ci.yml, 6 et 7 dans deploy.yml) |
| Politiques testees | 10 | 11 Rego + 3 Kyverno |
| Scenario S5 (pod privilegie) | bloque | bloque sur k3d (PSA et Kyverno) |
| Controles implementes / catalogues | | 12 / 21 |

## 6. Plan de la semaine 4

- Vault : deploiement dans k3s, descellement documente, auth JWT GitHub OIDC, moteur database
  PostgreSQL (identifiants dynamiques), Agent Injector, rotation.
- Supervision : kube-prometheus-stack, Loki, Alloy, exporters node, WireGuard et OPNsense ;
  tableaux de bord et alertes.
- Lot de preuves signe par cosign et archive dans le bucket `badger-evidence`.

## 7. Usage des outils d'IA

Assistance d'un agent IA (Claude Code) pour l'ecriture initiale des workflows, manifestes, politiques
Kyverno, roles Ansible et du module vmware_vm, sous relecture du binome. Detail dans
`docs/rapport/annexe-ia.md`.

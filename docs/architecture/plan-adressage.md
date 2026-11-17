# Plan d'adressage IP

Version 1.1, semaine 3. Toute modification passe par une pull request et une mise a jour du schema.

## 1. Vue d'ensemble

| Site | Role dans le scenario | Realisation dans le laboratoire |
|---|---|---|
| On-premise (centre de donnees Casablanca) | Coeur bancaire : serveur applicatif et base de donnees | VMs VMware Workstation : OPNsense, srv-app, srv-db |
| Cloud public | Nouvelles applications client | Floci (emulation AWS : VPC, SG, IAM, KMS, S3, Lambda) et un noeud k3s dans une VM representant le sous-reseau prive du VPC |
| Internet simule | Lien WAN entre les deux sites | Reseau VMware NAT (VMnet8) |
| Zone CI/CD | Runner GitHub Actions auto-heberge | WSL2 sur l'hote, relie aux reseaux hote-seulement |

## 2. Reseaux

| Reseau | CIDR | Support VMware | Passerelle | Zone de confiance |
|---|---|---|---|---|
| WAN simule | 192.168.100.0/24 | VMnet8 (NAT) | 192.168.100.2 (NAT VMware) | Non fiable |
| LAN on-premise | 10.10.10.0/24 | VMnet1 (hote seulement) | 10.10.10.1 (OPNsense) | Fiable |
| Zone donnees on-premise | 10.10.20.0/24 | VMnet2 (hote seulement) | 10.10.20.1 (OPNsense) | Restreinte |
| VPC cloud prod | 10.20.0.0/16 | Floci | routage VPC | Cloud |
| VPC cloud lab | 10.21.0.0/16 | Floci | routage VPC | Cloud (environnement de test du pipeline) |
| Sous-reseau public cloud | 10.20.1.0/24 | Floci | IGW emule | DMZ cloud |
| Sous-reseau prive cloud | 10.20.2.0/24 | Floci et VMnet3 (hote seulement) | 10.20.2.1 (VM gw-cloud) | Fiable cloud |
| Tunnel WireGuard | 10.99.0.0/30 | interfaces wg0 | point a point | Chiffre |
| Reseau de pods k3s cloud | 10.42.0.0/16 | interne k3s | | Interne cluster |
| Reseau de services k3s cloud | 10.43.0.0/16 | interne k3s | | Interne cluster |

## 3. Machines

| Nom | Site | Interfaces | Adresses | Role | Deploiement |
|---|---|---|---|---|---|
| fw-onprem | On-premise | WAN, LAN, OPT1 | 192.168.100.10, 10.10.10.1, 10.10.20.1 | Pare-feu OPNsense, extremite WireGuard | Installation appliance puis configuration Ansible |
| srv-app | On-premise | LAN | 10.10.10.20 | Serveur applicatif du coeur bancaire (API interne) | Terraform (VM) + Ansible (CIS L1) |
| srv-db | On-premise | OPT1 | 10.10.20.10 | PostgreSQL (donnees coeur) | Terraform (VM) + Ansible (CIS L1) |
| gw-cloud | Cloud | WAN, PRIV | 192.168.100.20, 10.20.2.1 | Passerelle VPN cote cloud, routeur du sous-reseau prive | Terraform (VM) + Ansible |
| k3s-cloud | Cloud | PRIV | 10.20.2.10 | Cluster k3s : application de demonstration, Kyverno, Vault, supervision | Terraform (VM) + Ansible + Helm |
| hote (WSL2) | Zone CI/CD | hote seulement | 10.10.10.254, 10.20.2.254 | Runner GitHub Actions, Floci, Ollama | Script de setup |

Les ressources emulees dans Floci (instances EC2, groupes de securite, buckets, fonctions Lambda) sont
adressees dans 10.20.1.0/24 et 10.20.2.0/24 et sont decrites dans `infra/terraform/modules/`.

## 4. Flux autorises

| Source | Destination | Port | Justification |
|---|---|---|---|
| Internet simule | k3s-cloud (ingress) | 443/tcp | Application client exposee en HTTPS uniquement |
| k3s-cloud (pods app) | srv-db | 5432/tcp via tunnel | L'application cloud lit le coeur de donnees on-premise |
| srv-app | srv-db | 5432/tcp | API interne |
| hote (zone CI) | fw-onprem, srv-app, srv-db, gw-cloud, k3s-cloud | 22/tcp | Ansible et runner, cles SSH uniquement, depuis la zone CI seule |
| hote (zone CI) | Floci | 4566/tcp | Terraform, Lambda, S3 |
| hote (zone CI) | k3s-cloud | 6443/tcp | kubectl, Helm, Kyverno |
| k3s-cloud (Prometheus) | tous les noeuds, fw-onprem | 9100/tcp, 9586/tcp via tunnel | Collecte des metriques, exporter WireGuard |
| tous les noeuds | k3s-cloud (Loki) | 3100/tcp via tunnel | Envoi des journaux |
| fw-onprem | gw-cloud | 51820/udp | Tunnel WireGuard |
| tout | tout | ICMP limite | Diagnostic, journalise |

Tout autre flux est refuse et journalise par OPNsense. Le port 22 n'est jamais ouvert a 0.0.0.0/0 : c'est
l'objet de la politique `sg-no-ssh-from-internet` et du scenario 2.

## 5. Nommage

- Ressources Terraform : `badger-<env>-<composant>-<role>`, par exemple `badger-lab-sg-web`.
- Etiquettes obligatoires : `Project=BADGER`, `Environment`, `Owner`, `DataClassification`, `ManagedBy=terraform`.
- Environnements : `lab` (VPC 10.21.0.0/16, deploiement automatique apres politiques) et `prod` (VPC 10.20.0.0/16, approbation manuelle obligatoire).
- Les reseaux VMware VMnet1, VMnet2 et VMnet3 existent par defaut dans Workstation ; seul leur sous-reseau est modifie (voir `docs/suivi/taches-semaine-01-nmar.md`).

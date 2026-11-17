# Taches de la semaine 03 pour Yasser NMAR (membre B)

Duree estimee : 3 h. Branche : `s03/nmar-vms-vpn`. Prerequis : OPNsense installe, sous-reseaux VMware
configures (semaine 1), cle SSH generee (`scripts/setup/lab-keys.sh`).

## 1. Machines virtuelles depuis Terraform (45 min, dont 30 de telechargement)

Dans WSL2, a la racine du depot :

```bash
bash scripts/setup/fetch-ova.sh          # image cloud Ubuntu 24.04 (600 Mo), somme verifiee
make vms                                  # terraform apply de infra/terraform/envs/vmware
```

Quatre VMs apparaissent dans VMware (srv-app, srv-db, gw-cloud, k3s-cloud) et demarrent avec leur
adresse statique. Si `ovftool` echoue (message « Locator does not refer to an object »), executer la
commande affichee dans le journal a la main une fois pour accepter la licence, puis relancer.

Verification :

```bash
for h in 10.10.10.20 10.10.20.10 192.168.100.20 10.20.2.10; do ssh -i ~/.ssh/badger_lab_ed25519 -o StrictHostKeyChecking=accept-new badger@$h hostname; done
```

Note : gw-cloud et k3s-cloud sont sur VMnet3 (10.20.2.0/24) et VMnet8 ; l'hote les joint par
10.20.2.254. srv-db (VMnet2) n'est joignable qu'a travers OPNsense : verifier que la regle
« badger: CI vers OPT1 ssh » est appliquee (etape 3) ou autoriser temporairement le flux dans l'interface.

## 2. Durcissement et mesure (40 min)

```bash
cd infra/ansible
ansible-galaxy collection install -r requirements.yml
ansible all:!firewalls -m ping
ansible-playbook lynis.yml -e phase=avant
ansible-playbook site.yml
ansible-playbook lynis.yml -e phase=apres
```

Les scores avant et apres sont dans `tests/resultats/cis/*.json`. Cible : au moins 30 points de plus
sur chaque machine. Si un hote est en dessous, noter les suggestions de Lynis (`/var/log/lynis-report.dat`,
lignes `suggestion[]`) dans le compte rendu : c'est la matiere de l'analyse critique du chapitre 3.

## 3. Tunnel WireGuard et regles OPNsense (45 min)

1. Le role `wireguard_peer` (execute par `site.yml`) a ecrit `infra/network/wireguard/gw-cloud.pub`.
2. Dans OPNsense : VPN, WireGuard, Instances, Ajouter : nom `badger-wg`, port 51820, adresse
   10.99.0.1/30, generer la paire de cles, enregistrer. Copier la cle publique affichee.
3. Systeme, Acces, Utilisateurs : utilisateur `ansible`, groupe admins, generer une cle API ; telecharger
   le fichier et exporter ses deux valeurs dans le shell (jamais dans le depot) :
   ```bash
   export OPNSENSE_API_KEY=...  OPNSENSE_API_SECRET=...  WG_ONPREM_PUBLIC_KEY=...
   ansible-playbook site.yml --tags vpn        # complete le pair cote gw-cloud
   ansible-playbook firewall.yml               # instance, pair et regles cote OPNsense, export de la config
   ```
4. Verifier : sur gw-cloud `sudo wg show` (handshake recent), depuis k3s-cloud `ping 10.10.20.10`.

Livrables : `infra/network/opnsense/config-reference.xml` (genere, sans secret), captures
`docs/architecture/captures/s03-wg-show.png` et `s03-opnsense-regles.png`.

## 4. k3s et application (20 min)

Le role `k3s_server` (dans `site.yml`) installe k3s, Kyverno et les politiques. Le kubeconfig est copie
dans `~/.kube/badger-k3s-cloud.yaml`.

```bash
export KUBECONFIG=~/.kube/badger-k3s-cloud.yaml
kubectl get nodes
kubectl get vpol,ivpol
kubectl apply -k app/demo/k8s      # l'image signee existe des que la semaine 2 est fusionnee sur main
kubectl -n badger-demo get pods
```

Capture : `docs/architecture/captures/s03-k3s-pods.png`.

## 5. Commit et pull request (10 min)

```bash
git add tests/resultats/cis/ infra/network/opnsense/config-reference.xml infra/network/wireguard/gw-cloud.pub docs/architecture/captures/s03-*.png
git commit -m "s03: VMs Terraform, durcissement CIS mesure, tunnel WireGuard, regles OPNsense"
git push -u origin s03/nmar-vms-vpn
```

# Taches de la semaine 04 pour Yasser NMAR (membre B)

Duree estimee : 2 h 30. Branche : `s04/nmar-vault-supervision`. Prerequis : k3s-cloud installe, tunnel
actif, srv-db configure (semaine 3).

## 1. Vault sur k3s-cloud (40 min)

```bash
export KUBECONFIG=~/.kube/badger-k3s-cloud.yaml
export VAULT_DB_ADMIN_PASSWORD='<mot de passe vault_admin choisi lors du role postgresql>'
bash infra/vault/setup.sh
```

- Le script ecrit `~/.badger/vault-init.json` : **ne jamais le committer**. Envoyer a Abdellah, par un
  canal sur (pas par e-mail en clair), les parts de cle 3, 4 et 5. Garder les parts 1 et 2 dans ton
  gestionnaire de mots de passe. Supprimer ensuite le fichier ou le chiffrer avec `age`.
- Exposer Vault au runner : `kubectl -n vault patch svc vault -p '{"spec":{"type":"NodePort","ports":[{"name":"http","port":8200,"targetPort":8200,"nodePort":30820}]}}'`
- Verifier : `kubectl -n vault exec vault-0 -- vault status` (Sealed: false).
- Demonstration de rotation : exporter `VAULT_ADDR=http://10.20.2.10:30820` et le jeton `ops_token_8h`
  du fichier, puis `bash infra/vault/rotation-demo.sh`. Commit du rapport dans `tests/resultats/vault/`.

Capture : `docs/architecture/captures/s04-vault-status.png` et `s04-vault-rotation.png`.

## 2. Supervision (60 min, dont 30 de telechargement)

```bash
bash monitoring/install.sh          # note le mot de passe Grafana affiche, a mettre dans Vault : vault kv put secret/badger/alerting grafana_admin_password=...
cd infra/ansible && ansible-playbook site.yml --tags monitoring,vpn
```

Sur OPNsense (manuel, une fois) : plugin `os-node_exporter` active sur LAN, syslog distant vers
10.20.2.10:1514 (voir `monitoring/README.md`).

Verifier Grafana : `http://10.20.2.10:30300` (admin). Les cinq tableaux de bord sont dans le dossier
BADGER. Dans « Sante des noeuds », les quatre VMs et le pare-feu doivent etre verts ; dans « Etat du
tunnel », la poignee de main doit avoir moins de 3 minutes.

Captures : `s04-grafana-tunnel.png`, `s04-grafana-parefeu.png`, `s04-grafana-noeuds.png`.

## 3. Test d'alerte (15 min)

Couper le tunnel une minute : sur gw-cloud, `sudo systemctl stop wg-quick@wg0`, attendre 3 minutes,
observer l'alerte `WireGuardHandshakeStale` dans Alertmanager (`http://10.20.2.10:30903` apres
`kubectl -n monitoring patch svc prom-alertmanager ... nodePort 30903` ou par port-forward), puis
`sudo systemctl start wg-quick@wg0`. Capture de l'alerte : `s04-alerte-tunnel.png`.

## 4. Commit (10 min)

```bash
git add tests/resultats/vault/ docs/architecture/captures/s04-*.png
git commit -m "s04: Vault initialise et descelle, supervision installee, alerte tunnel verifiee"
git push -u origin s04/nmar-vault-supervision
```

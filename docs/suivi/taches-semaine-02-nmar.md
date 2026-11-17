# Taches de la semaine 02 pour Yasser NMAR (membre B)

Duree estimee : 2 h. Prerequis : taches de la semaine 01 terminees (reseaux VMware, OPNsense).
Branche : `s02/nmar-vms-lynis`.

## 1. Cle SSH du laboratoire (5 min)

Dans WSL2 :

```bash
bash scripts/setup/lab-keys.sh
```

Copier la cle publique affichee, elle sera collee dans cloud-init a l'etape 2. Ne jamais committer la
cle privee (`~/.ssh/badger_lab_ed25519`).

## 2. Deux VMs Ubuntu Server 24.04 (60 min)

Telecharger `ubuntu-24.04.x-live-server-amd64.iso` (https://ubuntu.com/download/server) et verifier la
somme SHA256.

| VM | vCPU | RAM | Disque | Carte reseau | Adresse | Passerelle | DNS |
|---|---|---|---|---|---|---|---|
| srv-app | 2 | 2 Go | 20 Go | VMnet1 | 10.10.10.20/24 | 10.10.10.1 | 10.10.10.1 |
| srv-db | 2 | 2 Go | 20 Go | VMnet2 | 10.10.20.10/24 | 10.10.20.1 | 10.10.20.1 |

Pendant l'installation :

1. Nom d'utilisateur `badger`, mot de passe fort (usage unique : il sera remplace par la cle).
2. Cocher « Install OpenSSH server » et coller la cle publique dans « Import SSH identity » (ou la
   coller ensuite dans `~/.ssh/authorized_keys`).
3. Adresse IP statique selon le tableau, pas de DHCP.
4. Aucun paquet supplementaire (snaps) : le durcissement veut un systeme minimal.

Dans OPNsense, autoriser provisoirement le flux LAN et OPT1 vers Internet (NAT sortant par defaut) pour
les mises a jour, et SSH depuis l'hote (10.10.10.254) vers les deux VMs.

Verification depuis WSL2 :

```bash
ssh -i ~/.ssh/badger_lab_ed25519 badger@10.10.10.20 hostname
ssh -i ~/.ssh/badger_lab_ed25519 badger@10.10.20.10 hostname
```

## 3. Inventaire et connectivite Ansible (15 min)

```bash
cd infra/ansible
ansible-galaxy collection install -r requirements.yml
ansible onprem -m ping
```

Si `ping` echoue sur srv-db, verifier la route OPT1 sur OPNsense et la regle de pare-feu vers 10.10.20.0/24.

## 4. Score Lynis initial (15 min)

```bash
ansible-playbook lynis.yml -e phase=avant
ls ../../tests/resultats/cis/
```

Deux fichiers JSON et deux rapports `.dat` apparaissent. Verifier qu'ils ne contiennent aucun mot de
passe (Lynis n'en ecrit pas, mais le hook Gitleaks le confirmera).

## 5. Captures et commit (15 min)

- `docs/architecture/captures/s02-vms-vmware.png` : les deux VMs avec leurs cartes reseau.
- `docs/architecture/captures/s02-ansible-ping.png` : resultat de `ansible onprem -m ping`.

```bash
git add tests/resultats/cis/ docs/architecture/captures/s02-*.png
git commit -m "s02: VMs srv-app et srv-db, acces Ansible, score Lynis initial"
git push -u origin s02/nmar-vms-lynis
```

Ouvrir la pull request, demander la revue a `abedellah`, et passer les lignes du membre B a « fait »
dans `docs/suivi/semaine-02.md`.

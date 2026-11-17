# Taches de la semaine 01 pour Yasser NMAR (membre B)

Ces taches necessitent une personne devant VMware Workstation. Duree estimee : 1 h 30.
Chaque etape produit un fichier a committer sous ton compte GitHub avant dimanche 22 novembre 18h00.

## 0. Prerequis

1. Accepter l'invitation au depot `abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR`.
2. Cloner le depot et installer les hooks :
   ```bash
   git clone https://github.com/abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR.git
   cd PFA-5IIR-SecureIaC-LAGRINI-NMAR
   bash scripts/setup/install-tools.sh
   pre-commit install
   ```
3. Travailler sur une branche : `git switch -c s01/nmar-lab-vmware`.

## 1. Reseaux virtuels VMware (15 min)

Ouvrir VMware Workstation, menu Edit, Virtual Network Editor (droits administrateur).

| Reseau | Type | Sous-reseau | Masque | DHCP | Adaptateur hote |
|---|---|---|---|---|---|
| VMnet8 | NAT | 192.168.100.0 | 255.255.255.0 | desactive | oui |
| VMnet1 | Host-only | 10.10.10.0 | 255.255.255.0 | desactive | oui, 10.10.10.254 |
| VMnet2 | Host-only | 10.10.20.0 | 255.255.255.0 | desactive | non |
| VMnet3 | Host-only | 10.20.2.0 | 255.255.255.0 | desactive | oui, 10.20.2.254 |

Ces quatre reseaux existent deja ; seul le sous-reseau change. Equivalent en ligne de commande, dans un
PowerShell **administrateur** (plus rapide que l'editeur graphique) :

```powershell
cd "C:\Program Files (x86)\VMware\VMware Workstation"
.\vnetlib64.exe -- set vnet vmnet8 addr 192.168.100.0
.\vnetlib64.exe -- set vnet vmnet8 mask 255.255.255.0
.\vnetlib64.exe -- set vnet vmnet1 addr 10.10.10.0
.\vnetlib64.exe -- set vnet vmnet2 addr 10.10.20.0
.\vnetlib64.exe -- set vnet vmnet3 addr 10.20.2.0
foreach ($n in 1,2,3,8) { .\vnetlib64.exe -- set vnet vmnet$n dhcp no; .\vnetlib64.exe -- set vnet vmnet$n mask 255.255.255.0 }
.\vnetlib64.exe -- stop all
.\vnetlib64.exe -- start all
```

Puis, dans Parametres reseau Windows, fixer l'adresse de « VMware Network Adapter VMnet1 » a 10.10.10.254/24
et celle de VMnet3 a 10.20.2.254/24 (sans passerelle).

Livrable : capture d'ecran de l'editeur dans `docs/architecture/captures/s01-vmnet.png`.

## 2. Appliance OPNsense fw-onprem (45 min)

1. Telecharger l'image `OPNsense-25.x-dvd-amd64.iso` depuis https://opnsense.org/download/ et verifier
   la somme SHA256 affichee sur le site.
2. Nouvelle VM : type FreeBSD 14 64 bits, 1 vCPU, 1 Go de RAM, disque 20 Go, trois cartes reseau dans cet
   ordre : VMnet8 (WAN), VMnet1 (LAN), VMnet2 (OPT1).
3. Demarrer, se connecter `installer` / `opnsense`, installer sur disque (ZFS, defaut), definir un mot de
   passe root fort. Ne jamais ecrire ce mot de passe dans le depot : le noter dans ton gestionnaire de mots
   de passe, il sera remplace par une cle API Ansible en semaine 3.
4. Apres redemarrage, affecter les interfaces : WAN = em0, LAN = em1, OPT1 = em2.
5. Adresses : WAN statique 192.168.100.10/24 passerelle 192.168.100.2 ; LAN 10.10.10.1/24 ;
   OPT1 10.10.20.1/24. DHCP desactive partout.
6. Depuis le navigateur de l'hote : https://10.10.10.1, verifier l'acces a l'interface web.
7. Systeme, Configuration, Sauvegardes : telecharger `config.xml` et l'enregistrer dans
   `infra/network/opnsense/config-initiale.xml`. Avant de committer, verifier que le fichier ne contient
   aucun hash de mot de passe ni cle : supprimer les balises `<password>`, `<apikey>`, `<apisecret>` et
   `<private-key>` si presentes (le hook Gitleaks bloquera sinon).

Livrables : `infra/network/opnsense/config-initiale.xml` nettoye, capture `docs/architecture/captures/s01-opnsense-interfaces.png`.

## 3. Schema d'architecture (20 min)

1. Ouvrir `docs/architecture/badger-architecture.drawio` avec https://app.diagrams.net (ou l'extension
   VS Code Draw.io). Le brouillon contient les zones, les machines et les flux.
2. Verifier les adresses par rapport a `docs/architecture/plan-adressage.md`, ajuster si besoin.
3. Exporter en PNG (File, Export as, PNG, zoom 150 %, fond blanc) vers
   `docs/architecture/badger-architecture.png`.

## 4. Commit et pull request (10 min)

```bash
git add docs/architecture/captures/ infra/network/opnsense/config-initiale.xml docs/architecture/badger-architecture.png
git commit -m "s01: reseaux VMware, appliance OPNsense et export du schema"
git push -u origin s01/nmar-lab-vmware
```

Ouvrir la pull request vers `main`, demander la revue a `abedellah`. Ajouter deux lignes dans
`docs/suivi/semaine-01.md`, section Membre B, pour passer les elements a « fait ».

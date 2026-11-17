# Reseau : pare-feu OPNsense et tunnel WireGuard

```
infra/network/
├── opnsense/
│   ├── config-initiale.xml     # export apres installation (semaine 1, nettoye)
│   └── config-reference.xml    # export apres application des regles par Ansible (reference de derive)
└── wireguard/
    ├── gw-cloud.pub            # cle publique de l'extremite cloud (ecrite par Ansible)
    └── README.md               # procedure de la cle privee (jamais dans Git)
```

## Tunnel site a site (zone Z3, CTL-NET-04)

| Extremite | Adresse tunnel | Point de terminaison | Reseaux annonces |
|---|---|---|---|
| fw-onprem (OPNsense) | 10.99.0.1/30 | 192.168.100.10:51820 | 10.10.10.0/24, 10.10.20.0/24 |
| gw-cloud (Ubuntu, wg-quick) | 10.99.0.2/30 | 192.168.100.20:51820 | 10.20.2.0/24, 10.42.0.0/16 |

Les cles privees sont generees sur chaque extremite (`wg genkey` sur gw-cloud par Ansible, interface
WireGuard d'OPNsense) et n'en sortent jamais. Les cles publiques sont echangees par Ansible :

1. `ansible-playbook site.yml --tags vpn` cree la cle de gw-cloud et ecrit `wireguard/gw-cloud.pub`.
2. Dans OPNsense, VPN, WireGuard, Instances : noter la cle publique de l'instance `badger-wg` et
   l'exporter : `export WG_ONPREM_PUBLIC_KEY=<cle>` avant de relancer le playbook (le pair est alors
   complet cote cloud).
3. `ansible-playbook firewall.yml` cree l'instance, le pair et les regles cote OPNsense.

Verification : `wg show` sur gw-cloud (handshake recent), `ping 10.10.20.10` depuis k3s-cloud.

## Regles de pare-feu

Toutes les regles portent la description `badger: ...` et sont declarees dans
`infra/ansible/roles/opnsense_rules/defaults/main.yml`. La politique par defaut refuse et journalise.
Une regle ajoutee a la main dans l'interface web n'a pas ce prefixe : la fonction de detection de derive
(semaine 5) compare l'export courant a `config-reference.xml` et alerte en moins de 15 minutes (scenario
S4, CTL-DRF-01).

## Cle API OPNsense

Systeme, Acces, Utilisateurs : creer l'utilisateur `ansible` (groupe admins, acces API uniquement),
generer une cle API, la stocker dans Vault (`secret/opnsense`) ou dans les variables d'environnement
`OPNSENSE_API_KEY` et `OPNSENSE_API_SECRET` du poste. Jamais dans le depot.

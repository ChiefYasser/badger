# WireGuard : cles

- `gw-cloud.pub` : cle publique de l'extremite cloud, ecrite automatiquement par le role Ansible
  `wireguard_peer`. Elle peut etre versionnee (une cle publique n'est pas un secret).
- La cle privee de gw-cloud reste dans `/etc/wireguard/private.key` sur la machine (mode 0600).
- La cle privee d'OPNsense reste dans la configuration du pare-feu ; elle est remplacee par `REDACTED`
  dans tout export versionne.
- Rotation : supprimer `/etc/wireguard/private.key` sur gw-cloud et relancer `site.yml --tags vpn` puis
  `firewall.yml` ; cote OPNsense, regenerer la paire dans l'instance et relancer le playbook avec la
  nouvelle `WG_ONPREM_PUBLIC_KEY`.

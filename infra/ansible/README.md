# Ansible : configuration et durcissement

```
infra/ansible/
├── ansible.cfg            # configuration (inventaire, journal des executions)
├── inventory/lab.yml      # machines du laboratoire, aucune information d'authentification
├── requirements.yml       # collections externes epinglees
├── site.yml               # playbook principal
├── lynis.yml              # mesure du durcissement avant / apres (phase=avant|apres)
└── roles/
    ├── base               # paquets, utilisateur a cle SSH, mises a jour, temps, banniere
    ├── cis_level1         # CIS Ubuntu 24.04 Level 1 (CTL-HRD-01)
    ├── node_exporter      # metriques Prometheus (semaine 4)
    ├── alloy              # envoi des journaux vers Loki (semaine 4)
    ├── app_server         # API du coeur bancaire sur srv-app (semaine 3)
    ├── postgresql         # base de donnees sur srv-db, moteur database Vault (semaines 3 et 4)
    ├── wireguard_peer     # extremite du tunnel sur gw-cloud (semaine 3)
    ├── k3s_server         # k3s, Kyverno, Vault, supervision (semaines 3 et 4)
    └── opnsense_rules     # regles de pare-feu et WireGuard via l'API OPNsense (semaine 3)
```

## Execution

```bash
cd infra/ansible
ansible-galaxy collection install -r requirements.yml
ansible-playbook lynis.yml -e phase=avant     # score initial
ansible-playbook site.yml                     # configuration et durcissement
ansible-playbook lynis.yml -e phase=apres     # score final, cible : +30 points
ansible-lint                                  # qualite des roles
```

Les cles SSH sont generees par `scripts/setup/lab-keys.sh` et ne sont jamais versionnees. La cle API
OPNsense est fournie par la variable d'environnement `OPNSENSE_API_KEY` ou par Vault.

## Correspondance CIS

| Section CIS Ubuntu 24.04 | Taches du role cis_level1 |
|---|---|
| 1.1 Systemes de fichiers | modules desactives, options de montage /tmp |
| 1.5 Durcissement du noyau | sysctl (ASLR, ptrace, redirections, martians, syncookies) |
| 1.7 Bannieres | /etc/issue, /etc/issue.net |
| 2.1 Services | suppression des services inutiles |
| 4.2 Pare-feu local | ufw deny par defaut, SSH depuis la zone CI seulement |
| 5.1 SSH | sshd_config.d/00-cis.conf (pas de root, cles uniquement, algorithmes modernes) |
| 5.4 Comptes et mots de passe | login.defs, comptes systeme verrouilles |
| 6.1 Permissions | fichiers sensibles |
| 6.2 Journalisation et audit | auditd, rsyslog, logrotate |

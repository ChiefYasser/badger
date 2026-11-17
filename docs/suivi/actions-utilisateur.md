# Actions a realiser par le binome (hors code)

Liste des actions que l'automatisation ne peut pas faire a votre place. Cocher au fur et a mesure.

## Compte GitHub et depot

- [ ] **GitHub Student Developer Pack** (gratuit, https://education.github.com/pack, avec l'adresse
      EMSI) : il active GitHub Pro, indispensable pour deux exigences du guide sur un depot prive :
      la protection de la branche `main` avec revue obligatoire, et les relecteurs obligatoires de
      l'environnement `production`. Sans Pro, l'API renvoie « Upgrade to GitHub Pro or make this
      repository public ». Une fois Pro actif, executer :
      `gh api -X PUT repos/abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR/branches/main/protection --input scripts/github/protection-main.json`
      et `gh api -X PUT repos/abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR/environments/production --input scripts/github/environment-production.json`.
      En attendant, l'approbation de production passe par une issue GitHub (action manual-approval),
      ce qui garde une trace horodatee de l'approbateur.
- [ ] **Inviter Pr. NACIRI** au depot des que son identifiant GitHub est connu :
      `gh api -X PUT repos/abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR/collaborators/<identifiant> -f permission=pull`
- [ ] Yasser accepte l'invitation et clone le depot.
- [ ] **Publier chaque semaine** (dimanche avant 18h00) : les branches `week-02` a `week-06` existent
      en local sur le poste, chacune construite sur la precedente. `bash scripts/semaine/publier.sh 2`
      verifie l'absence de secret, pousse la branche et ouvre la pull request vers `main` avec le
      compte rendu comme description ; fusionner la pull request apres relecture par l'autre membre,
      puis passer a la semaine suivante. Ne jamais forcer un push (regle d'or du guide).

## Poste et laboratoire VMware

- [ ] Sous-reseaux VMware (PowerShell administrateur, commandes dans `docs/suivi/taches-semaine-01-nmar.md`).
- [ ] Appliance OPNsense installee depuis l'ISO (semaine 1), cle API creee (`infra/network/README.md`).
- [ ] `bash scripts/setup/lab-keys.sh` puis `bash scripts/setup/fetch-ova.sh` (600 Mo).
- [ ] VMs Linux : `make vms` (Terraform, module vmware_vm) ou installation manuelle selon
      `docs/suivi/taches-semaine-02-nmar.md` si ovftool pose probleme.
- [ ] Apres chaque redemarrage du poste : `bash scripts/setup/runner-up.sh` (runner CI) et
      `bash scripts/setup/floci-up.sh` (emulateur).

## Secrets a conserver hors du depot

| Secret | Ou le mettre |
|---|---|
| Mot de passe root OPNsense | gestionnaire de mots de passe personnel |
| Cle API OPNsense (`OPNSENSE_API_KEY`, `OPNSENSE_API_SECRET`) | Vault `secret/opnsense` ou variables d'environnement du poste |
| Mot de passe `vault_admin` PostgreSQL (`VAULT_DB_ADMIN_PASSWORD`) | variable d'environnement au moment du playbook, puis rotation par Vault |
| Cles WireGuard privees | restent sur chaque machine |
| Cles de descellement Vault (`vault-init.json`) | hors Git, chiffrees (semaine 4) |

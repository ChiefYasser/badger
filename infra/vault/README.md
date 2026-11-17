# HashiCorp Vault : gestion des secrets (CTL-SEC-01, CTL-SEC-02)

```
infra/vault/
├── values.yaml          # chart Helm hashicorp/vault : serveur autonome dans k3s, injecteur d'agent, UI
├── setup.sh             # initialisation, descellement, audit, politiques, methodes d'authentification, moteurs
├── rotation-demo.sh     # demonstration : identifiant dynamique, revocation, rotation du compte racine
└── policies/
    ├── pipeline.hcl     # role JWT GitHub : secrets de deploiement et identifiants dynamiques
    ├── badger-app.hcl   # role Kubernetes de l'application : identifiants dynamiques seulement
    └── admin-ops.hcl    # exploitation : rotation racine, audit
```

## Procedure d'initialisation et de descellement

1. `bash infra/vault/setup.sh` installe le chart, initialise Vault avec 5 parts de cle et un seuil de 3
   (`vault operator init -key-shares=5 -key-threshold=3`) et descelle avec trois parts.
2. Les parts et le jeton racine sont ecrits dans `~/.badger/vault-init.json` (mode 600), jamais dans
   le depot. Chaque membre du binome conserve deux parts dans son gestionnaire de mots de passe ; le
   fichier est chiffre avec `age` quand la variable `AGE_RECIPIENT` est definie.
3. Le jeton racine est revoque a la fin du script ; un jeton d'exploitation de 8 h (politique
   `admin-ops`) est genere a la place. En cas de besoin : `vault operator generate-root`.
4. Apres un redemarrage du noeud, Vault est scelle : `kubectl -n vault exec vault-0 -- vault operator unseal`
   trois fois (procedure documentee, exigee par le cahier des charges).

## Authentification du pipeline sans secret statique

Le workflow demande a GitHub un jeton OIDC (`permissions: id-token: write`), puis l'echange contre un
jeton Vault de 15 minutes avec `hashicorp/vault-action` (methode `jwt`, role `badger-pipeline`). Le
role n'accepte que les jetons dont la revendication `repository` est exactement
`abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR` et dont `environment` vaut `lab` ou `production`. Aucun
jeton n'est stocke dans les secrets GitHub.

## Identifiants de base de donnees dynamiques

Le moteur `database` se connecte a PostgreSQL (srv-db) avec le compte `vault_admin`, dont Vault tourne
immediatement le mot de passe (`rotate-root`). Le role `badger-app` cree un utilisateur PostgreSQL par
demande, valable 1 h (4 h au maximum), supprime a l'expiration ou a la revocation.

## Injection dans les pods

Le deploiement `badger-demo` porte les annotations `vault.hashicorp.com/agent-inject`. L'agent
s'authentifie avec le compte de service du pod (methode `kubernetes`, role `badger-app`), obtient un
identifiant dynamique et l'ecrit dans `/vault/secrets/db.json`. Aucun secret n'apparait dans les
manifestes ni dans les variables d'environnement.

## Demonstration de rotation

`bash infra/vault/rotation-demo.sh` produit `tests/resultats/vault/rotation-<horodatage>.json` :
creation, renouvellement, revocation anticipee, rotation racine. Le journal d'audit Vault
(`/vault/audit/audit.log`) est envoye a Loki par Alloy.

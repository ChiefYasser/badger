# FR : Politique Vault du pipeline (role JWT GitHub). Lecture des secrets de deploiement, obtention
#      d'identifiants de base de donnees a duree limitee, aucune administration.
# EN : Vault policy for the pipeline (GitHub JWT role). Reads deployment secrets, obtains short-lived
#      database credentials, no administration.
path "secret/data/badger/opnsense" {
  capabilities = ["read"]
}

path "secret/data/badger/alerting" {
  capabilities = ["read"]
}

path "database/creds/badger-app" {
  capabilities = ["read"]
}

path "sys/leases/renew" {
  capabilities = ["update"]
}

path "sys/leases/revoke" {
  capabilities = ["update"]
}

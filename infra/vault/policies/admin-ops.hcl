# FR : Politique d'exploitation du binome (rotation du compte racine de la base, lecture des journaux
#      d'audit) ; utilisee avec un jeton a duree limitee, jamais le jeton racine.
# EN : Team operations policy (database root rotation, audit log reading); used with a time-limited
#      token, never the root token.
path "database/rotate-root/badger-postgres" {
  capabilities = ["update"]
}

path "database/config/badger-postgres" {
  capabilities = ["read"]
}

path "sys/leases/lookup/database/creds/badger-app/*" {
  capabilities = ["read", "list"]
}

path "sys/audit" {
  capabilities = ["read", "list"]
}

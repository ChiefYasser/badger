# FR : Politique de l'application de demonstration (authentification Kubernetes via l'injecteur) :
#      uniquement des identifiants PostgreSQL dynamiques.
# EN : Demo application policy (Kubernetes auth through the injector): dynamic PostgreSQL credentials
#      only.
path "database/creds/badger-app" {
  capabilities = ["read"]
}

path "sys/leases/renew" {
  capabilities = ["update"]
}

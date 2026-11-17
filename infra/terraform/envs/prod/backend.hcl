# FR : Backend S3 sur Floci pour l'environnement prod. Les identifiants viennent des variables
#      d'environnement AWS_ACCESS_KEY_ID et AWS_SECRET_ACCESS_KEY (valeur "test" pour l'emulateur),
#      jamais de ce fichier.
# EN : S3 backend on Floci for the prod environment. Credentials come from the AWS_ACCESS_KEY_ID and
#      AWS_SECRET_ACCESS_KEY environment variables ("test" for the emulator), never from this file.
bucket       = "badger-tfstate"
key          = "prod/terraform.tfstate"
region       = "eu-west-3"
use_lockfile = true

endpoints = {
  s3 = "http://localhost:4566"
}

use_path_style              = true
skip_credentials_validation = true
skip_region_validation      = true
skip_requesting_account_id  = true
skip_metadata_api_check     = true
skip_s3_checksum            = true

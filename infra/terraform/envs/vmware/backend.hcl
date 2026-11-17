# FR : Backend S3 sur Floci pour l'environnement vmware (VMs du laboratoire). / EN : S3 backend on Floci for the vmware environment (lab VMs).
bucket       = "badger-tfstate"
key          = "vmware/terraform.tfstate"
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

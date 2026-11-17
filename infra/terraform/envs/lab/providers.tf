terraform {
  required_version = ">= 1.10.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.80.0, < 7.0.0"
    }
  }

  # FR : Etat distant verrouille, bucket S3 (Floci en laboratoire, S3 reel en production) avec
  #      verrouillage natif par fichier .tflock. Les parametres de connexion viennent de backend.hcl
  #      (terraform init -backend-config=backend.hcl), les identifiants de variables d'environnement.
  #      L'etat n'est jamais versionne dans Git.
  # EN : Locked remote state, S3 bucket (Floci in the lab, real S3 in production) with native .tflock
  #      locking. Connection settings come from backend.hcl, credentials from environment variables.
  #      The state is never committed to Git.
  backend "s3" {}
}

# FR : Fournisseur AWS pointe vers l'emulateur Floci. Pour un compte AWS reel, mettre aws_endpoint a null.
# EN : AWS provider pointed at the Floci emulator. For a real AWS account, set aws_endpoint to null.
# Source : https://registry.terraform.io/providers/hashicorp/aws/latest/docs#custom-service-endpoints
provider "aws" {
  region = var.aws_region

  skip_credentials_validation = var.aws_endpoint != null
  skip_metadata_api_check     = var.aws_endpoint != null
  skip_requesting_account_id  = var.aws_endpoint != null
  skip_region_validation      = var.aws_endpoint != null
  s3_use_path_style           = var.aws_endpoint != null

  # FR : Etiquettes obligatoires sur toutes les ressources (CTL-IAM-02).
  # EN : Mandatory tags on every resource (CTL-IAM-02).
  default_tags {
    tags = {
      Project            = "BADGER"
      Environment        = var.environment
      Owner              = "binome-lagrini-nmar"
      ManagedBy          = "terraform"
      DataClassification = "lab-fictive"
    }
  }

  endpoints {
    ec2            = var.aws_endpoint
    iam            = var.aws_endpoint
    sts            = var.aws_endpoint
    s3             = var.aws_endpoint
    kms            = var.aws_endpoint
    logs           = var.aws_endpoint
    cloudwatch     = var.aws_endpoint
    lambda         = var.aws_endpoint
    events         = var.aws_endpoint
    scheduler      = var.aws_endpoint
    sns            = var.aws_endpoint
    sqs            = var.aws_endpoint
    secretsmanager = var.aws_endpoint
    ssm            = var.aws_endpoint
    dynamodb       = var.aws_endpoint
    cloudtrail     = var.aws_endpoint
    config         = var.aws_endpoint
  }
}

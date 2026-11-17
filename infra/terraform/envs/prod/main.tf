# FR : Environnement prod, deploiement uniquement apres approbation manuelle (environnement GitHub
#      production, CTL-CI-01). Les modules sont
#      ajoutes semaine apres semaine (network en S1, encryption, security et compute en S2, cluster en S3,
#      serverless en S5).
# EN : Prod environment, deployed only after manual approval (GitHub production environment,
#      CTL-CI-01). Modules are added week by week
#      (network in W1, encryption, security and compute in W2, cluster in W3, serverless in W5).

locals {
  name_prefix = "badger-${var.environment}"
}

module "encryption" {
  source = "../../modules/encryption"

  name_prefix = local.name_prefix
}

module "network" {
  source = "../../modules/network"

  name_prefix         = local.name_prefix
  vpc_cidr            = var.vpc_cidr
  public_subnet_cidr  = var.public_subnet_cidr
  private_subnet_cidr = var.private_subnet_cidr
  availability_zone   = "${var.aws_region}a"
  kms_key_arn         = module.encryption.kms_key_arn
}

module "security" {
  source = "../../modules/security"

  name_prefix  = local.name_prefix
  vpc_id       = module.network.vpc_id
  vpc_cidr     = module.network.vpc_cidr
  kms_key_arn  = module.encryption.kms_key_arn
  admin_cidrs  = var.admin_cidrs
  onprem_cidrs = var.onprem_cidrs
}

module "compute" {
  source = "../../modules/compute"

  name_prefix         = local.name_prefix
  private_subnet_id   = module.network.private_subnet_id
  app_sg_id           = module.security.app_sg_id
  kms_key_arn         = module.encryption.kms_key_arn
  evidence_bucket_arn = "arn:aws:s3:::${module.security.evidence_bucket}"
}

module "serverless" {
  source = "../../modules/serverless"

  name_prefix     = local.name_prefix
  environment     = var.environment
  state_bucket    = "badger-tfstate"
  state_key       = "${var.environment}/terraform.tfstate"
  evidence_bucket = module.security.evidence_bucket
  kms_key_arn     = module.encryption.kms_key_arn
  aws_endpoint    = var.functions_aws_endpoint
  pushgateway_url = var.pushgateway_url
  ollama_url      = var.ollama_url
}

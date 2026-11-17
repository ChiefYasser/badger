output "vpc_id" {
  description = "Identifiant du VPC. / VPC id."
  value       = module.network.vpc_id
}

output "public_subnet_id" {
  description = "Sous-reseau public (Z1). / Public subnet (Z1)."
  value       = module.network.public_subnet_id
}

output "private_subnet_id" {
  description = "Sous-reseau prive (Z2). / Private subnet (Z2)."
  value       = module.network.private_subnet_id
}

output "flow_log_group_name" {
  description = "Groupe de journaux des flux VPC. / VPC flow log group."
  value       = module.network.flow_log_group_name
}

output "evidence_bucket" {
  description = "Bucket des preuves d'audit. / Audit evidence bucket."
  value       = module.security.evidence_bucket
}

output "app_private_ip" {
  description = "Adresse privee de l'instance applicative cloud. / Cloud application instance private IP."
  value       = module.compute.app_private_ip
}

output "alerts_topic_arn" {
  description = "Sujet SNS des alertes de derive. / Drift alerts SNS topic."
  value       = module.serverless.alerts_topic_arn
}

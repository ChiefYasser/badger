output "vpc_id" {
  description = "Identifiant du VPC cloud."
  value       = aws_vpc.this.id
}

output "vpc_cidr" {
  description = "Bloc CIDR du VPC."
  value       = aws_vpc.this.cidr_block
}

output "public_subnet_id" {
  description = "Identifiant du sous-reseau public (zone Z1)."
  value       = aws_subnet.public.id
}

output "private_subnet_id" {
  description = "Identifiant du sous-reseau prive (zone Z2)."
  value       = aws_subnet.private.id
}

output "flow_log_group_name" {
  description = "Nom du groupe de journaux CloudWatch recevant les journaux de flux VPC."
  value       = aws_cloudwatch_log_group.flow_logs.name
}

output "default_security_group_id" {
  description = "Groupe de securite par defaut, volontairement sans regle."
  value       = aws_default_security_group.this.id
}

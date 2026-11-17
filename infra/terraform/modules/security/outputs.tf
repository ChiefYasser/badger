output "logs_bucket" {
  description = "Bucket des journaux d'acces. / Access log bucket."
  value       = aws_s3_bucket.logs.id
}

output "evidence_bucket" {
  description = "Bucket des preuves d'audit (object lock). / Audit evidence bucket (object lock)."
  value       = aws_s3_bucket.evidence.id
}

output "web_sg_id" {
  description = "Groupe de securite de la couche web. / Web tier security group."
  value       = aws_security_group.web.id
}

output "app_sg_id" {
  description = "Groupe de securite de la couche applicative. / Application tier security group."
  value       = aws_security_group.app.id
}

output "db_sg_id" {
  description = "Groupe de securite de la couche donnees. / Data tier security group."
  value       = aws_security_group.db.id
}

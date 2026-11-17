output "kms_key_arn" {
  description = "ARN de la cle KMS du projet. / Project KMS key ARN."
  value       = aws_kms_key.this.arn
}

output "kms_key_id" {
  description = "Identifiant de la cle KMS. / KMS key id."
  value       = aws_kms_key.this.key_id
}

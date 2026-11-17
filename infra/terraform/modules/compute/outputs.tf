output "app_instance_id" {
  description = "Identifiant de l'instance applicative. / Application instance id."
  value       = aws_instance.app.id
}

output "app_private_ip" {
  description = "Adresse privee de l'instance applicative. / Application instance private IP."
  value       = aws_instance.app.private_ip
}

output "app_role_arn" {
  description = "Role IAM de l'instance. / Instance IAM role."
  value       = aws_iam_role.app.arn
}

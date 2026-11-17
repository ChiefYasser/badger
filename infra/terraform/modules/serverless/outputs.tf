output "alerts_topic_arn" {
  description = "ARN du sujet SNS des alertes. / Alerts SNS topic ARN."
  value       = aws_sns_topic.alerts.arn
}

output "function_names" {
  description = "Noms des fonctions deployees. / Deployed function names."
  value       = { for k, f in aws_lambda_function.function : k => f.function_name }
}

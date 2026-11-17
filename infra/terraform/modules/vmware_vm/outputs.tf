output "name" {
  description = "Nom de la VM. / VM name."
  value       = var.name
}

output "primary_address" {
  description = "Adresse de la premiere interface. / Address of the first interface."
  value       = var.interfaces[0].address
}

output "fingerprint" {
  description = "Empreinte de configuration (recreation si changement). / Configuration fingerprint."
  value       = local.fingerprint
}

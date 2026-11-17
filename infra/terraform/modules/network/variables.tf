variable "name_prefix" {
  description = "Prefixe de nommage des ressources, par exemple badger-lab."
  type        = string

  validation {
    condition     = can(regex("^badger-[a-z0-9-]+$", var.name_prefix))
    error_message = "Le prefixe doit commencer par badger- et ne contenir que des minuscules, chiffres et tirets."
  }
}

variable "vpc_cidr" {
  description = "Bloc CIDR du VPC cloud (voir docs/architecture/plan-adressage.md)."
  type        = string
  default     = "10.20.0.0/16"

  validation {
    condition     = can(cidrhost(var.vpc_cidr, 0))
    error_message = "vpc_cidr doit etre un bloc CIDR IPv4 valide."
  }
}

variable "public_subnet_cidr" {
  description = "Sous-reseau public (DMZ cloud, zone Z1)."
  type        = string
  default     = "10.20.1.0/24"
}

variable "private_subnet_cidr" {
  description = "Sous-reseau prive (zone Z2), herberge le noeud k3s et les charges applicatives."
  type        = string
  default     = "10.20.2.0/24"
}

variable "availability_zone" {
  description = "Zone de disponibilite utilisee pour les sous-reseaux."
  type        = string
  default     = "eu-west-3a"
}

variable "flow_logs_retention_days" {
  description = "Duree de retention des journaux de flux VPC dans CloudWatch Logs (jours)."
  type        = number
  default     = 365

  validation {
    condition     = var.flow_logs_retention_days >= 30
    error_message = "La retention des journaux de flux doit etre d'au moins 30 jours (exigence de tracabilite)."
  }
}

variable "kms_key_arn" {
  description = "Cle KMS pour chiffrer le groupe de journaux de flux. / KMS key encrypting the flow log group."
  type        = string
  default     = null
}

variable "tags" {
  description = "Etiquettes communes appliquees a toutes les ressources du module."
  type        = map(string)
  default     = {}
}

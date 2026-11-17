variable "name_prefix" {
  description = "Prefixe de nommage. / Naming prefix."
  type        = string
}

variable "private_subnet_id" {
  description = "Sous-reseau prive (Z2) des instances applicatives. / Private subnet (Z2) for application instances."
  type        = string
}

variable "app_sg_id" {
  description = "Groupe de securite de la couche applicative. / Application tier security group."
  type        = string
}

variable "kms_key_arn" {
  description = "Cle KMS pour le chiffrement des volumes. / KMS key for volume encryption."
  type        = string
}

variable "ami_id" {
  description = "AMI Ubuntu 24.04 (valeur d'emulation par defaut). / Ubuntu 24.04 AMI (emulator default)."
  type        = string
  default     = "ami-0badger24041ubuntu"
}

variable "instance_type" {
  description = "Type d'instance. / Instance type."
  type        = string
  default     = "t3.small"
}

variable "evidence_bucket_arn" {
  description = "ARN du bucket de preuves, pour un droit d'ecriture limite. / Evidence bucket ARN, for a scoped write permission."
  type        = string
}

variable "tags" {
  description = "Etiquettes communes. / Common tags."
  type        = map(string)
  default     = {}
}

variable "name_prefix" {
  description = "Prefixe de nommage, par exemple badger-lab. / Naming prefix, e.g. badger-lab."
  type        = string
}

variable "vpc_id" {
  description = "VPC dans lequel creer les groupes de securite. / VPC hosting the security groups."
  type        = string
}

variable "vpc_cidr" {
  description = "CIDR du VPC, utilise pour les flux internes. / VPC CIDR, used for internal traffic."
  type        = string
}

variable "admin_cidrs" {
  description = "Reseaux autorises a administrer (SSH) : zone CI/CD uniquement. / Networks allowed to administer (SSH): CI/CD zone only."
  type        = list(string)
  default     = ["10.10.10.254/32", "10.20.2.254/32"]

  validation {
    condition     = !contains(var.admin_cidrs, "0.0.0.0/0") && !contains(var.admin_cidrs, "::/0")
    error_message = "L'administration ne peut jamais etre ouverte a Internet. / Administration can never be open to the Internet."
  }
}

variable "onprem_cidrs" {
  description = "Reseaux du site on-premise joignables par le tunnel. / On-premise networks reachable through the tunnel."
  type        = list(string)
  default     = ["10.10.10.0/24", "10.10.20.0/24"]
}

variable "kms_key_arn" {
  description = "Cle KMS du projet (module encryption). / Project KMS key (encryption module)."
  type        = string
}

variable "evidence_retention_days" {
  description = "Duree de verrouillage des preuves (object lock, mode GOVERNANCE). / Evidence lock duration (object lock, GOVERNANCE mode)."
  type        = number
  default     = 365
}

variable "tags" {
  description = "Etiquettes communes. / Common tags."
  type        = map(string)
  default     = {}
}

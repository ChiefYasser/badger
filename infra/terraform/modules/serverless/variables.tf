variable "name_prefix" {
  description = "Prefixe de nommage. / Naming prefix."
  type        = string
}

variable "environment" {
  description = "Nom de l'environnement surveille. / Monitored environment name."
  type        = string
}

variable "state_bucket" {
  description = "Bucket de l'etat Terraform. / Terraform state bucket."
  type        = string
}

variable "state_key" {
  description = "Cle de l'etat Terraform a comparer. / Terraform state key to compare."
  type        = string
}

variable "evidence_bucket" {
  description = "Bucket des preuves (rapports de derive, index, incidents). / Evidence bucket."
  type        = string
}

variable "kms_key_arn" {
  description = "Cle KMS du projet. / Project KMS key."
  type        = string
}

variable "aws_endpoint" {
  description = "Point d'acces de l'emulateur pour les appels SDK depuis les fonctions (null sur AWS reel). / Emulator endpoint for SDK calls from the functions (null on real AWS)."
  type        = string
  default     = null
}

variable "pushgateway_url" {
  description = "Pushgateway Prometheus (metriques de derive). / Prometheus Pushgateway (drift metrics)."
  type        = string
  default     = ""
}

variable "ollama_url" {
  description = "URL d'Ollama (zone Z6). / Ollama URL (zone Z6)."
  type        = string
  default     = "http://host.docker.internal:11434"
}

variable "ollama_model" {
  description = "Modele local utilise pour l'enrichissement. / Local model used for enrichment."
  type        = string
  default     = "qwen2.5:3b"
}

variable "tags" {
  description = "Etiquettes communes. / Common tags."
  type        = map(string)
  default     = {}
}

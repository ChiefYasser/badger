variable "environment" {
  description = "Nom de l'environnement (lab ou prod)."
  type        = string
  default     = "prod"

  validation {
    condition     = contains(["lab", "prod"], var.environment)
    error_message = "environment doit valoir lab ou prod."
  }
}

variable "aws_region" {
  description = "Region AWS (Paris, la plus proche du Maroc)."
  type        = string
  default     = "eu-west-3"
}

variable "aws_endpoint" {
  description = "URL de l'emulateur Floci. Mettre null pour un compte AWS reel."
  type        = string
  default     = "http://localhost:4566"
}

variable "vpc_cidr" {
  description = "CIDR du VPC de l'environnement (lab : 10.21.0.0/16, prod : 10.20.0.0/16). / Environment VPC CIDR."
  type        = string
  default     = "10.20.0.0/16"
}

variable "public_subnet_cidr" {
  description = "Sous-reseau public (Z1). / Public subnet (Z1)."
  type        = string
  default     = "10.20.1.0/24"
}

variable "private_subnet_cidr" {
  description = "Sous-reseau prive (Z2). / Private subnet (Z2)."
  type        = string
  default     = "10.20.2.0/24"
}

variable "admin_cidrs" {
  description = "Reseaux autorises a administrer (zone CI/CD). / Networks allowed to administer (CI/CD zone)."
  type        = list(string)
  default     = ["10.10.10.254/32", "10.20.2.254/32"]
}

variable "onprem_cidrs" {
  description = "Reseaux du site on-premise joignables par le tunnel. / On-premise networks reachable through the tunnel."
  type        = list(string)
  default     = ["10.10.10.0/24", "10.10.20.0/24"]
}

variable "pushgateway_url" {
  description = "Pushgateway Prometheus joignable depuis les fonctions (vide pour desactiver). / Prometheus Pushgateway reachable from the functions (empty to disable)."
  type        = string
  default     = ""
}

variable "ollama_url" {
  description = "URL d'Ollama depuis les fonctions (conteneurs Floci). / Ollama URL from the functions (Floci containers)."
  type        = string
  default     = "http://host.docker.internal:11434"
}

variable "functions_aws_endpoint" {
  description = "Point d'acces de l'emulateur vu depuis les conteneurs Lambda (host.docker.internal), null sur AWS reel. / Emulator endpoint as seen from the Lambda containers (host.docker.internal), null on real AWS."
  type        = string
  default     = "http://host.docker.internal:4566"
}

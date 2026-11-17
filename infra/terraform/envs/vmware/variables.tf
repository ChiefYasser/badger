variable "ssh_public_key_file" {
  description = "Cle publique du laboratoire (scripts/setup/lab-keys.sh). / Lab public key."
  type        = string
  default     = "~/.ssh/badger_lab_ed25519.pub"
}

variable "ova_path" {
  description = "OVA Ubuntu 24.04 telecharge par scripts/setup/fetch-ova.sh. / Ubuntu 24.04 OVA downloaded by scripts/setup/fetch-ova.sh."
  type        = string
  default     = "~/.cache/badger/noble-server-cloudimg-amd64.ova"
}

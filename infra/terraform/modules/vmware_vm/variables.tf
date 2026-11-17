variable "name" {
  description = "Nom de la VM et nom d'hote. / VM and host name."
  type        = string
}

variable "cpus" {
  description = "Nombre de vCPU. / vCPU count."
  type        = number
  default     = 2
}

variable "memory_mb" {
  description = "Memoire en Mo. / Memory in MB."
  type        = number
  default     = 2048
}

variable "disk_gb" {
  description = "Taille du disque en Go. / Disk size in GB."
  type        = number
  default     = 20
}

variable "interfaces" {
  description = "Cartes reseau dans l'ordre : reseau VMware, adresse CIDR, passerelle facultative. / NICs in order: VMware network, CIDR address, optional gateway."
  type = list(object({
    vmnet   = string
    address = string
    gateway = optional(string)
    dns     = optional(list(string), ["10.10.10.1"])
  }))
}

variable "admin_user" {
  description = "Utilisateur d'administration cree par cloud-init. / Admin user created by cloud-init."
  type        = string
  default     = "badger"
}

variable "ssh_public_key" {
  description = "Cle publique SSH de l'administrateur (contenu). / Admin SSH public key (content)."
  type        = string
  sensitive   = false
}

variable "packages" {
  description = "Paquets installes au premier demarrage. / Packages installed at first boot."
  type        = list(string)
  default     = ["python3", "qemu-guest-agent", "open-vm-tools"]
}

variable "ova_path" {
  description = "Chemin local de l'OVA Ubuntu 24.04 (telecharge par scripts/setup/fetch-ova.sh). / Local path of the Ubuntu 24.04 OVA."
  type        = string
}

variable "vm_dir" {
  description = "Dossier Windows des VMs, vu depuis WSL. / Windows VM folder, as seen from WSL."
  type        = string
  default     = "/mnt/c/Users/oussa/VMs/badger"
}

variable "ovftool_path" {
  description = "Chemin d'ovftool.exe vu depuis WSL. / ovftool.exe path as seen from WSL."
  type        = string
  default     = "/mnt/c/Program Files (x86)/VMware/VMware Workstation/OVFTool/ovftool.exe"
}

variable "vmrun_path" {
  description = "Chemin de vmrun.exe vu depuis WSL. / vmrun.exe path as seen from WSL."
  type        = string
  default     = "/mnt/c/Program Files (x86)/VMware/VMware Workstation/vmrun.exe"
}

# FR : Module vmware_vm : cree une machine virtuelle VMware Workstation depuis l'image cloud Ubuntu
#      (OVA) avec cloud-init (utilisateur, cle SSH, adressage statique), sans aucune action manuelle.
#      Il n'existe pas de fournisseur Terraform officiel pour Workstation ; le module s'appuie sur
#      terraform_data et des provisioners local-exec qui pilotent ovftool et vmrun (livres avec
#      Workstation). Limite assumee et documentee dans le rapport.
# EN : vmware_vm module: creates a VMware Workstation virtual machine from the Ubuntu cloud image (OVA)
#      with cloud-init (user, SSH key, static addressing), with no manual action. There is no official
#      Terraform provider for Workstation; the module relies on terraform_data and local-exec
#      provisioners driving ovftool and vmrun (shipped with Workstation). Known limitation, documented in
#      the report.
# Sources : https://cloud-images.ubuntu.com/noble/, https://cloudinit.readthedocs.io/en/latest/reference/datasources/ovf.html

locals {
  user_data = templatefile("${path.module}/templates/user-data.yaml.tftpl", {
    hostname   = var.name
    admin_user = var.admin_user
    ssh_key    = var.ssh_public_key
    packages   = var.packages
  })
  # FR : adresses MAC fixes et deterministes (plage VMware 00:50:56:00-3F) derivees du nom de la VM,
  #      pour que netplan reconnaisse chaque carte quel que soit l'ordre de detection.
  # EN : fixed, deterministic MAC addresses (VMware range 00:50:56:00-3F) derived from the VM name, so
  #      netplan matches every NIC whatever the detection order.
  macs = [for idx, itf in var.interfaces : format("00:50:56:%02x:%02x:%02x",
    parseint(substr(sha1(var.name), 0, 2), 16) % 64,
    parseint(substr(sha1(var.name), 2, 2), 16),
    idx + 1,
  )]
  network_config = templatefile("${path.module}/templates/network-config.yaml.tftpl", {
    interfaces = var.interfaces
    macs       = local.macs
  })
  # FR : empreinte de la configuration : tout changement recree la VM (immuabilite).
  # EN : configuration fingerprint: any change recreates the VM (immutability).
  fingerprint = sha256(join("|", [var.name, var.cpus, var.memory_mb, var.disk_gb, local.user_data, local.network_config, jsonencode(var.interfaces)]))
}

resource "terraform_data" "vm" {
  # FR : vm_dir et vmrun sont copies dans input car un provisioner de destruction ne peut lire que self.
  # EN : vm_dir and vmrun are copied into input because a destroy provisioner can only read self.
  input = {
    name        = var.name
    fingerprint = local.fingerprint
    vm_dir      = var.vm_dir
    vmrun       = var.vmrun_path
  }

  triggers_replace = [local.fingerprint]

  provisioner "local-exec" {
    interpreter = ["bash", "-c"]
    command     = "bash '${path.module}/scripts/create-vm.sh'"
    environment = {
      VM_NAME        = var.name
      VM_DIR         = var.vm_dir
      VM_CPUS        = var.cpus
      VM_MEMORY_MB   = var.memory_mb
      VM_DISK_GB     = var.disk_gb
      VM_OVA_PATH    = var.ova_path
      VM_NETWORKS    = join(",", [for i in var.interfaces : i.vmnet])
      VM_MACS        = join(",", local.macs)
      VM_USER_DATA   = base64encode(local.user_data)
      VM_NETWORK_CFG = base64encode(local.network_config)
      VM_OVFTOOL     = var.ovftool_path
      VM_VMRUN       = var.vmrun_path
    }
  }

  provisioner "local-exec" {
    when        = destroy
    interpreter = ["bash", "-c"]
    command     = "bash '${path.module}/scripts/destroy-vm.sh'"
    environment = {
      VM_NAME  = self.input.name
      VM_DIR   = self.input.vm_dir
      VM_VMRUN = self.input.vmrun
    }
  }
}

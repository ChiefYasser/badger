# FR : Environnement vmware : les quatre machines virtuelles Linux du laboratoire (deux on-premise, deux
#      cloud), creees depuis le code par le module vmware_vm. L'appliance OPNsense est la seule machine
#      installee depuis son ISO (pas d'image cloud-init officielle), sa configuration est ensuite
#      entierement geree par Ansible. Etat distant sur le meme backend que les autres environnements.
# EN : vmware environment: the four Linux virtual machines of the lab (two on-premise, two cloud),
#      created from code by the vmware_vm module. The OPNsense appliance is the only machine installed
#      from its ISO (no official cloud-init image); its configuration is then fully managed by Ansible.
#      Remote state on the same backend as the other environments.
#      Memoire totale des VMs : 6,4 Go (avec OPNsense 1 Go) pour tenir dans les 16 Go du poste avec Docker Desktop.
#      Total VM memory: 6.4 GB (with the 1 GB OPNsense) to fit the 16 GB laptop alongside Docker Desktop.

terraform {
  required_version = ">= 1.10.0"

  backend "s3" {}
}

locals {
  ssh_public_key = trimspace(file(pathexpand(var.ssh_public_key_file)))
  ova_path       = pathexpand(var.ova_path)
}

module "srv_app" {
  source = "../../modules/vmware_vm"

  name           = "srv-app"
  cpus           = 1
  memory_mb      = 1024
  disk_gb        = 20
  ova_path       = local.ova_path
  ssh_public_key = local.ssh_public_key
  interfaces = [
    { vmnet = "VMnet1", address = "10.10.10.20/24", gateway = "10.10.10.1", dns = ["10.10.10.1"] },
  ]
}

module "srv_db" {
  source = "../../modules/vmware_vm"

  name           = "srv-db"
  cpus           = 1
  memory_mb      = 1536
  disk_gb        = 20
  ova_path       = local.ova_path
  ssh_public_key = local.ssh_public_key
  interfaces = [
    { vmnet = "VMnet2", address = "10.10.20.10/24", gateway = "10.10.20.1", dns = ["10.10.20.1"] },
  ]
}

module "gw_cloud" {
  source = "../../modules/vmware_vm"

  name           = "gw-cloud"
  cpus           = 1
  memory_mb      = 768
  disk_gb        = 10
  ova_path       = local.ova_path
  ssh_public_key = local.ssh_public_key
  interfaces = [
    { vmnet = "VMnet8", address = "192.168.100.20/24", gateway = "192.168.100.2", dns = ["192.168.100.2"] },
    { vmnet = "VMnet3", address = "10.20.2.1/24", dns = ["192.168.100.2"] },
  ]
}

module "k3s_cloud" {
  source = "../../modules/vmware_vm"

  name           = "k3s-cloud"
  cpus           = 2
  memory_mb      = 3072
  disk_gb        = 30
  ova_path       = local.ova_path
  ssh_public_key = local.ssh_public_key
  interfaces = [
    { vmnet = "VMnet3", address = "10.20.2.10/24", gateway = "10.20.2.1", dns = ["192.168.100.2"] },
  ]
}

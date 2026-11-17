#!/usr/bin/env bash
# FR : Cree et demarre une VM Workstation depuis l'OVA Ubuntu : ovftool convertit le disque, puis le
#      script ecrit son propre fichier vmx (cartes sur les VMnet du laboratoire, adresses MAC fixes,
#      controleur LSI Logic, reponses automatiques aux dialogues) et une image ISO « cidata » qui porte
#      la configuration cloud-init (source NoCloud), car Workstation ignore les proprietes OVF.
#      Appele par Terraform (module vmware_vm). Variables d'environnement : VM_NAME, VM_DIR, VM_CPUS,
#      VM_MEMORY_MB, VM_DISK_GB, VM_OVA_PATH, VM_NETWORKS (liste vmnet separee par des virgules),
#      VM_MACS (liste MAC separee par des virgules), VM_USER_DATA et VM_NETWORK_CFG (base64),
#      VM_OVFTOOL, VM_VMRUN.
# EN : Creates and starts a Workstation VM from the Ubuntu OVA: ovftool converts the disk, then the
#      script writes its own vmx file (NICs on the lab VMnets, fixed MAC addresses, LSI Logic
#      controller, automatic dialog answers) and a "cidata" ISO carrying the cloud-init configuration
#      (NoCloud datasource), because Workstation ignores OVF properties. Called by Terraform
#      (vmware_vm module). Environment variables as listed above.
set -euo pipefail

VM_PATH="${VM_DIR}/${VM_NAME}"
VMX="${VM_PATH}/${VM_NAME}.vmx"
WIN_VM_DIR="$(wslpath -w "${VM_DIR}")"
WIN_VM_PATH="$(wslpath -w "${VM_PATH}")"
WIN_OVA="$(wslpath -w "${VM_OVA_PATH}")"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "${VM_DIR}"

if [ -f "${VMX}" ]; then
  echo "VM ${VM_NAME} deja presente, arret pour reconfiguration / already present, stopping to reconfigure"
  "${VM_VMRUN}" -T ws stop "$(wslpath -w "${VMX}")" hard >/dev/null 2>&1 || true
  rm -rf "${VM_PATH}"
fi

echo "==> ovftool : import de ${VM_NAME} / importing ${VM_NAME}"
"${VM_OVFTOOL}" --acceptAllEulas --allowExtraConfig --noSSLVerify --name="${VM_NAME}" \
  "${WIN_OVA}" "${WIN_VM_DIR}" >/dev/null
VMDK="$(ls "${VM_PATH}"/*.vmdk | head -1)"
VMDK_NAME="$(basename "${VMDK}")"

# FR : Redimensionnement du disque si demande (l'OVA fait 10 Go). / EN : Disk resize when requested (the OVA is 10 GB).
VDISKMGR="$(dirname "${VM_VMRUN}")/vmware-vdiskmanager.exe"
if [ -x "${VDISKMGR}" ] && [ "${VM_DISK_GB}" -gt 10 ]; then
  "${VDISKMGR}" -x "${VM_DISK_GB}GB" "$(wslpath -w "${VMDK}")" >/dev/null 2>&1 || echo "redimensionnement ignore / resize skipped"
fi

# FR : Source de donnees cloud-init NoCloud : trois fichiers puis image ISO etiquetee cidata.
# EN : cloud-init NoCloud datasource: three files then an ISO image labelled cidata.
SEED="${VM_PATH}/cidata"
mkdir -p "${SEED}"
echo "${VM_USER_DATA}" | base64 -d > "${SEED}/user-data"
echo "${VM_NETWORK_CFG}" | base64 -d > "${SEED}/network-config"
printf 'instance-id: %s\nlocal-hostname: %s\n' "badger-${VM_NAME}" "${VM_NAME}" > "${SEED}/meta-data"
echo "==> cidata.iso : configuration cloud-init / cloud-init seed"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$(wslpath -w "${SCRIPT_DIR}/make-cidata.ps1")" \
  "$(wslpath -w "${SEED}")" "${WIN_VM_PATH}\\cidata.iso" | tr -d '\r'

# FR : Fichier vmx ecrit par le script (celui d'ovftool est remplace). / EN : vmx written by the script (ovftool's is replaced).
IFS=',' read -r -a NETS <<< "${VM_NETWORKS}"
IFS=',' read -r -a MACS <<< "${VM_MACS}"
{
  echo '.encoding = "UTF-8"'
  echo 'config.version = "8"'
  echo 'virtualHW.version = "19"'
  echo "displayName = \"${VM_NAME}\""
  echo 'guestOS = "ubuntu-64"'
  echo "numvcpus = \"${VM_CPUS}\""
  echo "memsize = \"${VM_MEMORY_MB}\""
  echo 'firmware = "bios"'
  echo 'scsi0.present = "TRUE"'
  echo 'scsi0.virtualDev = "lsilogic"'
  echo 'scsi0:0.present = "TRUE"'
  echo "scsi0:0.fileName = \"${VMDK_NAME}\""
  echo 'ide1:0.present = "TRUE"'
  echo 'ide1:0.deviceType = "cdrom-image"'
  echo 'ide1:0.fileName = "cidata.iso"'
  echo 'ide1:0.startConnected = "TRUE"'
  idx=0
  for net in "${NETS[@]}"; do
    echo "ethernet${idx}.present = \"TRUE\""
    echo "ethernet${idx}.connectionType = \"custom\""
    echo "ethernet${idx}.vnet = \"${net}\""
    echo "ethernet${idx}.virtualDev = \"e1000\""
    echo "ethernet${idx}.startConnected = \"TRUE\""
    echo "ethernet${idx}.addressType = \"static\""
    echo "ethernet${idx}.address = \"${MACS[$idx]}\""
    idx=$((idx + 1))
  done
  echo 'svga.present = "TRUE"'
  echo 'tools.syncTime = "TRUE"'
  echo 'msg.autoAnswer = "TRUE"'
  echo 'uuid.action = "keep"'
  echo 'guestinfo.badger.managed = "terraform"'
} > "${VMX}"

echo "==> vmrun : demarrage / starting ${VM_NAME}"
"${VM_VMRUN}" -T ws start "$(wslpath -w "${VMX}")" nogui
echo "VM ${VM_NAME} demarree / started"

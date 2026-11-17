#!/usr/bin/env bash
# FR : Arrete et supprime une VM creee par create-vm.sh. / EN : Stops and deletes a VM created by create-vm.sh.
set -uo pipefail
VMX="${VM_DIR}/${VM_NAME}/${VM_NAME}.vmx"
if [ -f "${VMX}" ]; then
  "${VM_VMRUN}" -T ws stop "$(wslpath -w "${VMX}")" hard >/dev/null 2>&1 || true
  "${VM_VMRUN}" -T ws deleteVM "$(wslpath -w "${VMX}")" >/dev/null 2>&1 || true
  rm -rf "${VM_DIR:?}/${VM_NAME}"
  echo "VM ${VM_NAME} supprimee / deleted"
else
  echo "VM ${VM_NAME} absente / not found"
fi

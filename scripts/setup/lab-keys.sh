#!/usr/bin/env bash
# FR : Genere la paire de cles SSH du laboratoire (ed25519) dans ~/.ssh, hors du depot. La cle publique
#      est injectee dans les VMs par cloud-init puis geree par le role Ansible base.
# EN : Generates the lab SSH key pair (ed25519) in ~/.ssh, outside the repository. The public key is
#      injected into the VMs by cloud-init then managed by the Ansible base role.
set -euo pipefail

KEY="${HOME}/.ssh/badger_lab_ed25519"
mkdir -p "${HOME}/.ssh"
chmod 700 "${HOME}/.ssh"

if [ -f "${KEY}" ]; then
  echo "Cle existante / Existing key: ${KEY}"
else
  ssh-keygen -t ed25519 -a 64 -N "" -C "badger-lab-$(whoami)" -f "${KEY}"
  echo "Cle generee / Key generated: ${KEY}"
fi
echo "Cle publique / Public key:"
cat "${KEY}.pub"

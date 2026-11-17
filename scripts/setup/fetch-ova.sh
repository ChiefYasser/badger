#!/usr/bin/env bash
# FR : Telecharge l'image cloud Ubuntu 24.04 (OVA VMware) et verifie sa somme SHA256 publiee.
#      Destination : ~/.cache/badger/noble-server-cloudimg-amd64.ova (hors Git).
# EN : Downloads the Ubuntu 24.04 cloud image (VMware OVA) and verifies its published SHA256 sum.
#      Destination: ~/.cache/badger/noble-server-cloudimg-amd64.ova (outside Git).
# Source : https://cloud-images.ubuntu.com/noble/current/
set -euo pipefail

BASE="https://cloud-images.ubuntu.com/noble/current"
NAME="noble-server-cloudimg-amd64.ova"
DEST_DIR="${HOME}/.cache/badger"
mkdir -p "${DEST_DIR}"

if [ ! -f "${DEST_DIR}/${NAME}" ]; then
  echo "==> Telechargement / Downloading ${NAME}"
  curl -fL --retry 5 -C - -o "${DEST_DIR}/${NAME}" "${BASE}/${NAME}"
fi
curl -fsSL -o "${DEST_DIR}/SHA256SUMS" "${BASE}/SHA256SUMS"
EXPECTED="$(grep " \*${NAME}$" "${DEST_DIR}/SHA256SUMS" | cut -d' ' -f1)"
ACTUAL="$(sha256sum "${DEST_DIR}/${NAME}" | cut -d' ' -f1)"
if [ "${EXPECTED}" != "${ACTUAL}" ]; then
  echo "Somme SHA256 invalide / Invalid SHA256 sum" >&2
  exit 1
fi
echo "OVA verifiee / verified: ${DEST_DIR}/${NAME}"

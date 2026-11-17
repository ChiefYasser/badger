#!/usr/bin/env bash
# FR : Installe l'outillage BADGER dans ~/.local/bin sans droits root. Utilise par les postes de
#      developpement et par le runner GitHub Actions auto-heberge. Versions epinglees pour la
#      reproductibilite, mises a jour volontaires uniquement.
# EN : Installs the BADGER toolchain into ~/.local/bin without root. Used by developer machines and by
#      the self-hosted GitHub Actions runner. Versions are pinned for reproducibility, updated on purpose.
# Sources : documentation officielle de chaque outil / official documentation of each tool
#           (docs/rapport/references.md).
set -euo pipefail

BIN="${HOME}/.local/bin"
mkdir -p "${BIN}"
export PATH="${BIN}:${PATH}"

ARCH="$(uname -m)"
case "${ARCH}" in
  x86_64) GOARCH="amd64" ;;
  aarch64) GOARCH="arm64" ;;
  *) echo "architecture non supportee / unsupported architecture: ${ARCH}" >&2; exit 1 ;;
esac

TERRAFORM_VERSION="1.17.2"
TFLINT_VERSION="0.66.0"
CONFTEST_VERSION="0.71.1"
OPA_VERSION="1.22.4"
TRIVY_VERSION="0.76.2"
SYFT_VERSION="1.57.1"
GITLEAKS_VERSION="8.30.1"
HELM_VERSION="4.3.2"
K3D_VERSION="5.9.0"
VAULT_VERSION="2.2.2"
COSIGN_VERSION="3.1.4"
KYVERNO_CLI_VERSION="1.20.0"

TMP="$(mktemp -d)"
trap 'rm -rf "${TMP}"' EXIT

have() { command -v "$1" >/dev/null 2>&1; }

# FR : Telechargement avec reprise. / EN : Download with retries.
fetch() {
  curl -fsSL --retry 3 -o "$2" "$1"
}

# FR : Les trois fonctions ci-dessous installent un binaire depuis une archive zip, une archive tar.gz
#      ou un fichier brut.
# EN : The three functions below install a binary from a zip archive, a tar.gz archive or a raw file.
install_zip_binary() {
  local name="$1" url="$2" inner="$3"
  echo "==> ${name}"
  fetch "${url}" "${TMP}/${name}.zip"
  unzip -oq "${TMP}/${name}.zip" -d "${TMP}/${name}"
  install -m 0755 "${TMP}/${name}/${inner}" "${BIN}/${name}"
}

install_tgz_binary() {
  local name="$1" url="$2" inner="$3"
  echo "==> ${name}"
  fetch "${url}" "${TMP}/${name}.tgz"
  mkdir -p "${TMP}/${name}"
  tar -xzf "${TMP}/${name}.tgz" -C "${TMP}/${name}"
  install -m 0755 "${TMP}/${name}/${inner}" "${BIN}/${name}"
}

install_raw_binary() {
  local name="$1" url="$2"
  echo "==> ${name}"
  fetch "${url}" "${TMP}/${name}"
  install -m 0755 "${TMP}/${name}" "${BIN}/${name}"
}

install_zip_binary terraform \
  "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_linux_${GOARCH}.zip" terraform

install_zip_binary vault \
  "https://releases.hashicorp.com/vault/${VAULT_VERSION}/vault_${VAULT_VERSION}_linux_${GOARCH}.zip" vault

install_zip_binary tflint \
  "https://github.com/terraform-linters/tflint/releases/download/v${TFLINT_VERSION}/tflint_linux_${GOARCH}.zip" tflint

install_tgz_binary conftest \
  "https://github.com/open-policy-agent/conftest/releases/download/v${CONFTEST_VERSION}/conftest_${CONFTEST_VERSION}_Linux_x86_64.tar.gz" conftest

install_raw_binary opa \
  "https://github.com/open-policy-agent/opa/releases/download/v${OPA_VERSION}/opa_linux_${GOARCH}_static"

install_tgz_binary trivy \
  "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz" trivy

install_tgz_binary syft \
  "https://github.com/anchore/syft/releases/download/v${SYFT_VERSION}/syft_${SYFT_VERSION}_linux_${GOARCH}.tar.gz" syft

install_tgz_binary gitleaks \
  "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz" gitleaks

install_tgz_binary helm \
  "https://get.helm.sh/helm-v${HELM_VERSION}-linux-${GOARCH}.tar.gz" "linux-${GOARCH}/helm"

install_raw_binary k3d \
  "https://github.com/k3d-io/k3d/releases/download/v${K3D_VERSION}/k3d-linux-${GOARCH}"

install_raw_binary cosign \
  "https://github.com/sigstore/cosign/releases/download/v${COSIGN_VERSION}/cosign-linux-${GOARCH}"

install_tgz_binary kyverno \
  "https://github.com/kyverno/kyverno/releases/download/v${KYVERNO_CLI_VERSION}/kyverno-cli_v${KYVERNO_CLI_VERSION}_linux_x86_64.tar.gz" kyverno

if ! have kubectl; then
  echo "==> kubectl"
  KUBECTL_VERSION="$(curl -fsSL https://dl.k8s.io/release/stable.txt)"
  install_raw_binary kubectl "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${GOARCH}/kubectl"
fi

# FR : Outils Python via uv (gestionnaire autonome, aucun paquet systeme requis). ansible-core fournit
#      les executables, ansible la collection communautaire.
# EN : Python tools via uv (standalone manager, no system package needed). ansible-core ships the
#      executables, ansible the community collections.
if ! have uv; then
  echo "==> uv"
  curl -fsSL https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="${BIN}" UV_NO_MODIFY_PATH=1 sh
fi
echo "==> checkov, ansible, ansible-lint, pre-commit, awscli"
uv tool install --quiet --python 3.12 checkov
uv tool install --quiet --python 3.12 --with ansible ansible-core
uv tool install --quiet --python 3.12 ansible-lint
uv tool install --quiet --python 3.12 pre-commit
uv tool install --quiet --python 3.12 awscli
uv tool update-shell >/dev/null 2>&1 || true

if ! grep -q '.local/bin' "${HOME}/.bashrc"; then
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> "${HOME}/.bashrc"
fi

echo
echo "Versions installees / Installed versions:"
for t in terraform tflint conftest opa checkov trivy syft gitleaks helm k3d kubectl vault cosign kyverno ansible ansible-lint pre-commit aws; do
  if have "$t"; then
    printf '  %-13s %s\n' "$t" "$("$t" --version 2>/dev/null | head -1 || "$t" version 2>/dev/null | head -1)"
  else
    printf '  %-13s ABSENT\n' "$t"
  fi
done

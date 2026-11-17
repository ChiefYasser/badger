#!/usr/bin/env bash
# FR : Installe et demarre le runner GitHub Actions auto-heberge de la zone CI/CD (WSL2, sans root).
#      Le jeton d'enregistrement est obtenu a la volee par gh (compte du proprietaire du depot) et
#      n'est jamais ecrit sur disque. Etiquette : badger-lab (CTL-CI-03).
# EN : Installs and starts the self-hosted GitHub Actions runner of the CI/CD zone (WSL2, no root).
#      The registration token is fetched on the fly by gh (repository owner account) and is never
#      written to disk. Label: badger-lab (CTL-CI-03).
# Source : https://docs.github.com/en/actions/hosting-your-own-runners
set -euo pipefail

REPO="${BADGER_REPO:-abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR}"
RUNNER_DIR="${RUNNER_DIR:-$HOME/actions-runner}"
RUNNER_VERSION="${RUNNER_VERSION:-2.338.2}"
RUNNER_NAME="${RUNNER_NAME:-badger-lab-$(hostname)}"
LOG="${RUNNER_DIR}/runner.log"

export PATH="$HOME/.local/bin:$PATH"
# FR : gh natif, ou gh.exe de Windows via l'interoperabilite WSL. / EN : native gh, or Windows gh.exe through WSL interop.
GH="$(command -v gh || command -v gh.exe)"

if [ ! -x "${RUNNER_DIR}/run.sh" ]; then
  echo "==> Telechargement du runner ${RUNNER_VERSION} / Downloading runner ${RUNNER_VERSION}"
  mkdir -p "${RUNNER_DIR}"
  curl -fsSL --retry 3 -o "${RUNNER_DIR}/runner.tgz" \
    "https://github.com/actions/runner/releases/download/v${RUNNER_VERSION}/actions-runner-linux-x64-${RUNNER_VERSION}.tar.gz"
  tar -xzf "${RUNNER_DIR}/runner.tgz" -C "${RUNNER_DIR}"
  rm -f "${RUNNER_DIR}/runner.tgz"
fi

if [ ! -f "${RUNNER_DIR}/.runner" ]; then
  echo "==> Enregistrement aupres de ${REPO} / Registering with ${REPO}"
  TOKEN="$("${GH}" api -X POST "repos/${REPO}/actions/runners/registration-token" --jq .token)"
  "${RUNNER_DIR}/config.sh" --unattended \
    --url "https://github.com/${REPO}" \
    --token "${TOKEN}" \
    --name "${RUNNER_NAME}" \
    --labels "self-hosted,linux,badger-lab" \
    --work "_work" \
    --replace
  unset TOKEN
fi

if pgrep -f "${RUNNER_DIR}/bin/Runner.Listener" >/dev/null 2>&1; then
  echo "==> Runner deja en cours d'execution / Runner already running"
else
  echo "==> Demarrage du runner (journal : ${LOG}) / Starting runner (log: ${LOG})"
  # FR : setsid detache le runner du terminal, il survit a la fermeture de la session.
  # EN : setsid detaches the runner from the terminal, it survives the session closing.
  setsid nohup "${RUNNER_DIR}/run.sh" >"${LOG}" 2>&1 < /dev/null &
  sleep 3
fi
tail -3 "${LOG}" || true

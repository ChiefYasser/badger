#!/usr/bin/env bash
# FR : Fonctions communes des scenarios de validation : horodatage, journal des etapes (injection,
#      detection, correction) et ecriture du rapport JSON dans tests/resultats/scenarios/.
# EN : Shared helpers for the validation scenarios: timestamps, step log (injection, detection,
#      correction) and JSON report in tests/resultats/scenarios/.
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"
export AWS_DEFAULT_REGION="${AWS_REGION:-eu-west-3}"

SCEN_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SCEN_OUT="${SCEN_ROOT}/tests/resultats/scenarios"
mkdir -p "${SCEN_OUT}"

scen_now() { date -u +%Y-%m-%dT%H:%M:%SZ; }
scen_epoch() { date -u +%s; }

scen_start() {
  # scen_start ID TITRE CONTROLE
  SCEN_ID="$1"; SCEN_TITLE="$2"; SCEN_CONTROL="$3"
  SCEN_STEPS=()
  SCEN_T0="$(scen_epoch)"
  echo "== ${SCEN_ID} : ${SCEN_TITLE} (${SCEN_CONTROL})"
}

scen_step() {
  # scen_step PHASE DETAIL   (phase : injection | detection | correction | info)
  local phase="$1" detail="$2" now
  now="$(scen_now)"
  SCEN_STEPS+=("{\"phase\":\"${phase}\",\"horodatage\":\"${now}\",\"detail\":\"${detail//\"/\\\"}\"}")
  printf '   %-10s %s  %s\n' "${phase}" "${now}" "${detail}"
}

scen_end() {
  # scen_end RESULTAT(detecte|non_detecte) MECANISME
  local result="$1" mechanism="$2" stamp file
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  file="${SCEN_OUT}/${SCEN_ID}-${stamp}.json"
  local elapsed=$(( $(scen_epoch) - SCEN_T0 ))
  {
    echo "{"
    echo "  \"scenario\": \"${SCEN_ID}\","
    echo "  \"titre\": \"${SCEN_TITLE}\","
    echo "  \"controle\": \"${SCEN_CONTROL}\","
    echo "  \"resultat\": \"${result}\","
    echo "  \"mecanisme\": \"${mechanism}\","
    echo "  \"duree_secondes\": ${elapsed},"
    echo "  \"commit\": \"$(git -C "${SCEN_ROOT}" rev-parse --short HEAD 2>/dev/null || echo inconnu)\","
    echo "  \"etapes\": [$(IFS=,; echo "${SCEN_STEPS[*]}")]"
    echo "}"
  } > "${file}"
  echo "   rapport : ${file#"${SCEN_ROOT}"/}  (${result}, ${elapsed} s)"
  [ "${result}" = "detecte" ]
}

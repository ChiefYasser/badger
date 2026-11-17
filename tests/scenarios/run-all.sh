#!/usr/bin/env bash
# FR : Execute les cinq scenarios de validation puis genere le rapport (tests/resultats/scenarios/rapport.md).
# EN : Runs the five validation scenarios then generates the report (tests/resultats/scenarios/rapport.md).
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../.." && pwd)"
ok=0; total=0
for s in s1-secret-commit s2-ssh-open s3-vulnerable-image s4-firewall-drift s5-privileged-pod; do
  total=$((total + 1))
  if bash "${HERE}/${s}.sh"; then ok=$((ok + 1)); fi
  echo
done
python3 "${ROOT}/scripts/grc/scenarios-report.py"
echo "== ${ok}/${total} scenarios detectes et bloques"
[ "${ok}" = "${total}" ]

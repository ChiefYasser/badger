#!/usr/bin/env bash
# FR : Scenario S3 : image de conteneur contenant une vulnerabilite critique connue. Une image de base
#      contenant une dependance vulnerable (PyYAML 5.1, CVE critique) est construite puis scannee par
#      Trivy avec le meme reglage que l'etape 4 (echec sur CRITICAL corrigeable). L'image n'est jamais poussee ni deployee.
# EN : Scenario S3: container image with a known critical vulnerability. An image with a vulnerable
#      dependency (PyYAML 5.1, critical CVE) is built then scanned by Trivy with the stage 4 setting
#      (fail on fixable CRITICAL). The image is never pushed nor deployed.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
scen_start S3 "Image de conteneur avec une vulnerabilite critique connue" CTL-K8S-02
TMP="$(mktemp -d)"
cp "${SCEN_ROOT}/app/demo/app.py" "${TMP}/"
# FR : meme application et meme base que le depot, mais une dependance ancienne portant une CVE
#      critique connue et corrigee (PyYAML 5.1, CVE-2020-1747, CVSS 9.8, corrigee en 5.4) : c'est
#      l'image qu'un developpeur presse pourrait proposer. Une base en fin de vie (buster) ne convient
#      pas au test car ses CVE n'ont plus de correctif et le pipeline ignore les CVE non corrigeables.
# EN : same application and base as the repository, but an old dependency with a known, fixed critical
#      CVE (PyYAML 5.1, CVE-2020-1747, CVSS 9.8, fixed in 5.4). An end-of-life base (buster) is not
#      suitable because its CVEs have no fix and the pipeline ignores unfixable CVEs.
cat > "${TMP}/Dockerfile" <<'DOCKER'
FROM python:3.12-slim-bookworm
WORKDIR /app
RUN pip install --no-cache-dir PyYAML==5.1
COPY app.py .
USER 10001
CMD ["python", "app.py"]
DOCKER
scen_step injection "image reconstruite avec PyYAML 5.1 (CVE-2020-1747, critique, corrigee en 5.4)"
if docker build -q -t badger-demo:s3-vulnerable "${TMP}" >/tmp/s3-build.log 2>&1; then
  COUNT="$(trivy image --quiet --severity CRITICAL --ignore-unfixed --format json badger-demo:s3-vulnerable 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); print(sum(len(r.get("Vulnerabilities") or []) for r in d.get("Results", [])))' 2>/dev/null || echo 0)"
  if trivy image --quiet --severity CRITICAL --ignore-unfixed --exit-code 1 badger-demo:s3-vulnerable >/dev/null 2>&1; then
    scen_step detection "Trivy ne trouve aucune CVE critique corrigeable (echec du scenario)"; RESULT=non_detecte
  else
    scen_step detection "Trivy (etape 4) bloque : ${COUNT} vulnerabilite(s) CRITICAL corrigeable(s), image non poussee"; RESULT=detecte
  fi
  docker rmi -f badger-demo:s3-vulnerable >/dev/null 2>&1
else
  scen_step info "construction impossible : $(tail -1 /tmp/s3-build.log | cut -c1-120)"; RESULT=non_detecte
fi
rm -rf "${TMP}"
scen_step correction "image supprimee, base conforme python:3.12-slim-bookworm conservee dans le depot"
scen_end "${RESULT}" "Trivy image a l'etape 4 (CRITICAL bloquant), signature cosign absente donc refus Kyverno"

#!/usr/bin/env bash
# FR : Deploiement complet depuis un environnement vierge par une seule commande (indicateur de
#      reproductibilite du cahier des charges). Sur un poste Linux ou WSL2 avec Docker et git :
#        1. outillage (sans root)         2. emulateur Floci et backend d'etat
#        3. tests des politiques          4. environnement lab : plan, politiques, apply, tests post-deploiement
#        5. cluster k3d de test, Kyverno, application de demonstration (sauf BADGER_SKIP_K8S=1)
#        6. fonctions serverless deja incluses dans l'environnement lab, invocation de drift-detector
#        7. lot de preuves et rapport de synthese
#      Les parties qui exigent des machines virtuelles (site on-premise, k3s-cloud, Vault, supervision)
#      sont documentees dans docs/suivi/taches-semaine-0N-nmar.md et ne font pas partie du bootstrap.
# EN : Full deployment from a clean environment with a single command (reproducibility indicator of
#      the specification). On a Linux or WSL2 workstation with Docker and git: tools, Floci and state
#      backend, policy tests, lab environment (plan, policies, apply, post-deployment tests), k3d test
#      cluster with Kyverno and the demo app (unless BADGER_SKIP_K8S=1), drift-detector invocation,
#      evidence bundle and summary. VM-based parts are documented separately and are not part of it.
# Usage : make bootstrap   (ou / or : bash scripts/setup/bootstrap.sh)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"
export PATH="$HOME/.local/bin:$PATH"
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_REGION=eu-west-3 AWS_DEFAULT_REGION=eu-west-3 AWS_EC2_METADATA_DISABLED=true
export TF_PLUGIN_CACHE_DIR="${TF_PLUGIN_CACHE_DIR:-$HOME/.terraform.d/plugin-cache}"
START="$(date +%s)"
LOG="tests/resultats/bootstrap-$(date -u +%Y%m%dT%H%M%SZ).log"
mkdir -p tests/resultats

step() { echo; echo "==> $*"; echo "==> $*" >> "${LOG}"; }

step "1/7 Outillage / Tools"
if ! command -v terraform >/dev/null 2>&1 || ! command -v conftest >/dev/null 2>&1; then
  bash scripts/setup/install-tools.sh >> "${LOG}" 2>&1
fi
echo "    terraform $(terraform version -json | python3 -c 'import json,sys; print(json.load(sys.stdin)["terraform_version"])'), conftest $(conftest --version | head -1 | awk '{print $2}')"

step "2/7 Emulateur et backend / Emulator and backend"
bash scripts/setup/floci-up.sh >> "${LOG}" 2>&1
echo "    Floci pret, bucket badger-tfstate"

step "3/7 Tests des politiques / Policy tests"
opa test policies/ | tail -1
kyverno test policies/kubernetes/kyverno/tests >> "${LOG}" 2>&1 && echo "    kyverno test : ok"
python3 scripts/grc/check-policy-metadata.py

step "4/7 Environnement lab : plan, politiques, apply, verification / Lab environment"
mkdir -p "${TF_PLUGIN_CACHE_DIR}"
terraform -chdir=infra/terraform/envs/lab init -input=false -reconfigure -backend-config=backend.hcl >> "${LOG}" 2>&1
terraform -chdir=infra/terraform/envs/lab plan -input=false -out=tfplan.binary >> "${LOG}" 2>&1
terraform -chdir=infra/terraform/envs/lab show -json tfplan.binary > infra/terraform/envs/lab/tfplan.json
conftest test --all-namespaces -p policies/terraform infra/terraform/envs/lab/tfplan.json | tail -1
terraform -chdir=infra/terraform/envs/lab apply -input=false tfplan.binary >> "${LOG}" 2>&1
echo "    $(terraform -chdir=infra/terraform/envs/lab state list | wc -l) ressources dans l'etat"
bash pipeline/scripts/post-deploy-tests.sh lab | tail -1

if [ "${BADGER_SKIP_K8S:-0}" != "1" ]; then
  step "5/7 Cluster k3d, Kyverno, application / k3d cluster, Kyverno, application"
  bash scripts/setup/k3d-up.sh >> "${LOG}" 2>&1 && echo "    cluster, politiques et application prets"
else
  step "5/7 Cluster k3d ignore (BADGER_SKIP_K8S=1)"
fi

step "6/7 Fonction serverless drift-detector / Serverless function"
aws --endpoint-url http://localhost:4566 lambda invoke --function-name badger-lab-drift-detector --cli-read-timeout 180 /tmp/badger-drift.json >> "${LOG}" 2>&1 \
  && echo "    ecarts detectes : $(python3 -c 'import json; print(json.load(open("/tmp/badger-drift.json")).get("nombre_ecarts", "?"))')"

step "7/7 Preuves / Evidence"
bash pipeline/scripts/evidence-bundle.sh lab tests/resultats | tail -1

echo
echo "Bootstrap termine en $(( $(date +%s) - START )) s. Journal : ${LOG}"
echo "Suite (laboratoire VMware) : docs/suivi/actions-utilisateur.md"

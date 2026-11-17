#!/usr/bin/env bash
# FR : Cluster k3s local de test (k3d, dans Docker) avec Kyverno et les politiques du depot, puis
#      deploiement de l'application de demonstration. Reproduit sur le poste ce que le role Ansible
#      k3s_server fait sur la VM k3s-cloud. Idempotent.
# EN : Local k3s test cluster (k3d, in Docker) with Kyverno and the repository policies, then
#      deployment of the demo application. Reproduces on the workstation what the k3s_server Ansible
#      role does on the k3s-cloud VM. Idempotent.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CLUSTER="${K3D_CLUSTER:-badger-lab}"
KYVERNO_CHART="${KYVERNO_CHART_VERSION:-3.10.0}"
IMAGE="ghcr.io/abedellah/badger-demo:main"
export PATH="$HOME/.local/bin:$PATH"

if ! k3d cluster list 2>/dev/null | grep -q "^${CLUSTER}"; then
  echo "==> Creation du cluster / Creating cluster ${CLUSTER}"
  k3d cluster create "${CLUSTER}" --agents 1 -p "8443:443@loadbalancer" -p "8080:80@loadbalancer" --wait --timeout 15m
fi
kubectl config use-context "k3d-${CLUSTER}" >/dev/null

echo "==> Kyverno ${KYVERNO_CHART}"
helm repo add kyverno https://kyverno.github.io/kyverno/ >/dev/null 2>&1 || true
helm repo update >/dev/null
helm upgrade --install kyverno kyverno/kyverno -n kyverno --create-namespace --version "${KYVERNO_CHART}" \
  --set admissionController.replicas=1 --set backgroundController.replicas=1 \
  --set cleanupController.replicas=1 --set reportsController.replicas=1 \
  --wait --timeout 20m >/dev/null

echo "==> Politiques Kyverno / Kyverno policies"
kubectl apply -f "${ROOT}/policies/kubernetes/kyverno/disallow-privileged.yaml" \
              -f "${ROOT}/policies/kubernetes/kyverno/require-pod-hardening.yaml"
# FR : la verification de signature exige une image publiee par le pipeline ; en local l'image est
#      construite sur place, la politique de signature est donc appliquee en mode Audit.
# EN : signature verification requires a pipeline-published image; locally the image is built on the
#      spot, so the signature policy is applied in Audit mode.
sed 's/validationActions: \[Deny\]/validationActions: [Audit]/' "${ROOT}/policies/kubernetes/kyverno/require-signed-images.yaml" | kubectl apply -f -

if ! docker image inspect "${IMAGE}" >/dev/null 2>&1; then
  echo "==> Construction locale de l'image / Local image build"
  docker build -q -t "${IMAGE}" "${ROOT}/app/demo"
fi
k3d image import "${IMAGE}" -c "${CLUSTER}" >/dev/null

echo "==> Application de demonstration / Demo application"
kubectl apply -k "${ROOT}/app/demo/k8s"
kubectl -n badger-demo rollout status deploy/badger-demo --timeout=180s
echo "==> Pret / Ready. Test : kubectl -n badger-demo port-forward svc/badger-demo 18080:80 ; curl http://127.0.0.1:18080/health"

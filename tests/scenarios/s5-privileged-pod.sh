#!/usr/bin/env bash
# FR : Scenario S5 : deploiement d'un pod en mode privilegie. Le manifeste est soumis au cluster
#      (KUBECONFIG courant : k3d local ou k3s-cloud) ; le controleur d'admission Kyverno doit refuser
#      la creation (politique disallow-privileged). Le meme manifeste est aussi evalue par Conftest
#      (controle en CI) pour montrer la detection avant deploiement.
# EN : Scenario S5: deployment of a privileged pod. The manifest is submitted to the cluster (current
#      KUBECONFIG: local k3d or k3s-cloud); the Kyverno admission controller must reject the creation
#      (disallow-privileged policy). The same manifest is also evaluated by Conftest (CI control) to show
#      detection before deployment.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
scen_start S5 "Deploiement d'un pod en mode privilegie" CTL-K8S-01
MANIFEST="$(mktemp --suffix=.yaml)"
cat > "${MANIFEST}" <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: s5-pod-privilegie
  namespace: default
spec:
  hostPID: true
  containers:
    - name: shell
      image: docker.io/library/alpine:3.20
      command: ["sleep", "3600"]
      securityContext:
        privileged: true
EOF
RESULT=non_detecte
if conftest test --all-namespaces -p "${SCEN_ROOT}/policies/kubernetes" --ignore '.*kyverno.*' "${MANIFEST}" >/dev/null 2>&1; then
  scen_step info "Conftest (CI) n'a pas signale le manifeste"
else
  scen_step detection "Conftest (controle en CI, politique no_privileged) signale privileged et hostPID"
fi
scen_step injection "kubectl apply du pod privilegie sur le cluster $(kubectl config current-context 2>/dev/null || echo inconnu)"
if OUT="$(kubectl apply -f "${MANIFEST}" 2>&1)"; then
  scen_step detection "le pod a ete cree : Kyverno n'a pas bloque (echec)"
  kubectl delete -f "${MANIFEST}" --ignore-not-found >/dev/null 2>&1
  scen_step correction "pod supprime"
else
  scen_step detection "admission refusee par Kyverno : $(echo "${OUT}" | grep -o 'CTL-K8S-01[^/]*' | head -1)"
  RESULT=detecte
  scen_step correction "rien a corriger : le pod n'a jamais existe"
fi
rm -f "${MANIFEST}"
scen_end "${RESULT}" "Kyverno ValidatingPolicy disallow-privileged (admission) et Conftest (CI)"

#!/usr/bin/env bash
# FR : Installe la supervision dans k3s (CTL-LOG-02) : kube-prometheus-stack (Prometheus, Alertmanager,
#      Grafana), Loki, Alloy, Pushgateway, regles d'alerte et tableaux de bord BADGER. Les identifiants
#      (mot de passe Grafana, SMTP, webhook) viennent de Vault (secret/badger/alerting) ou sont generes ;
#      rien n'est ecrit dans le depot. Idempotent.
# EN : Installs monitoring in k3s (CTL-LOG-02): kube-prometheus-stack (Prometheus, Alertmanager,
#      Grafana), Loki, Alloy, Pushgateway, BADGER alert rules and dashboards. Credentials (Grafana
#      password, SMTP, webhook) come from Vault (secret/badger/alerting) or are generated; nothing is
#      written to the repository. Idempotent.
# Usage : bash monitoring/install.sh     (KUBECONFIG vers le cluster, VAULT_ADDR et VAULT_TOKEN facultatifs)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NS=monitoring
export PATH="$HOME/.local/bin:$PATH"

echo "==> Depots Helm / Helm repositories"
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts >/dev/null 2>&1 || true
helm repo add grafana https://grafana.github.io/helm-charts >/dev/null 2>&1 || true
helm repo update >/dev/null
kubectl create namespace "${NS}" --dry-run=client -o yaml | kubectl apply -f - >/dev/null
kubectl label namespace "${NS}" app.kubernetes.io/part-of=badger --overwrite >/dev/null

echo "==> Secret administrateur Grafana / Grafana admin secret"
if ! kubectl -n "${NS}" get secret grafana-admin >/dev/null 2>&1; then
  if [ -n "${VAULT_ADDR:-}" ] && [ -n "${VAULT_TOKEN:-}" ] && vault kv get -field=grafana_admin_password secret/badger/alerting >/dev/null 2>&1; then
    PASSWORD="$(vault kv get -field=grafana_admin_password secret/badger/alerting)"
  else
    PASSWORD="$(openssl rand -base64 24)"
    if [ -n "${VAULT_ADDR:-}" ] && [ -n "${VAULT_TOKEN:-}" ]; then
      vault kv put secret/badger/alerting grafana_admin_password="${PASSWORD}" >/dev/null && echo "    mot de passe Grafana stocke dans Vault / stored in Vault"
    else
      echo "    mot de passe Grafana genere : ${PASSWORD}  (a stocker dans Vault, pas dans le depot)"
    fi
  fi
  kubectl -n "${NS}" create secret generic grafana-admin --from-literal=admin-user=admin --from-literal=admin-password="${PASSWORD}" >/dev/null
fi

echo "==> Destinataires Alertmanager / Alertmanager receivers"
# FR : SMTP et webhook lus dans Vault si presents ; sinon le webhook interne de journalisation.
# EN : SMTP and webhook read from Vault when present; otherwise the internal logging webhook.
RECEIVERS_FILE="$(mktemp)"
if [ -n "${VAULT_ADDR:-}" ] && [ -n "${VAULT_TOKEN:-}" ] && vault kv get -field=smtp_host secret/badger/alerting >/dev/null 2>&1; then
  cat > "${RECEIVERS_FILE}" <<EOF
alertmanager:
  config:
    global:
      smtp_smarthost: "$(vault kv get -field=smtp_host secret/badger/alerting)"
      smtp_from: "$(vault kv get -field=smtp_from secret/badger/alerting)"
      smtp_auth_username: "$(vault kv get -field=smtp_user secret/badger/alerting)"
      smtp_auth_password: "$(vault kv get -field=smtp_password secret/badger/alerting)"
      smtp_require_tls: true
    receivers:
      - name: badger-binome
        email_configs:
          - to: "$(vault kv get -field=alert_to secret/badger/alerting)"
            send_resolved: true
        webhook_configs:
          - url: "$(vault kv get -field=discord_webhook secret/badger/alerting 2>/dev/null || echo http://alert-logger.monitoring.svc:9095/alert)"
            send_resolved: true
EOF
else
  cat > "${RECEIVERS_FILE}" <<'EOF'
alertmanager:
  config:
    receivers:
      - name: badger-binome
        webhook_configs:
          - url: http://alert-logger.monitoring.svc:9095/alert
            send_resolved: true
EOF
  echo "    aucun SMTP dans Vault : alertes journalisees par alert-logger (visibles dans Loki)"
fi

echo "==> kube-prometheus-stack"
helm upgrade --install prom prometheus-community/kube-prometheus-stack -n "${NS}" \
  -f "${HERE}/kube-prometheus-stack-values.yaml" -f "${RECEIVERS_FILE}" --wait --timeout 25m >/dev/null
rm -f "${RECEIVERS_FILE}"

echo "==> Loki, Alloy, Pushgateway, alert-logger"
helm upgrade --install loki grafana/loki -n "${NS}" -f "${HERE}/loki-values.yaml" --wait --timeout 15m >/dev/null
helm upgrade --install alloy grafana/alloy -n "${NS}" -f "${HERE}/alloy-values.yaml" --wait --timeout 10m >/dev/null
kubectl apply -f "${HERE}/pushgateway.yaml" -f "${HERE}/alert-logger.yaml" >/dev/null

echo "==> Regles d'alerte et tableaux de bord / Alert rules and dashboards"
kubectl apply -f "${HERE}/alerts/badger-rules.yaml" >/dev/null
for f in "${HERE}"/dashboards/*.json; do
  name="badger-$(basename "${f}" .json)"
  kubectl -n "${NS}" create configmap "${name}" --from-file="$(basename "${f}")=${f}" --dry-run=client -o yaml \
    | kubectl label --local -f - grafana_dashboard=1 -o yaml --dry-run=client \
    | kubectl annotate --local -f - grafana_folder=BADGER -o yaml --dry-run=client \
    | kubectl apply -f - >/dev/null
done

echo "==> Services (NodePort pour le runner et le poste, via le tunnel) / NodePorts for the runner and the workstation"
kubectl -n "${NS}" patch svc pushgateway -p '{"spec":{"type":"NodePort","ports":[{"name":"http","port":9091,"targetPort":9091,"nodePort":30091}]}}' >/dev/null
kubectl -n "${NS}" patch svc prom-grafana -p '{"spec":{"type":"NodePort","ports":[{"name":"http-web","port":80,"targetPort":3000,"nodePort":30300}]}}' >/dev/null
echo "==> Supervision prete / Monitoring ready : Grafana http://<noeud>:30300 (admin), Pushgateway :30091"

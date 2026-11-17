#!/usr/bin/env bash
# FR : Initialise et configure Vault dans k3s (CTL-SEC-01, CTL-SEC-02) :
#        1. installation par Helm (values.yaml), initialisation (5 parts, seuil 3) et descellement ;
#           les cles et le jeton racine sont ecrits dans un fichier local hors Git, chiffre par age
#           si disponible ;
#        2. journal d'audit, politiques, methode jwt (GitHub OIDC, sans secret statique), methode
#           kubernetes (injecteur), moteur database PostgreSQL (identifiants dynamiques TTL 1 h),
#           moteur kv pour les secrets d'exploitation ;
#        3. revocation du jeton racine (un jeton d'exploitation limite est genere a la place).
#      Idempotent : chaque etape verifie l'etat avant d'agir.
# EN : Initialises and configures Vault in k3s (CTL-SEC-01, CTL-SEC-02): Helm install, init (5 shares,
#      threshold 3) and unseal with keys kept outside Git (age-encrypted when available); audit log,
#      policies, jwt auth (GitHub OIDC, no static secret), kubernetes auth (injector), PostgreSQL
#      database engine (dynamic credentials, 1 h TTL), kv engine; root token revoked afterwards.
#      Idempotent.
# Usage : bash infra/vault/setup.sh            (KUBECONFIG pointe vers le cluster cible)
#         VAULT_DB_ADMIN_PASSWORD=... DB_HOST=10.10.20.10 bash infra/vault/setup.sh
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${HERE}/../.." && pwd)"
NS="${VAULT_NAMESPACE_K8S:-vault}"
CHART_VERSION="${VAULT_CHART_VERSION:-0.31.0}"
INIT_FILE="${VAULT_INIT_FILE:-$HOME/.badger/vault-init.json}"
REPO="${BADGER_REPO:-abedellah/PFA-5IIR-SecureIaC-LAGRINI-NMAR}"
DB_HOST="${DB_HOST:-10.10.20.10}"
DB_NAME="${DB_NAME:-badger}"
DB_ADMIN_USER="${DB_ADMIN_USER:-vault_admin}"
DB_ADMIN_PASSWORD="${VAULT_DB_ADMIN_PASSWORD:-}"
export PATH="$HOME/.local/bin:$PATH"

mkdir -p "$(dirname "${INIT_FILE}")"
chmod 700 "$(dirname "${INIT_FILE}")"

echo "==> 1. Helm : chart hashicorp/vault ${CHART_VERSION}"
helm repo add hashicorp https://helm.releases.hashicorp.com >/dev/null 2>&1 || true
helm repo update >/dev/null
helm upgrade --install vault hashicorp/vault -n "${NS}" --create-namespace --version "${CHART_VERSION}" \
  -f "${HERE}/values.yaml" --wait --timeout 15m --force-conflicts >/dev/null
kubectl -n "${NS}" label namespace "${NS}" app.kubernetes.io/part-of=badger --overwrite >/dev/null
# FR : attendre que le conteneur tourne (il reste "non pret" tant que Vault est scelle, c'est normal).
# EN : wait for the container to run (it stays "not ready" while Vault is sealed, which is expected).
for _ in $(seq 1 60); do
  phase="$(kubectl -n "${NS}" get pod vault-0 -o jsonpath='{.status.phase}' 2>/dev/null || true)"
  [ "${phase}" = "Running" ] && break
  sleep 5
done
[ "${phase}" = "Running" ] || { echo "vault-0 n'est pas en cours d'execution / not running (${phase})" >&2; exit 1; }

vk() { kubectl -n "${NS}" exec -i vault-0 -- "$@"; }

echo "==> 2. Initialisation et descellement / Initialisation and unseal"
if vk vault status -format=json 2>/dev/null | grep -q '"initialized": true'; then
  echo "    deja initialise / already initialised"
else
  vk vault operator init -key-shares=5 -key-threshold=3 -format=json > "${INIT_FILE}"
  chmod 600 "${INIT_FILE}"
  echo "    cles ecrites dans ${INIT_FILE} (HORS GIT, a chiffrer et a partager par un canal sur)"
  echo "    keys written to ${INIT_FILE} (OUTSIDE GIT, encrypt and share through a secure channel)"
fi
for i in 0 1 2; do
  key="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['unseal_keys_b64'][$i])" "${INIT_FILE}")"
  vk vault operator unseal "${key}" >/dev/null
done
ROOT_TOKEN="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['root_token'])" "${INIT_FILE}")"
vlt() { kubectl -n "${NS}" exec -i vault-0 -- env VAULT_TOKEN="${ROOT_TOKEN}" vault "$@"; }

echo "==> 3. Journal d'audit / Audit log"
vlt audit list -format=json 2>/dev/null | grep -q '"file/"' || vlt audit enable file file_path=/vault/audit/audit.log >/dev/null

echo "==> 4. Politiques / Policies"
for p in pipeline badger-app admin-ops; do
  vlt policy write "${p}" - < "${HERE}/policies/${p}.hcl" >/dev/null
done

echo "==> 5. Methode jwt : GitHub Actions OIDC (aucun secret statique) / jwt auth: GitHub Actions OIDC"
vlt auth list -format=json | grep -q '"jwt/"' || vlt auth enable jwt >/dev/null
vlt write auth/jwt/config \
  oidc_discovery_url="https://token.actions.githubusercontent.com" \
  bound_issuer="https://token.actions.githubusercontent.com" >/dev/null
# FR : lie au depot et aux seuls environnements lab et production, jeton de 15 minutes.
# EN : bound to the repository and to the lab and production environments only, 15-minute token.
vlt write auth/jwt/role/badger-pipeline - >/dev/null <<EOF
{
  "role_type": "jwt",
  "user_claim": "actor",
  "bound_audiences": ["https://github.com/${REPO%%/*}"],
  "bound_claims_type": "glob",
  "bound_claims": {"repository": "${REPO}", "environment": "lab,production"},
  "token_policies": ["pipeline"],
  "token_ttl": "15m",
  "token_max_ttl": "30m"
}
EOF

echo "==> 6. Methode kubernetes : injecteur d'agent / kubernetes auth: agent injector"
vlt auth list -format=json | grep -q '"kubernetes/"' || vlt auth enable kubernetes >/dev/null
vlt write auth/kubernetes/config kubernetes_host="https://kubernetes.default.svc:443" >/dev/null
vlt write auth/kubernetes/role/badger-app \
  bound_service_account_names=badger-demo \
  bound_service_account_namespaces=badger-demo \
  token_policies=badger-app ttl=1h >/dev/null

echo "==> 7. Moteur kv (secrets d'exploitation) / kv engine"
vlt secrets list -format=json | grep -q '"secret/"' || vlt secrets enable -path=secret kv-v2 >/dev/null

echo "==> 8. Moteur database PostgreSQL : identifiants dynamiques (CTL-SEC-02) / PostgreSQL database engine"
vlt secrets list -format=json | grep -q '"database/"' || vlt secrets enable database >/dev/null
if [ -n "${DB_ADMIN_PASSWORD}" ]; then
  vlt write database/config/badger-postgres \
    plugin_name=postgresql-database-plugin \
    allowed_roles="badger-app" \
    connection_url="postgresql://{{username}}:{{password}}@${DB_HOST}:5432/${DB_NAME}?sslmode=require" \
    username="${DB_ADMIN_USER}" password="${DB_ADMIN_PASSWORD}" \
    password_authentication="scram-sha-256" >/dev/null
  # FR : Vault remplace immediatement le mot de passe d'administration par un mot de passe qu'il est seul a connaitre.
  # EN : Vault immediately replaces the admin password with one only it knows.
  vlt write -f database/rotate-root/badger-postgres >/dev/null
  echo "    mot de passe racine tourne par Vault / root password rotated by Vault"
else
  echo "    VAULT_DB_ADMIN_PASSWORD absent : connexion PostgreSQL non configuree (a faire une fois srv-db pret)"
fi
vlt write database/roles/badger-app \
  db_name=badger-postgres \
  creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; GRANT CONNECT ON DATABASE ${DB_NAME} TO \"{{name}}\"; GRANT USAGE, CREATE ON SCHEMA public TO \"{{name}}\"; GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO \"{{name}}\"; ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO \"{{name}}\";" \
  revocation_statements="REASSIGN OWNED BY \"{{name}}\" TO ${DB_ADMIN_USER}; DROP OWNED BY \"{{name}}\"; DROP ROLE IF EXISTS \"{{name}}\";" \
  default_ttl="1h" max_ttl="4h" >/dev/null

echo "==> 9. Jeton d'exploitation limite, puis revocation du jeton racine / Scoped ops token, root token revoked"
OPS_TOKEN="$(vlt token create -policy=admin-ops -ttl=8h -format=json | python3 -c "import json,sys; print(json.load(sys.stdin)['auth']['client_token'])")"
python3 - "${INIT_FILE}" "${OPS_TOKEN}" <<'EOF'
import json, sys
path, ops = sys.argv[1], sys.argv[2]
data = json.load(open(path))
data["ops_token_8h"] = ops
data["root_token_revoked"] = True
json.dump(data, open(path, "w"), indent=2)
EOF
vlt token revoke -self >/dev/null && echo "    jeton racine revoque / root token revoked (vault operator generate-root si besoin)"

if command -v age >/dev/null 2>&1 && [ -n "${AGE_RECIPIENT:-}" ]; then
  age -r "${AGE_RECIPIENT}" -o "${INIT_FILE}.age" "${INIT_FILE}" && shred -u "${INIT_FILE}" && echo "    ${INIT_FILE}.age chiffre / encrypted"
fi
echo "==> Vault pret / ready. UI : kubectl -n ${NS} port-forward svc/vault 8200:8200"

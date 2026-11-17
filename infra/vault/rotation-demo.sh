#!/usr/bin/env bash
# FR : Demonstration de la rotation (indicateur du cahier des charges, section E) : obtention d'un
#      identifiant dynamique, verification de sa duree de vie, revocation anticipee, puis rotation du
#      compte racine de la base par Vault. Produit un rapport horodate dans tests/resultats/vault/.
# EN : Rotation demonstration (specification section E): obtain a dynamic credential, check its TTL,
#      revoke it early, then rotate the database root account through Vault. Writes a timestamped
#      report in tests/resultats/vault/.
# Usage : VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=<jeton pipeline ou ops> bash infra/vault/rotation-demo.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT_DIR="${ROOT}/tests/resultats/vault"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="${OUT_DIR}/rotation-${STAMP}.json"
mkdir -p "${OUT_DIR}"
export PATH="$HOME/.local/bin:$PATH"

echo "== 1. Identifiant dynamique / Dynamic credential"
CRED="$(vault read -format=json database/creds/badger-app)"
LEASE="$(echo "${CRED}" | python3 -c 'import json,sys; print(json.load(sys.stdin)["lease_id"])')"
USER="$(echo "${CRED}" | python3 -c 'import json,sys; print(json.load(sys.stdin)["data"]["username"])')"
TTL="$(echo "${CRED}" | python3 -c 'import json,sys; print(json.load(sys.stdin)["lease_duration"])')"
echo "   utilisateur ${USER}, bail ${LEASE}, TTL ${TTL} s (mot de passe jamais affiche / password never printed)"

echo "== 2. Renouvellement puis revocation anticipee / Renew then early revocation"
vault lease renew -increment=600 "${LEASE}" >/dev/null && echo "   renouvele +600 s"
vault lease revoke "${LEASE}" >/dev/null && echo "   revoque : le role ${USER} est supprime de PostgreSQL"

echo "== 3. Rotation du compte racine (necessite la politique admin-ops) / Root rotation"
if vault write -f database/rotate-root/badger-postgres >/dev/null 2>&1; then
  ROTATED=true; echo "   mot de passe de vault_admin remplace par Vault"
else
  ROTATED=false; echo "   rotation racine non autorisee avec ce jeton (politique pipeline) : attendu"
fi

python3 - "${OUT}" "${STAMP}" "${USER}" "${LEASE}" "${TTL}" "${ROTATED}" <<'EOF'
import json, sys
out, stamp, user, lease, ttl, rotated = sys.argv[1:]
json.dump({
    "horodatage": stamp, "controle": "CTL-SEC-02",
    "identifiant_dynamique": {"utilisateur": user, "bail": lease, "ttl_secondes": int(ttl)},
    "revocation_anticipee": True, "rotation_racine": rotated == "true",
}, open(out, "w"), indent=2)
EOF
echo "== Rapport / Report : ${OUT#"${ROOT}"/}"

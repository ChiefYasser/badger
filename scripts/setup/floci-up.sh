#!/usr/bin/env bash
# FR : Demarre l'emulateur Floci et prepare le backend d'etat Terraform (bucket versionne, chiffre,
#      prive). Idempotent, peut etre relance sans effet de bord.
# EN : Starts the Floci emulator and prepares the Terraform state backend (versioned, encrypted,
#      private bucket). Idempotent, safe to re-run.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENDPOINT="${FLOCI_ENDPOINT:-http://localhost:4566}"
STATE_BUCKET="${TF_STATE_BUCKET:-badger-tfstate}"
REGION="${AWS_REGION:-eu-west-3}"

# FR : Identifiants fictifs acceptes par l'emulateur. / EN : Dummy credentials accepted by the emulator.
export AWS_ACCESS_KEY_ID="${AWS_ACCESS_KEY_ID:-test}"
export AWS_SECRET_ACCESS_KEY="${AWS_SECRET_ACCESS_KEY:-test}"
export AWS_DEFAULT_REGION="${REGION}"
export AWS_EC2_METADATA_DISABLED=true

echo "==> Demarrage de Floci / Starting Floci"
docker compose -f "${ROOT}/infra/local/docker-compose.yml" up -d

echo "==> Attente de ${ENDPOINT} / Waiting for ${ENDPOINT}"
for _ in $(seq 1 30); do
  if curl -fsS "${ENDPOINT}/_floci/health" >/dev/null 2>&1; then
    break
  fi
  sleep 2
done
curl -fsS "${ENDPOINT}/_floci/health" | head -c 120
echo

echo "==> Bucket d'etat / State bucket: ${STATE_BUCKET}"
if ! aws --endpoint-url "${ENDPOINT}" s3api head-bucket --bucket "${STATE_BUCKET}" >/dev/null 2>&1; then
  aws --endpoint-url "${ENDPOINT}" s3api create-bucket \
    --bucket "${STATE_BUCKET}" \
    --region "${REGION}" \
    --create-bucket-configuration "LocationConstraint=${REGION}" >/dev/null
fi
# FR : Versionnage (retour arriere de l'etat), acces public bloque, chiffrement par defaut.
# EN : Versioning (state rollback), public access blocked, default encryption.
aws --endpoint-url "${ENDPOINT}" s3api put-bucket-versioning \
  --bucket "${STATE_BUCKET}" \
  --versioning-configuration Status=Enabled
aws --endpoint-url "${ENDPOINT}" s3api put-public-access-block \
  --bucket "${STATE_BUCKET}" \
  --public-access-block-configuration \
  "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"
aws --endpoint-url "${ENDPOINT}" s3api put-bucket-encryption \
  --bucket "${STATE_BUCKET}" \
  --server-side-encryption-configuration \
  '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'

echo "==> Pret / Ready: s3://${STATE_BUCKET} sur ${ENDPOINT}"

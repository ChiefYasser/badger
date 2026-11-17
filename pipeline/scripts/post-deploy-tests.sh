#!/usr/bin/env bash
# FR : Tests de verification post-deploiement (etape 7). Verifie, depuis l'API cloud, que l'etat reel
#      correspond aux exigences de securite : journaux de flux actifs, buckets prives et chiffres, aucun
#      groupe de securite ouvrant un port d'administration a Internet, IMDSv2 sur les instances.
#      Resultats JSON dans tests/resultats/deploiement/<env>-<horodatage>.json (preuve CTL-GOV-02).
# EN : Post-deployment verification tests (stage 7). Checks, through the cloud API, that the real state
#      matches the security requirements: flow logs active, private encrypted buckets, no security group
#      opening an admin port to the Internet, IMDSv2 on instances. JSON results in
#      tests/resultats/deploiement/<env>-<timestamp>.json (evidence CTL-GOV-02).
# Usage : bash pipeline/scripts/post-deploy-tests.sh lab|prod
set -uo pipefail

ENV_NAME="${1:-lab}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENDPOINT="${FLOCI_ENDPOINT:-http://localhost:4566}"
PREFIX="badger-${ENV_NAME}"
OUT_DIR="${ROOT}/tests/resultats/deploiement"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="${OUT_DIR}/${ENV_NAME}-${STAMP}.json"
mkdir -p "${OUT_DIR}"

export AWS_ACCESS_KEY_ID="${AWS_ACCESS_KEY_ID:-test}"
export AWS_SECRET_ACCESS_KEY="${AWS_SECRET_ACCESS_KEY:-test}"
export AWS_DEFAULT_REGION="${AWS_REGION:-eu-west-3}"
export AWS_EC2_METADATA_DISABLED=true

aws_cli() { aws --endpoint-url "${ENDPOINT}" --output json "$@"; }

RESULTS=()
FAILED=0

record() {
  # record NOM CONTROLE OK|KO DETAIL
  local name="$1" control="$2" status="$3" detail="$4"
  RESULTS+=("{\"test\":\"${name}\",\"controle\":\"${control}\",\"statut\":\"${status}\",\"detail\":\"${detail//\"/\\\"}\"}")
  if [ "${status}" = "OK" ]; then
    echo "  OK  ${name} : ${detail}"
  else
    echo "  KO  ${name} : ${detail}"
    FAILED=$((FAILED + 1))
  fi
}

echo "== Tests post-deploiement ${ENV_NAME} (${ENDPOINT})"

# 1. FR : VPC present et journaux de flux actifs. / EN : VPC exists and flow logs active.
VPC_ID="$(aws_cli ec2 describe-vpcs --filters "Name=tag:Name,Values=${PREFIX}-vpc" --query 'Vpcs[0].VpcId' --output text 2>/dev/null)"
if [ -n "${VPC_ID}" ] && [ "${VPC_ID}" != "None" ]; then
  record "vpc_present" "CTL-NET-02" "OK" "${VPC_ID}"
  FLOW="$(aws_cli ec2 describe-flow-logs --filter "Name=resource-id,Values=${VPC_ID}" --query 'FlowLogs[?TrafficType==`ALL`] | length(@)' --output text 2>/dev/null)"
  if [ "${FLOW:-0}" -ge 1 ]; then record "flow_logs_actifs" "CTL-LOG-01" "OK" "${FLOW} journal(aux) de flux ALL"; else record "flow_logs_actifs" "CTL-LOG-01" "KO" "aucun journal de flux ALL"; fi
else
  record "vpc_present" "CTL-NET-02" "KO" "VPC ${PREFIX}-vpc introuvable"
fi

# 2. FR : Aucun groupe de securite n'ouvre 22/3389/5432 a Internet. / EN : No SG opens 22/3389/5432 to the Internet.
if [ -n "${VPC_ID}" ] && [ "${VPC_ID}" != "None" ]; then
  OPEN="$(aws_cli ec2 describe-security-groups --filters "Name=vpc-id,Values=${VPC_ID}" \
    --query 'SecurityGroups[].IpPermissions[?(FromPort<=`22` && ToPort>=`22`) || (FromPort<=`3389` && ToPort>=`3389`) || (FromPort<=`5432` && ToPort>=`5432`) || IpProtocol==`-1`][?IpRanges[?CidrIp==`0.0.0.0/0`] || Ipv6Ranges[?CidrIpv6==`::/0`]] | [] | length(@)' --output text 2>/dev/null)"
  if [ "${OPEN:-0}" -eq 0 ]; then record "sg_admin_fermes" "CTL-NET-01" "OK" "aucune regle d'administration ouverte a Internet"; else record "sg_admin_fermes" "CTL-NET-01" "KO" "${OPEN} regle(s) ouvrant un port d'administration a Internet"; fi
fi

# 3. FR : Buckets prives et chiffres. / EN : Private, encrypted buckets.
for suffix in logs evidence; do
  bucket="${PREFIX}-${suffix}"
  pab="$(aws_cli s3api get-public-access-block --bucket "${bucket}" --query 'PublicAccessBlockConfiguration' 2>/dev/null)"
  if echo "${pab}" | grep -q '"BlockPublicAcls": true' && echo "${pab}" | grep -q '"RestrictPublicBuckets": true'; then
    record "bucket_prive_${suffix}" "CTL-NET-02" "OK" "${bucket}"
  else
    record "bucket_prive_${suffix}" "CTL-NET-02" "KO" "${bucket} : blocage d'acces public absent ou incomplet"
  fi
  sse="$(aws_cli s3api get-bucket-encryption --bucket "${bucket}" --query 'ServerSideEncryptionConfiguration.Rules[0].ApplyServerSideEncryptionByDefault.SSEAlgorithm' --output text 2>/dev/null)"
  if [ "${sse}" = "aws:kms" ] || [ "${sse}" = "AES256" ]; then record "bucket_chiffre_${suffix}" "CTL-CRY-01" "OK" "${bucket} ${sse}"; else record "bucket_chiffre_${suffix}" "CTL-CRY-01" "KO" "${bucket} : chiffrement absent"; fi
done

# 4. FR : Verrouillage d'objets sur les preuves. / EN : Object lock on evidence.
LOCK="$(aws_cli s3api get-object-lock-configuration --bucket "${PREFIX}-evidence" --query 'ObjectLockConfiguration.ObjectLockEnabled' --output text 2>/dev/null)"
if [ "${LOCK}" = "Enabled" ]; then record "preuves_verrouillees" "CTL-GOV-02" "OK" "object lock actif"; else record "preuves_verrouillees" "CTL-GOV-02" "KO" "object lock inactif (${LOCK:-absent})"; fi

# 5. FR : IMDSv2 et aucune IP publique sur les instances. / EN : IMDSv2 and no public IP on instances.
INST="$(aws_cli ec2 describe-instances --filters "Name=tag:Project,Values=BADGER" "Name=tag:Environment,Values=${ENV_NAME}" "Name=instance-state-name,Values=running,pending" --query 'Reservations[].Instances[]' 2>/dev/null)"
COUNT="$(echo "${INST}" | python3 -c 'import sys,json; print(len(json.load(sys.stdin)))' 2>/dev/null || echo 0)"
if [ "${COUNT}" -gt 0 ]; then
  BAD_IMDS="$(echo "${INST}" | python3 -c 'import sys,json; print(sum(1 for i in json.load(sys.stdin) if i.get("MetadataOptions",{}).get("HttpTokens")!="required"))')"
  PUB="$(echo "${INST}" | python3 -c 'import sys,json; print(sum(1 for i in json.load(sys.stdin) if i.get("PublicIpAddress")))')"
  if [ "${BAD_IMDS}" -eq 0 ]; then record "imdsv2" "CTL-HRD-02" "OK" "${COUNT} instance(s) en IMDSv2"; else record "imdsv2" "CTL-HRD-02" "KO" "${BAD_IMDS} instance(s) sans IMDSv2"; fi
  if [ "${PUB}" -eq 0 ]; then record "instances_privees" "CTL-NET-02" "OK" "aucune IP publique"; else record "instances_privees" "CTL-NET-02" "KO" "${PUB} instance(s) avec IP publique"; fi
else
  record "instances" "CTL-HRD-02" "OK" "aucune instance en cours (${ENV_NAME})"
fi

# 6. FR : Application de demonstration si un kubeconfig est disponible. / EN : Demo app when a kubeconfig is available.
if command -v kubectl >/dev/null 2>&1 && kubectl get ns badger-demo >/dev/null 2>&1; then
  READY="$(kubectl -n badger-demo get deploy badger-demo -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo 0)"
  if [ "${READY:-0}" -ge 1 ]; then record "app_demo_prete" "CTL-K8S-02" "OK" "${READY} replica(s) prete(s)"; else record "app_demo_prete" "CTL-K8S-02" "KO" "aucun replica pret"; fi
fi

TOTAL=${#RESULTS[@]}
{
  echo "{"
  echo "  \"environnement\": \"${ENV_NAME}\","
  echo "  \"horodatage\": \"${STAMP}\","
  echo "  \"commit\": \"${GITHUB_SHA:-$(git -C "${ROOT}" rev-parse HEAD 2>/dev/null || echo inconnu)}\","
  echo "  \"total\": ${TOTAL},"
  echo "  \"echecs\": ${FAILED},"
  echo "  \"tests\": [$(IFS=,; echo "${RESULTS[*]}")]"
  echo "}"
} > "${OUT}"
echo "== ${TOTAL} tests, ${FAILED} echec(s), resultats : ${OUT#"${ROOT}"/}"
[ "${FAILED}" -eq 0 ]

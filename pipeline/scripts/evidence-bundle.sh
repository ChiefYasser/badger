#!/usr/bin/env bash
# FR : Constitue le lot de preuves d'une execution du pipeline (CTL-GOV-02) : rassemble les rapports
#      (SARIF, SBOM, resultats OPA et Kyverno, tests post-deploiement, approbation), ecrit un manifeste
#      avec l'empreinte SHA-256 de chaque fichier et les metadonnees de l'execution, signe le manifeste
#      avec cosign sans cle (identite OIDC GitHub, journal Rekor), puis archive le tout dans le bucket
#      badger-<env>-evidence (versionne, verrouille) et dans tests/resultats/preuves/.
# EN : Builds the evidence bundle of a pipeline run (CTL-GOV-02): gathers the reports (SARIF, SBOM,
#      OPA and Kyverno results, post-deployment tests, approval), writes a manifest with the SHA-256
#      of every file and the run metadata, signs the manifest with keyless cosign (GitHub OIDC
#      identity, Rekor log), then archives everything in the badger-<env>-evidence bucket (versioned,
#      locked) and in tests/resultats/preuves/.
# Usage : bash pipeline/scripts/evidence-bundle.sh <env> [dossier_des_rapports]
set -euo pipefail

ENV_NAME="${1:-lab}"
SRC="${2:-tests/resultats}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
RUN_ID="${GITHUB_RUN_ID:-local}"
SHA="${GITHUB_SHA:-$(git -C "${ROOT}" rev-parse HEAD 2>/dev/null || echo inconnu)}"
BUNDLE_NAME="preuves-${ENV_NAME}-${STAMP}-run${RUN_ID}"
WORK="${ROOT}/tests/resultats/preuves/${BUNDLE_NAME}"
BUCKET="badger-${ENV_NAME}-evidence"
ENDPOINT="${FLOCI_ENDPOINT:-http://localhost:4566}"
export AWS_ACCESS_KEY_ID="${AWS_ACCESS_KEY_ID:-test}" AWS_SECRET_ACCESS_KEY="${AWS_SECRET_ACCESS_KEY:-test}"
export AWS_DEFAULT_REGION="${AWS_REGION:-eu-west-3}" AWS_EC2_METADATA_DISABLED=true
export PATH="$HOME/.local/bin:$PATH"

mkdir -p "${WORK}"
echo "==> Collecte / Collecting into ${WORK#"${ROOT}"/}"
# FR : copie plate des rapports connus, sans secrets (les rapports sont des sorties d'outils).
# EN : flat copy of the known reports, no secrets (reports are tool outputs).
find "${SRC}" -type f \( -name '*.sarif' -o -name '*.spdx.json' -o -name 'conftest-*.json' -o -name '*-[0-9]*T[0-9]*Z.json' -o -name 'rotation-*.json' -o -name '*.dat' \) \
  -not -path '*/preuves/*' -print0 2>/dev/null | while IFS= read -r -d '' f; do
  cp "$f" "${WORK}/$(echo "${f#"${SRC}"/}" | tr '/' '_')"
done
if [ -n "${APPROVAL_JSON:-}" ] && [ -f "${APPROVAL_JSON}" ]; then
  cp "${APPROVAL_JSON}" "${WORK}/approbation.json"
fi

echo "==> Manifeste et empreintes / Manifest and hashes"
python3 - "${WORK}" "${ENV_NAME}" "${STAMP}" "${RUN_ID}" "${SHA}" <<'EOF'
import hashlib, json, os, sys
work, env, stamp, run_id, sha = sys.argv[1:]
files = sorted(f for f in os.listdir(work) if f not in ("manifest.json", "manifest.json.sig", "manifest.json.cert", "manifest.json.bundle"))
entries = []
for name in files:
    with open(os.path.join(work, name), "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    entries.append({"fichier": name, "sha256": digest, "taille": os.path.getsize(os.path.join(work, name))})
manifest = {
    "projet": "BADGER", "controle": "CTL-GOV-02", "environnement": env, "horodatage_utc": stamp,
    "execution": run_id, "commit": sha, "workflow": os.environ.get("GITHUB_WORKFLOW", "local"),
    "acteur": os.environ.get("GITHUB_ACTOR", os.environ.get("USER", "local")),
    "fichiers": entries, "nombre_fichiers": len(entries),
}
json.dump(manifest, open(os.path.join(work, "manifest.json"), "w"), indent=2, ensure_ascii=False)
print(f"    {len(entries)} fichier(s) hache(s)")
EOF

echo "==> Signature cosign sans cle / Keyless cosign signature"
if [ -n "${ACTIONS_ID_TOKEN_REQUEST_URL:-}" ]; then
  COSIGN_YES=true cosign sign-blob --bundle "${WORK}/manifest.json.bundle" "${WORK}/manifest.json" >/dev/null \
    && echo "    manifeste signe (Fulcio + Rekor) / manifest signed"
else
  echo "    hors GitHub Actions : signature ignoree, empreintes seules / outside GitHub Actions: signature skipped, hashes only"
fi

echo "==> Archivage S3 / S3 archive : s3://${BUCKET}/${BUNDLE_NAME}/"
if aws --endpoint-url "${ENDPOINT}" s3api head-bucket --bucket "${BUCKET}" >/dev/null 2>&1; then
  aws --endpoint-url "${ENDPOINT}" s3 cp "${WORK}" "s3://${BUCKET}/${BUNDLE_NAME}/" --recursive --only-show-errors
  echo "    archive, versions et verrouillage d'objets geres par le bucket / archived, versioning and object lock on the bucket"
else
  echo "    bucket ${BUCKET} indisponible : lot conserve localement / bucket unavailable: bundle kept locally"
fi
echo "==> Lot / Bundle : ${WORK#"${ROOT}"/} (${BUNDLE_NAME})"

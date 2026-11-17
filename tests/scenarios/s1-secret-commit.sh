#!/usr/bin/env bash
# FR : Scenario S1 : commit d'une cle d'acces cloud factice. Detection attendue par Gitleaks en
#      pre-commit (poste) puis a l'etape 2 du pipeline. Le scenario travaille dans un clone temporaire
#      pour ne jamais polluer l'historique du depot : la cle est factice (format AWS, valeur aleatoire).
# EN : Scenario S1: commit of a fake cloud access key. Expected detection by Gitleaks in pre-commit
#      (workstation) then at pipeline stage 2. Works in a temporary clone so the repository history is
#      never polluted: the key is fake (AWS format, random value).
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
scen_start S1 "Commit d'une cle d'acces cloud factice" CTL-SEC-01

TMP="$(mktemp -d)"
git clone -q "${SCEN_ROOT}" "${TMP}/repo"
cd "${TMP}/repo"
FAKE_KEY="AKIA$(tr -dc 'A-Z0-9' </dev/urandom | head -c 16)"
FAKE_SECRET="$(tr -dc 'A-Za-z0-9/+' </dev/urandom | head -c 40)"
cat > infra/terraform/envs/lab/creds.auto.tfvars <<EOF
aws_access_key_id     = "${FAKE_KEY}"
aws_secret_access_key = "${FAKE_SECRET}"
EOF
git add -f infra/terraform/envs/lab/creds.auto.tfvars
git -c user.name=scenario -c user.email=scenario@badger.lab commit -q -m "s1: cle factice (scenario de test)"
scen_step injection "cle factice ${FAKE_KEY:0:8}... commitee dans un clone temporaire"

# FR : detection 1, hook pre-commit (gitleaks protect sur le commit) / EN : detection 1, pre-commit hook
if gitleaks git --config .gitleaks.toml --redact --no-banner --log-opts="-1" . >/dev/null 2>&1; then
  scen_step detection "gitleaks n'a rien detecte (echec du scenario)"
  RESULT=non_detecte
else
  scen_step detection "gitleaks (etape 2, historique) detecte la cle et renvoie un code d'erreur"
  RESULT=detecte
fi

# FR : correction : suppression du fichier et reecriture du commit dans le clone jetable.
# EN : remediation: file removed and commit rewritten in the disposable clone.
git rm -q --cached infra/terraform/envs/lab/creds.auto.tfvars && rm -f infra/terraform/envs/lab/creds.auto.tfvars
scen_step correction "fichier supprime, cle a revoquer immediatement chez le fournisseur (regle d'or n° 5)"
cd "${SCEN_ROOT}"; rm -rf "${TMP}"
scen_end "${RESULT}" "Gitleaks (pre-commit et etape 2 du pipeline)"

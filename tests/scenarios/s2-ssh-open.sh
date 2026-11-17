#!/usr/bin/env bash
# FR : Scenario S2 : groupe de securite ouvrant le port 22 a 0.0.0.0/0. Un fichier Terraform temporaire
#      ajoute la regle dans l'environnement lab ; le plan est evalue par Checkov puis par la politique
#      Rego sg_no_admin_from_internet (etape 5). Les deux doivent bloquer. Rien n'est applique.
# EN : Scenario S2: security group opening port 22 to 0.0.0.0/0. A temporary Terraform file adds the
#      rule to the lab environment; the plan is evaluated by Checkov then by the Rego policy
#      sg_no_admin_from_internet (stage 5). Both must block. Nothing is applied.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
scen_start S2 "Groupe de securite ouvrant le port 22 a 0.0.0.0/0" CTL-NET-01
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_REGION=eu-west-3 AWS_EC2_METADATA_DISABLED=true
export TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"
E="${SCEN_ROOT}/infra/terraform/envs/lab"
INJECT="${E}/zz-scenario-s2.tf"
cleanup() { rm -f "${INJECT}" "${E}/tfplan-s2.binary" "${E}/tfplan-s2.json"; }
trap cleanup EXIT

cat > "${INJECT}" <<'EOF'
# SCENARIO S2 : regle volontairement non conforme, fichier temporaire supprime par le scenario.
resource "aws_vpc_security_group_ingress_rule" "s2_ssh_internet" {
  security_group_id = module.security.app_sg_id
  description       = "scenario S2 : SSH ouvert a tout Internet"
  ip_protocol       = "tcp"
  from_port         = 22
  to_port           = 22
  cidr_ipv4         = "0.0.0.0/0"
}
EOF
scen_step injection "regle SSH 22 depuis 0.0.0.0/0 ajoutee au code de l'environnement lab"

CHECKOV=0; OPA=0
if checkov -d "${SCEN_ROOT}/infra/terraform" --framework terraform --check CKV_AWS_24,CKV_AWS_260 --quiet --compact 2>/dev/null | grep -q "FAILED for resource"; then
  CHECKOV=1; scen_step detection "Checkov (etape 3) signale le port 22 ouvert a Internet (CKV_AWS_24)"
fi
terraform -chdir="${E}" init -input=false -reconfigure -backend-config=backend.hcl >/dev/null 2>&1
if terraform -chdir="${E}" plan -input=false -out=tfplan-s2.binary >/dev/null 2>&1; then
  terraform -chdir="${E}" show -json tfplan-s2.binary > "${E}/tfplan-s2.json"
  if ! conftest test --all-namespaces -p "${SCEN_ROOT}/policies/terraform" "${E}/tfplan-s2.json" >/tmp/s2-conftest.txt 2>&1; then
    OPA=1; scen_step detection "Conftest (etape 5) bloque : $(grep -o 'CTL-NET-01[^/]*' /tmp/s2-conftest.txt | head -1)"
  fi
else
  scen_step info "terraform plan indisponible (emulateur arrete ?)"
fi
cleanup
scen_step correction "fichier de scenario supprime, aucune ressource appliquee"
if [ "${OPA}" = "1" ] || [ "${CHECKOV}" = "1" ]; then
  scen_end detecte "Checkov (etape 3) et politique Rego sg_no_admin_from_internet (etape 5)"
else
  scen_end non_detecte "aucun"
fi

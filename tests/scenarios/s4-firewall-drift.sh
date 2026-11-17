#!/usr/bin/env bash
# FR : Scenario S4 : modification manuelle d'une regle de pare-feu hors du code. Deux variantes :
#        - laboratoire complet (OPNSENSE_API_KEY defini) : une regle sans prefixe "badger:" est ajoutee
#          par l'API comme le ferait un administrateur presse, puis opnsense-drift.py est execute comme
#          le fait le workflow drift toutes les 10 minutes ; la regle est ensuite supprimee ;
#        - hors ligne : un export modifie (regle manuelle injectee dans une copie de la reference) est
#          compare, ce qui valide le mecanisme de detection sans pare-feu.
#      Cote cloud, la fonction drift-detector est invoquee apres ouverture manuelle du port 22 par l'API.
# EN : Scenario S4: manual firewall rule change outside the code. Two variants: full lab (API key set):
#      a rule without the "badger:" prefix is added through the API, opnsense-drift.py runs like the
#      10-minute drift workflow, then the rule is removed; offline: a modified export (manual rule
#      injected in a copy of the reference) is compared, validating the detection mechanism without
#      a firewall. On the cloud side, drift-detector is invoked after opening port 22 through the API.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
scen_start S4 "Modification manuelle d'une regle de pare-feu hors du code" CTL-DRF-01
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_REGION=eu-west-3 AWS_EC2_METADATA_DISABLED=true
ENDPOINT="${FLOCI_ENDPOINT:-http://localhost:4566}"
RESULT=non_detecte

# ---- FR : volet pare-feu / EN : firewall part
REF="${SCEN_ROOT}/infra/network/opnsense/config-reference.xml"
if [ -n "${OPNSENSE_API_KEY:-}" ] && [ -f "${REF}" ]; then
  AUTH="$(printf '%s:%s' "${OPNSENSE_API_KEY}" "${OPNSENSE_API_SECRET}" | base64 -w0)"
  URL="${OPNSENSE_URL:-https://10.10.10.1}"
  UUID="$(curl -sk -H "Authorization: Basic ${AUTH}" -H 'Content-Type: application/json' -X POST "${URL}/api/firewall/filter/addRule" \
    -d '{"rule":{"enabled":"1","action":"pass","interface":"lan","direction":"in","protocol":"TCP","source_net":"any","destination_net":"any","destination_port":"22","description":"ouverture temporaire par l administrateur (hors code)"}}' | python3 -c 'import json,sys; print(json.load(sys.stdin).get("uuid",""))' 2>/dev/null)"
  curl -sk -H "Authorization: Basic ${AUTH}" -X POST "${URL}/api/firewall/filter/apply" >/dev/null
  scen_step injection "regle manuelle SSH ajoutee par l'API OPNsense (uuid ${UUID:0:8}...)"
  if python3 "${SCEN_ROOT}/pipeline/scripts/opnsense-drift.py" --url "${URL}" >/tmp/s4.txt 2>&1; then
    scen_step detection "opnsense-drift.py ne voit aucun ecart (echec)"
  else
    scen_step detection "opnsense-drift.py detecte la regle manuelle : $(grep -o '"manuelles": \[[^]]*\]' /tmp/s4.txt | head -1)"; RESULT=detecte
  fi
  if [ -n "${UUID}" ]; then
    curl -sk -H "Authorization: Basic ${AUTH}" -X POST "${URL}/api/firewall/filter/delRule/${UUID}" >/dev/null
    curl -sk -H "Authorization: Basic ${AUTH}" -X POST "${URL}/api/firewall/filter/apply" >/dev/null
    scen_step correction "regle manuelle supprimee par l'API, retour a la reference versionnee"
  fi
elif [ -f "${REF}" ]; then
  TMPX="$(mktemp --suffix=.xml)"
  python3 - "${REF}" "${TMPX}" <<'EOF'
import sys, xml.etree.ElementTree as ET
tree = ET.parse(sys.argv[1]); root = tree.getroot()
filt = root.find(".//filter") or root
rule = ET.SubElement(filt, "rule")
for tag, val in [("uuid", "00000000-s4-manuelle"), ("type", "pass"), ("interface", "lan"), ("protocol", "tcp"), ("descr", "ouverture temporaire par l administrateur (hors code)")]:
    ET.SubElement(rule, tag).text = val
src = ET.SubElement(rule, "source"); ET.SubElement(src, "any")
dst = ET.SubElement(rule, "destination"); ET.SubElement(dst, "any"); ET.SubElement(dst, "port").text = "22"
tree.write(sys.argv[2], encoding="utf-8", xml_declaration=True)
EOF
  scen_step injection "export OPNsense modifie hors ligne : regle manuelle SSH sans prefixe badger:"
  if python3 "${SCEN_ROOT}/pipeline/scripts/opnsense-drift.py" --current "${TMPX}" >/tmp/s4.txt 2>&1; then
    scen_step detection "aucun ecart detecte (echec)"
  else
    scen_step detection "opnsense-drift.py detecte 1 regle manuelle (mode hors ligne)"; RESULT=detecte
  fi
  rm -f "${TMPX}"
  scen_step correction "copie modifiee supprimee ; en laboratoire, la regle est retiree par l'API et firewall.yml re-applique"
else
  scen_step info "reference OPNsense absente : volet pare-feu non teste (executer firewall.yml)"
fi

# ---- FR : volet cloud, derive detectee par la fonction serverless / EN : cloud part, serverless drift-detector
if curl -fsS "${ENDPOINT}/_floci/health" >/dev/null 2>&1 && aws --endpoint-url "${ENDPOINT}" lambda get-function --function-name badger-lab-drift-detector >/dev/null 2>&1; then
  SG="$(aws --endpoint-url "${ENDPOINT}" ec2 describe-security-groups --filters Name=group-name,Values=badger-lab-sg-app --query 'SecurityGroups[0].GroupId' --output text)"
  aws --endpoint-url "${ENDPOINT}" ec2 authorize-security-group-ingress --group-id "${SG}" --protocol tcp --port 22 --cidr 0.0.0.0/0 >/dev/null 2>&1
  scen_step injection "port 22 ouvert a Internet a la main (API) sur ${SG}, hors Terraform"
  aws --endpoint-url "${ENDPOINT}" lambda invoke --function-name badger-lab-drift-detector --cli-read-timeout 120 /tmp/s4-lambda.json >/dev/null 2>&1
  N="$(python3 -c 'import json; print(json.load(open("/tmp/s4-lambda.json")).get("nombre_ecarts", 0))' 2>/dev/null || echo 0)"
  if [ "${N}" != "0" ]; then
    scen_step detection "drift-detector (Lambda, planifiee toutes les 10 min) signale ${N} ecart(s), alerte SNS publiee"; RESULT=detecte
  else
    scen_step detection "drift-detector n'a vu aucun ecart (echec)"
  fi
  aws --endpoint-url "${ENDPOINT}" ec2 revoke-security-group-ingress --group-id "${SG}" --protocol tcp --port 22 --cidr 0.0.0.0/0 >/dev/null 2>&1
  scen_step correction "regle manuelle revoquee, l'etat reel correspond de nouveau au code"
fi

scen_end "${RESULT}" "workflow drift (terraform plan + comparaison OPNsense) toutes les 10 min, fonction drift-detector, alerte Alertmanager / SNS"

# METADATA
# title: IMDSv2 obligatoire et supervision detaillee des instances / IMDSv2 required and detailed instance monitoring
# description: >
#   FR : Les instances EC2 exigent des jetons de session pour le service de metadonnees (IMDSv2),
#   limitent le nombre de sauts a 1 et activent la supervision detaillee.
#   EN : EC2 instances require session tokens for the metadata service (IMDSv2), limit hops to 1 and
#   enable detailed monitoring.
# custom:
#   controle: CTL-HRD-02
#   severite: haute
#   iso27001: ["A.8.9", "A.5.17"]
#   cis: ["CIS AWS Foundations v3.0 5.6"]
#   nist_800_53: ["CM-6", "IA-5"]
package terraform.imdsv2_required

import data.lib.tfplan
import rego.v1

deny contains msg if {
	some rc in tfplan.resources("aws_instance")
	options := object.get(tfplan.after(rc), "metadata_options", [])
	count([o | some o in options; o.http_tokens == "required"]) == 0
	msg := sprintf("[CTL-HRD-02] %s : IMDSv2 non impose (http_tokens = required attendu) / IMDSv2 not enforced", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_instance")
	some o in tfplan.after(rc).metadata_options
	o.http_put_response_hop_limit > 1
	msg := sprintf("[CTL-HRD-02] %s : hop limit %d, 1 attendu / hop limit %d, expected 1", [rc.address, o.http_put_response_hop_limit, o.http_put_response_hop_limit])
}

deny contains msg if {
	some rc in tfplan.resources("aws_instance")
	tfplan.after(rc).monitoring != true
	msg := sprintf("[CTL-HRD-02] %s : supervision detaillee desactivee / detailed monitoring disabled", [rc.address])
}

# METADATA
# title: Aucune IP publique sur les instances et sous-reseaux prives / No public IP on instances and private subnets
# description: >
#   FR : Les instances n'obtiennent pas d'adresse publique et aucun sous-reseau n'attribue d'IP
#   publique automatiquement ; l'exposition passe uniquement par la couche web (Z1).
#   EN : Instances get no public address and no subnet auto-assigns public IPs; exposure only goes
#   through the web tier (Z1).
# custom:
#   controle: CTL-NET-02
#   severite: haute
#   iso27001: ["A.8.20"]
#   cis: ["CIS AWS Foundations v3.0 5.6"]
#   nist_800_53: ["SC-7"]
package terraform.ec2_no_public_ip

import data.lib.tfplan
import rego.v1

deny contains msg if {
	some rc in tfplan.resources("aws_instance")
	tfplan.after(rc).associate_public_ip_address == true
	msg := sprintf("[CTL-NET-02] %s demande une IP publique / requests a public IP", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_subnet")
	tfplan.after(rc).map_public_ip_on_launch == true
	msg := sprintf("[CTL-NET-02] %s attribue des IP publiques automatiquement / auto-assigns public IPs", [rc.address])
}

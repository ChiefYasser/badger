# METADATA
# title: Groupe de securite par defaut sans regle / Empty default security group
# description: >
#   FR : Le groupe de securite par defaut de chaque VPC est gere par Terraform et ne contient aucune
#   regle d'entree ni de sortie.
#   EN : The default security group of every VPC is managed by Terraform and has no ingress nor
#   egress rule.
# custom:
#   controle: CTL-NET-03
#   severite: moyenne
#   iso27001: ["A.8.20"]
#   cis: ["CIS AWS Foundations v3.0 5.4"]
#   nist_800_53: ["SC-7(5)"]
package terraform.default_sg_empty

import data.lib.tfplan
import rego.v1

deny contains msg if {
	some rc in tfplan.resources("aws_default_security_group")
	count(object.get(tfplan.after(rc), "ingress", [])) > 0
	msg := sprintf("[CTL-NET-03] %s contient des regles d'entree / has ingress rules", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_default_security_group")
	count(object.get(tfplan.after(rc), "egress", [])) > 0
	msg := sprintf("[CTL-NET-03] %s contient des regles de sortie / has egress rules", [rc.address])
}

# FR : Un VPC sans gestion explicite du groupe par defaut garde les regles permissives d'AWS.
# EN : A VPC without explicit default group management keeps AWS permissive rules.
deny contains msg if {
	count(tfplan.resources("aws_vpc")) > count(tfplan.resources("aws_default_security_group"))
	msg := "[CTL-NET-03] chaque VPC doit declarer son aws_default_security_group / every VPC must declare its aws_default_security_group"
}

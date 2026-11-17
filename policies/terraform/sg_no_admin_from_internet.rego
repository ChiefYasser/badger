# METADATA
# title: Ports d'administration fermes a Internet / Admin ports closed to the Internet
# description: >
#   FR : Aucun groupe de securite n'autorise 22/tcp (SSH), 3389/tcp (RDP) ou 5432/tcp (PostgreSQL)
#   depuis 0.0.0.0/0 ou ::/0. Scenario de validation S2.
#   EN : No security group allows 22/tcp (SSH), 3389/tcp (RDP) or 5432/tcp (PostgreSQL) from
#   0.0.0.0/0 or ::/0. Validation scenario S2.
# custom:
#   controle: CTL-NET-01
#   severite: critique
#   iso27001: ["A.8.20", "A.8.21", "A.8.22"]
#   cis: ["CIS AWS Foundations v3.0 5.2", "CIS AWS Foundations v3.0 5.3"]
#   nist_800_53: ["SC-7", "AC-17"]
package terraform.sg_no_admin_from_internet

import data.lib.tfplan
import rego.v1

admin_ports := {22, 3389, 5432}

# FR : Regles d'entree declarees comme ressources separees (fournisseur AWS >= 5).
# EN : Ingress rules declared as standalone resources (AWS provider >= 5).
deny contains msg if {
	some rc in tfplan.resources("aws_vpc_security_group_ingress_rule")
	rule := tfplan.after(rc)
	cidr := object.get(rule, "cidr_ipv4", object.get(rule, "cidr_ipv6", ""))
	cidr in tfplan.internet_cidrs
	some port in admin_ports
	tfplan.covers_port(rule.from_port, rule.to_port, rule.ip_protocol, port)
	msg := sprintf("[CTL-NET-01] %s ouvre le port %d a %s / opens port %d to %s", [rc.address, port, cidr, port, cidr])
}

# FR : Regles d'entree declarees en bloc dans aws_security_group (ancienne syntaxe).
# EN : Ingress rules declared inline in aws_security_group (legacy syntax).
deny contains msg if {
	some rc in tfplan.resources("aws_security_group")
	some ingress in tfplan.after(rc).ingress
	some cidr in array.concat(object.get(ingress, "cidr_blocks", []), object.get(ingress, "ipv6_cidr_blocks", []))
	cidr in tfplan.internet_cidrs
	some port in admin_ports
	tfplan.covers_port(ingress.from_port, ingress.to_port, ingress.protocol, port)
	msg := sprintf("[CTL-NET-01] %s ouvre le port %d a %s / opens port %d to %s", [rc.address, port, cidr, port, cidr])
}

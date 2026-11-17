package terraform.sg_no_admin_from_internet_test

import data.terraform.sg_no_admin_from_internet as policy
import rego.v1

# FR : Test negatif, violation attendue : SSH ouvert a tout Internet (scenario S2).
# EN : Negative test, violation expected: SSH open to the whole Internet (scenario S2).
test_ssh_open_to_internet_is_denied if {
	plan := {"resource_changes": [{
		"address": "module.security.aws_vpc_security_group_ingress_rule.bad",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {
			"cidr_ipv4": "0.0.0.0/0", "from_port": 22, "to_port": 22, "ip_protocol": "tcp",
		}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_all_traffic_from_internet_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_vpc_security_group_ingress_rule.any",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {
			"cidr_ipv4": "0.0.0.0/0", "from_port": 0, "to_port": 0, "ip_protocol": "-1",
		}},
	}]}
	count(policy.deny) > 0 with input as plan
}

test_inline_ingress_rdp_ipv6_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_security_group.legacy",
		"type": "aws_security_group",
		"change": {"actions": ["create"], "after": {"ingress": [{
			"from_port": 3000, "to_port": 4000, "protocol": "tcp",
			"cidr_blocks": [], "ipv6_cidr_blocks": ["::/0"],
		}]}},
	}]}
	count(policy.deny) == 1 with input as plan
}

# FR : Test positif, conforme : HTTPS depuis Internet et SSH depuis la zone CI/CD seulement.
# EN : Positive test, compliant: HTTPS from the Internet and SSH from the CI/CD zone only.
test_https_from_internet_and_ssh_from_admin_are_allowed if {
	plan := {"resource_changes": [
		{
			"address": "aws_vpc_security_group_ingress_rule.https",
			"type": "aws_vpc_security_group_ingress_rule",
			"change": {"actions": ["create"], "after": {
				"cidr_ipv4": "0.0.0.0/0", "from_port": 443, "to_port": 443, "ip_protocol": "tcp",
			}},
		},
		{
			"address": "aws_vpc_security_group_ingress_rule.ssh_admin",
			"type": "aws_vpc_security_group_ingress_rule",
			"change": {"actions": ["create"], "after": {
				"cidr_ipv4": "10.10.10.254/32", "from_port": 22, "to_port": 22, "ip_protocol": "tcp",
			}},
		},
	]}
	count(policy.deny) == 0 with input as plan
}

# FR : Une ressource supprimee n'est pas evaluee. / EN : A deleted resource is not evaluated.
test_deleted_rule_is_ignored if {
	plan := {"resource_changes": [{
		"address": "aws_vpc_security_group_ingress_rule.old",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["delete"], "after": null},
	}]}
	count(policy.deny) == 0 with input as plan
}

package terraform.default_sg_empty_test

import data.terraform.default_sg_empty as policy
import rego.v1

vpc := {"address": "aws_vpc.this", "type": "aws_vpc", "change": {"actions": ["create"], "after": {"cidr_block": "10.20.0.0/16"}}}

test_default_sg_with_rules_is_denied if {
	plan := {"resource_changes": [vpc, {
		"address": "aws_default_security_group.this", "type": "aws_default_security_group",
		"change": {"actions": ["create"], "after": {"ingress": [{"from_port": 0, "to_port": 0, "protocol": "-1", "self": true}], "egress": []}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_vpc_without_default_sg_is_denied if {
	count(policy.deny) == 1 with input as {"resource_changes": [vpc]}
}

test_empty_default_sg_is_allowed if {
	plan := {"resource_changes": [vpc, {
		"address": "aws_default_security_group.this", "type": "aws_default_security_group",
		"change": {"actions": ["create"], "after": {"ingress": [], "egress": []}},
	}]}
	count(policy.deny) == 0 with input as plan
}

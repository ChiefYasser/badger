package terraform.ec2_no_public_ip_test

import data.terraform.ec2_no_public_ip as policy
import rego.v1

test_instance_with_public_ip_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_instance.app", "type": "aws_instance",
		"change": {"actions": ["create"], "after": {"associate_public_ip_address": true}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_subnet_auto_public_ip_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_subnet.public", "type": "aws_subnet",
		"change": {"actions": ["create"], "after": {"map_public_ip_on_launch": true}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_private_instance_and_subnet_are_allowed if {
	plan := {"resource_changes": [
		{
			"address": "aws_instance.app", "type": "aws_instance",
			"change": {"actions": ["create"], "after": {"associate_public_ip_address": false}},
		},
		{
			"address": "aws_subnet.private", "type": "aws_subnet",
			"change": {"actions": ["create"], "after": {"map_public_ip_on_launch": false}},
		},
	]}
	count(policy.deny) == 0 with input as plan
}

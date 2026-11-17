package terraform.imdsv2_required_test

import data.terraform.imdsv2_required as policy
import rego.v1

instance(after) := {"address": "aws_instance.app", "type": "aws_instance", "change": {"actions": ["create"], "after": after}}

test_optional_tokens_are_denied if {
	after := {"monitoring": true, "metadata_options": [{"http_tokens": "optional", "http_put_response_hop_limit": 1}]}
	count(policy.deny) == 1 with input as {"resource_changes": [instance(after)]}
}

test_missing_metadata_options_are_denied if {
	count(policy.deny) == 1 with input as {"resource_changes": [instance({"monitoring": true})]}
}

test_hop_limit_and_monitoring_are_denied if {
	after := {"monitoring": false, "metadata_options": [{"http_tokens": "required", "http_put_response_hop_limit": 2}]}
	count(policy.deny) == 2 with input as {"resource_changes": [instance(after)]}
}

test_hardened_instance_is_allowed if {
	after := {"monitoring": true, "metadata_options": [{"http_tokens": "required", "http_put_response_hop_limit": 1}]}
	count(policy.deny) == 0 with input as {"resource_changes": [instance(after)]}
}

package terraform.lambda_hardened_test

import data.terraform.lambda_hardened as policy
import rego.v1

fn(after) := {"address": "aws_lambda_function.drift", "type": "aws_lambda_function", "change": {"actions": ["create"], "after": after}}

test_old_runtime_is_denied if {
	after := {"runtime": "python3.8", "tracing_config": [{"mode": "Active"}]}
	count(policy.deny) == 1 with input as {"resource_changes": [fn(after)]}
}

test_env_without_kms_is_denied if {
	after := {"runtime": "python3.12", "environment": [{"variables": {"A": "b"}}], "tracing_config": [{"mode": "Active"}]}
	count(policy.deny) == 1 with input as {"resource_changes": [fn(after)]}
}

test_no_tracing_is_denied if {
	after := {"runtime": "python3.12", "tracing_config": [{"mode": "PassThrough"}]}
	count(policy.deny) == 1 with input as {"resource_changes": [fn(after)]}
}

test_hardened_function_is_allowed if {
	after := {"runtime": "python3.12", "kms_key_arn": "arn:aws:kms:eu-west-3:000000000000:key/abc", "environment": [{"variables": {"A": "b"}}], "tracing_config": [{"mode": "Active"}]}
	count(policy.deny) == 0 with input as {"resource_changes": [fn(after)]}
}

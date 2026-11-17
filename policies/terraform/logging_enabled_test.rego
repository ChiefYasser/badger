package terraform.logging_enabled_test

import data.terraform.logging_enabled as policy
import rego.v1

vpc := {"address": "aws_vpc.this", "type": "aws_vpc", "change": {"actions": ["create"], "after": {}}}

flow_log(kind) := {"address": "aws_flow_log.this", "type": "aws_flow_log", "change": {"actions": ["create"], "after": {"traffic_type": kind}}}

test_vpc_without_flow_log_is_denied if {
	count(policy.deny) == 1 with input as {"resource_changes": [vpc]}
}

test_flow_log_not_covering_all_traffic_is_denied if {
	count(policy.deny) == 1 with input as {"resource_changes": [vpc, flow_log("REJECT")]}
}

test_short_retention_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_cloudwatch_log_group.app", "type": "aws_cloudwatch_log_group",
		"change": {"actions": ["create"], "after": {"retention_in_days": 7}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_evidence_bucket_without_logging_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_s3_bucket.evidence", "type": "aws_s3_bucket",
		"change": {"actions": ["create"], "after": {"bucket": "badger-lab-evidence"}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_compliant_logging_is_allowed if {
	plan := {"resource_changes": [
		vpc, flow_log("ALL"),
		{
			"address": "aws_cloudwatch_log_group.app", "type": "aws_cloudwatch_log_group",
			"change": {"actions": ["create"], "after": {"retention_in_days": 90}},
		},
		{
			"address": "aws_s3_bucket.evidence", "type": "aws_s3_bucket",
			"change": {"actions": ["create"], "after": {"bucket": "badger-lab-evidence"}},
		},
		{
			"address": "aws_s3_bucket_logging.evidence", "type": "aws_s3_bucket_logging",
			"change": {"actions": ["create"], "after": {"bucket": "badger-lab-evidence"}},
		},
	]}
	count(policy.deny) == 0 with input as plan
}

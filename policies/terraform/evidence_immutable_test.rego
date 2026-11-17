package terraform.evidence_immutable_test

import data.terraform.evidence_immutable as policy
import rego.v1

name := "badger-lab-evidence"

bucket(lock) := {"address": "aws_s3_bucket.evidence", "type": "aws_s3_bucket", "change": {"actions": ["create"], "after": {"bucket": name, "object_lock_enabled": lock}}}

lock_cfg(days) := {"address": "aws_s3_bucket_object_lock_configuration.evidence", "type": "aws_s3_bucket_object_lock_configuration", "change": {"actions": ["create"], "after": {"bucket": name, "rule": [{"default_retention": [{"mode": "GOVERNANCE", "days": days}]}]}}}

versioning(status) := {"address": "aws_s3_bucket_versioning.evidence", "type": "aws_s3_bucket_versioning", "change": {"actions": ["create"], "after": {"bucket": name, "versioning_configuration": [{"status": status}]}}}

test_evidence_without_lock_is_denied if {
	count(policy.deny) == 3 with input as {"resource_changes": [bucket(false)]}
}

test_short_retention_is_denied if {
	count(policy.deny) == 1 with input as {"resource_changes": [bucket(true), lock_cfg(30), versioning("Enabled")]}
}

test_suspended_versioning_is_denied if {
	count(policy.deny) == 1 with input as {"resource_changes": [bucket(true), lock_cfg(365), versioning("Suspended")]}
}

test_immutable_evidence_is_allowed if {
	count(policy.deny) == 0 with input as {"resource_changes": [bucket(true), lock_cfg(365), versioning("Enabled")]}
}

test_other_buckets_are_ignored if {
	other := {"address": "aws_s3_bucket.logs", "type": "aws_s3_bucket", "change": {"actions": ["create"], "after": {"bucket": "badger-lab-logs", "object_lock_enabled": false}}}
	count(policy.deny) == 0 with input as {"resource_changes": [other]}
}

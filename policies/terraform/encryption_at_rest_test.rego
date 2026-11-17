package terraform.encryption_at_rest_test

import data.terraform.encryption_at_rest as policy
import rego.v1

test_unencrypted_root_volume_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_instance.app", "type": "aws_instance",
		"change": {"actions": ["create"], "after": {"root_block_device": [{"encrypted": false}]}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_bucket_without_sse_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_s3_bucket.logs", "type": "aws_s3_bucket",
		"change": {"actions": ["create"], "after": {"bucket": "badger-logs"}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_kms_without_rotation_is_denied if {
	plan := {"resource_changes": [{
		"address": "aws_kms_key.this", "type": "aws_kms_key",
		"change": {"actions": ["create"], "after": {"enable_key_rotation": false}},
	}]}
	count(policy.deny) == 1 with input as plan
}

test_encrypted_resources_are_allowed if {
	plan := {"resource_changes": [
		{
			"address": "aws_instance.app", "type": "aws_instance",
			"change": {"actions": ["create"], "after": {"root_block_device": [{"encrypted": true}]}},
		},
		{
			"address": "aws_s3_bucket.logs", "type": "aws_s3_bucket",
			"change": {"actions": ["create"], "after": {"bucket": "badger-logs"}},
		},
		{
			"address": "aws_s3_bucket_server_side_encryption_configuration.logs",
			"type": "aws_s3_bucket_server_side_encryption_configuration",
			"change": {"actions": ["create"], "after": {"bucket": "badger-logs"}},
		},
		{
			"address": "aws_kms_key.this", "type": "aws_kms_key",
			"change": {"actions": ["create"], "after": {"enable_key_rotation": true}},
		},
	]}
	count(policy.deny) == 0 with input as plan
}

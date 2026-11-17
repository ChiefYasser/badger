package terraform.s3_no_public_access_test

import data.terraform.s3_no_public_access as policy
import rego.v1

bucket(name) := {
	"address": sprintf("aws_s3_bucket.%s", [name]),
	"type": "aws_s3_bucket",
	"change": {"actions": ["create"], "after": {"bucket": name}},
}

block(name, flags) := {
	"address": sprintf("aws_s3_bucket_public_access_block.%s", [name]),
	"type": "aws_s3_bucket_public_access_block",
	"change": {"actions": ["create"], "after": object.union({"bucket": name}, flags)},
}

all_true := {
	"block_public_acls": true, "block_public_policy": true,
	"ignore_public_acls": true, "restrict_public_buckets": true,
}

# FR : Test negatif : bucket sans blocage. / EN : Negative test: bucket without block.
test_bucket_without_block_is_denied if {
	count(policy.deny) == 1 with input as {"resource_changes": [bucket("badger-logs")]}
}

# FR : Test negatif : blocage incomplet. / EN : Negative test: incomplete block.
test_partial_block_is_denied if {
	flags := object.union(all_true, {"restrict_public_buckets": false})
	plan := {"resource_changes": [bucket("badger-logs"), block("badger-logs", flags)]}
	count(policy.deny) == 1 with input as plan
}

test_public_acl_is_denied if {
	plan := {"resource_changes": [bucket("b"), block("b", all_true), {
		"address": "aws_s3_bucket_acl.b", "type": "aws_s3_bucket_acl",
		"change": {"actions": ["create"], "after": {"bucket": "b", "acl": "public-read"}},
	}]}
	count(policy.deny) == 1 with input as plan
}

# FR : Test positif : blocage complet, nom de bucket connu. / EN : Positive test: complete block, known bucket name.
test_fully_blocked_bucket_is_allowed if {
	plan := {"resource_changes": [bucket("badger-evidence"), block("badger-evidence", all_true)]}
	count(policy.deny) == 0 with input as plan
}

# FR : Test positif : nom inconnu au plan (bucket = aws_s3_bucket.logs.id), resolu par la configuration
#      d'un module. / EN : Positive test: name unknown at plan time, resolved through module configuration.
test_block_referenced_in_module_configuration_is_allowed if {
	plan := {
		"resource_changes": [
			{"address": "module.security.aws_s3_bucket.logs", "type": "aws_s3_bucket", "change": {"actions": ["create"], "after": {"bucket": "badger-lab-logs"}}},
			{"address": "module.security.aws_s3_bucket_public_access_block.logs", "type": "aws_s3_bucket_public_access_block", "change": {"actions": ["create"], "after": all_true, "after_unknown": {"bucket": true}}},
		],
		"configuration": {"root_module": {"module_calls": {"security": {"module": {"resources": [
			{"address": "aws_s3_bucket.logs", "mode": "managed", "type": "aws_s3_bucket", "expressions": {"bucket": {"constant_value": "badger-lab-logs"}}},
			{"address": "aws_s3_bucket_public_access_block.logs", "mode": "managed", "type": "aws_s3_bucket_public_access_block", "expressions": {"bucket": {"references": ["aws_s3_bucket.logs.id", "aws_s3_bucket.logs"]}}},
		]}}}}},
	}
	count(policy.deny) == 0 with input as plan
}

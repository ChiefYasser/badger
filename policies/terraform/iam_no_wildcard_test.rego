package terraform.iam_no_wildcard_test

import data.terraform.iam_no_wildcard as policy
import rego.v1

role_policy(doc) := {
	"address": "aws_iam_role_policy.app", "type": "aws_iam_role_policy",
	"change": {"actions": ["create"], "after": {"policy": json.marshal(doc)}},
}

test_star_on_star_is_denied if {
	doc := {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}
	count(policy.deny) == 1 with input as {"resource_changes": [role_policy(doc)]}
}

test_service_wildcard_on_star_is_denied if {
	doc := {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": ["s3:*"], "Resource": ["*"]}]}
	count(policy.deny) == 1 with input as {"resource_changes": [role_policy(doc)]}
}

test_scoped_policy_is_allowed if {
	doc := {"Version": "2012-10-17", "Statement": [
		{"Effect": "Allow", "Action": ["s3:PutObject"], "Resource": ["arn:aws:s3:::badger-lab-evidence/app/*"]},
		{"Effect": "Allow", "Action": ["logs:PutLogEvents"], "Resource": "arn:aws:logs:*:*:log-group:/badger/app:*"},
	]}
	count(policy.deny) == 0 with input as {"resource_changes": [role_policy(doc)]}
}

test_deny_statement_with_wildcard_is_allowed if {
	doc := {"Version": "2012-10-17", "Statement": [{"Effect": "Deny", "Action": "*", "Resource": "*", "Condition": {"Bool": {"aws:SecureTransport": "false"}}}]}
	count(policy.deny) == 0 with input as {"resource_changes": [role_policy(doc)]}
}

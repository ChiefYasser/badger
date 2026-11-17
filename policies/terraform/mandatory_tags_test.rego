package terraform.mandatory_tags_test

import data.terraform.mandatory_tags as policy
import rego.v1

full := {"Project": "BADGER", "Environment": "lab", "Owner": "binome", "DataClassification": "lab", "ManagedBy": "terraform"}

resource(tags) := {
	"address": "aws_instance.app", "type": "aws_instance",
	"change": {"actions": ["create"], "after": {"tags_all": tags}},
}

test_missing_tags_are_denied if {
	count(policy.deny) == 1 with input as {"resource_changes": [resource({"Project": "BADGER"})]}
}

test_wrong_project_is_denied if {
	tags := object.union(full, {"Project": "autre"})
	count(policy.deny) == 1 with input as {"resource_changes": [resource(tags)]}
}

test_complete_tags_are_allowed if {
	count(policy.deny) == 0 with input as {"resource_changes": [resource(full)]}
}

test_untaggable_resource_is_ignored if {
	plan := {"resource_changes": [{
		"address": "aws_route_table_association.public", "type": "aws_route_table_association",
		"change": {"actions": ["create"], "after": {"subnet_id": "x"}},
	}]}
	count(policy.deny) == 0 with input as plan
}

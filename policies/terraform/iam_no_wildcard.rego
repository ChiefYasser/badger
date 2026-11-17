# METADATA
# title: Moindre privilege IAM / IAM least privilege
# description: >
#   FR : Aucune politique IAM n'autorise une action en joker ("*" ou "service:*") sur toutes les
#   ressources ("*"). Les politiques de confiance (assume role) ne sont pas concernees.
#   EN : No IAM policy allows a wildcard action ("*" or "service:*") on all resources ("*"). Trust
#   policies (assume role) are out of scope.
# custom:
#   controle: CTL-IAM-01
#   severite: critique
#   iso27001: ["A.5.15", "A.8.2", "A.8.3"]
#   cis: ["CIS AWS Foundations v3.0 1.16"]
#   nist_800_53: ["AC-6", "AC-6(1)"]
package terraform.iam_no_wildcard

import data.lib.tfplan
import rego.v1

policy_types := {"aws_iam_policy", "aws_iam_role_policy", "aws_iam_user_policy", "aws_iam_group_policy"}

# FR : Normalise une valeur chaine ou liste en ensemble. / EN : Normalises a string or list into a set.
as_set(value) := {value} if is_string(value)

as_set(value) := {v | some v in value} if is_array(value)

is_wildcard_action(action) if action == "*"

is_wildcard_action(action) if endswith(action, ":*")

deny contains msg if {
	some kind in policy_types
	some rc in tfplan.resources(kind)
	doc := json.unmarshal(tfplan.after(rc).policy)
	some statement in doc.Statement
	statement.Effect == "Allow"
	some action in as_set(statement.Action)
	is_wildcard_action(action)
	"*" in as_set(statement.Resource)
	msg := sprintf("[CTL-IAM-01] %s autorise %s sur toutes les ressources / allows %s on all resources", [rc.address, action, action])
}

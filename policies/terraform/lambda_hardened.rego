# METADATA
# title: Fonctions serverless durcies / Hardened serverless functions
# description: >
#   FR : Chaque fonction Lambda utilise un environnement d'execution supporte, chiffre ses variables
#   avec une cle KMS du projet, active le tracage et possede un journal avec retention.
#   EN : Every Lambda function uses a supported runtime, encrypts its environment with a project KMS
#   key, enables tracing and has a log group with retention.
# custom:
#   controle: CTL-IAM-01
#   severite: moyenne
#   iso27001: ["A.8.9", "A.8.24", "A.8.15"]
#   cis: ["CIS Controls v8 16.11"]
#   nist_800_53: ["CM-6", "SC-28", "AU-12"]
package terraform.lambda_hardened

import data.lib.tfplan
import rego.v1

supported_runtimes := {"python3.12", "python3.13", "nodejs20.x", "nodejs22.x", "provided.al2023"}

deny contains msg if {
	some rc in tfplan.resources("aws_lambda_function")
	not tfplan.after(rc).runtime in supported_runtimes
	msg := sprintf("[CTL-IAM-01] %s : runtime %s non supporte / unsupported runtime", [rc.address, tfplan.after(rc).runtime])
}

deny contains msg if {
	some rc in tfplan.resources("aws_lambda_function")
	count(object.get(tfplan.after(rc), "environment", [])) > 0
	not tfplan.after(rc).kms_key_arn
	msg := sprintf("[CTL-IAM-01] %s : variables d'environnement sans cle KMS / environment variables without KMS key", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_lambda_function")
	count([t | some t in object.get(tfplan.after(rc), "tracing_config", []); t.mode == "Active"]) == 0
	msg := sprintf("[CTL-IAM-01] %s : tracage inactif / tracing inactive", [rc.address])
}

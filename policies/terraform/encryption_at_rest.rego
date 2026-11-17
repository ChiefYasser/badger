# METADATA
# title: Chiffrement au repos obligatoire / Encryption at rest required
# description: >
#   FR : Volumes racine et volumes EBS chiffres, chaque bucket S3 possede une configuration de
#   chiffrement cote serveur, les cles KMS ont la rotation activee.
#   EN : Root and EBS volumes encrypted, every S3 bucket has a server-side encryption configuration,
#   KMS keys have rotation enabled.
# custom:
#   controle: CTL-CRY-01
#   severite: haute
#   iso27001: ["A.8.24"]
#   cis: ["CIS AWS Foundations v3.0 2.1.1", "CIS AWS Foundations v3.0 2.2.1", "CIS AWS Foundations v3.0 3.6"]
#   nist_800_53: ["SC-28", "SC-13", "SC-12"]
package terraform.encryption_at_rest

import data.lib.tfplan
import rego.v1

deny contains msg if {
	some rc in tfplan.resources("aws_instance")
	some disk in tfplan.after(rc).root_block_device
	disk.encrypted != true
	msg := sprintf("[CTL-CRY-01] %s : volume racine non chiffre / root volume not encrypted", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_ebs_volume")
	tfplan.after(rc).encrypted != true
	msg := sprintf("[CTL-CRY-01] %s : volume EBS non chiffre / EBS volume not encrypted", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_s3_bucket")
	not tfplan.bucket_covered_by(rc, "aws_s3_bucket_server_side_encryption_configuration")
	msg := sprintf("[CTL-CRY-01] %s sans configuration de chiffrement / without encryption configuration", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_kms_key")
	tfplan.after(rc).enable_key_rotation != true
	msg := sprintf("[CTL-CRY-01] %s : rotation de cle desactivee / key rotation disabled", [rc.address])
}

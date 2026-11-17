# METADATA
# title: Aucun bucket S3 public / No public S3 bucket
# description: >
#   FR : Chaque bucket possede un blocage d'acces public complet (quatre indicateurs a vrai) et aucune
#   ACL publique n'est declaree.
#   EN : Every bucket has a complete public access block (all four flags true) and no public ACL is
#   declared.
# custom:
#   controle: CTL-NET-02
#   severite: critique
#   iso27001: ["A.8.20", "A.5.14"]
#   cis: ["CIS AWS Foundations v3.0 2.1.4"]
#   nist_800_53: ["AC-3", "SC-7"]
package terraform.s3_no_public_access

import data.lib.tfplan
import rego.v1

deny contains msg if {
	some rc in tfplan.resources("aws_s3_bucket")
	not tfplan.bucket_covered_by(rc, "aws_s3_bucket_public_access_block")
	msg := sprintf("[CTL-NET-02] %s n'a pas de blocage d'acces public / has no public access block", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_s3_bucket_public_access_block")
	block := tfplan.after(rc)
	some flag in ["block_public_acls", "block_public_policy", "ignore_public_acls", "restrict_public_buckets"]
	block[flag] != true
	msg := sprintf("[CTL-NET-02] %s : %s doit etre vrai / must be true", [rc.address, flag])
}

deny contains msg if {
	some rc in tfplan.resources("aws_s3_bucket_acl")
	acl := tfplan.after(rc).acl
	startswith(acl, "public")
	msg := sprintf("[CTL-NET-02] %s declare une ACL publique %s / declares public ACL %s", [rc.address, acl, acl])
}

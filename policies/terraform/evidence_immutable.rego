# METADATA
# title: Preuves d'audit immuables / Immutable audit evidence
# description: >
#   FR : Le bucket de preuves active le verrouillage d'objets avec une retention par defaut d'au moins
#   365 jours et le versionnage, afin qu'aucune preuve ne puisse etre modifiee ou supprimee apres coup.
#   EN : The evidence bucket enables object lock with a default retention of at least 365 days and
#   versioning, so no evidence can be altered or deleted afterwards.
# custom:
#   controle: CTL-GOV-02
#   severite: haute
#   iso27001: ["A.5.33", "A.8.15"]
#   cis: ["CIS Controls v8 8.10"]
#   nist_800_53: ["AU-9", "AU-10"]
package terraform.evidence_immutable

import data.lib.tfplan
import rego.v1

min_retention_days := 365

evidence_buckets contains rc if {
	some rc in tfplan.resources("aws_s3_bucket")
	endswith(tfplan.after(rc).bucket, "-evidence")
}

deny contains msg if {
	some rc in evidence_buckets
	tfplan.after(rc).object_lock_enabled != true
	msg := sprintf("[CTL-GOV-02] %s : verrouillage d'objets desactive / object lock disabled", [rc.address])
}

# FR : Configuration de verrouillage rattachee au bucket (par reference ou par nom), retention suffisante.
# EN : Lock configuration attached to the bucket (by reference or by name), sufficient retention.
deny contains msg if {
	some rc in evidence_buckets
	not tfplan.bucket_covered_by(rc, "aws_s3_bucket_object_lock_configuration")
	msg := sprintf("[CTL-GOV-02] %s : aucune configuration de verrouillage d'objets / no object lock configuration", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_s3_bucket_object_lock_configuration")
	some rule in tfplan.after(rc).rule
	some retention in rule.default_retention
	retention.days < min_retention_days
	msg := sprintf("[CTL-GOV-02] %s : retention par defaut %d jours, minimum %d / default retention %d days, minimum %d", [rc.address, retention.days, min_retention_days, retention.days, min_retention_days])
}

deny contains msg if {
	some rc in evidence_buckets
	not tfplan.bucket_covered_by(rc, "aws_s3_bucket_versioning")
	msg := sprintf("[CTL-GOV-02] %s : versionnage non configure / versioning not configured", [rc.address])
}

deny contains msg if {
	some rc in tfplan.resources("aws_s3_bucket_versioning")
	some cfg in tfplan.after(rc).versioning_configuration
	cfg.status != "Enabled"
	msg := sprintf("[CTL-GOV-02] %s : versionnage %s, Enabled attendu / versioning %s, Enabled expected", [rc.address, cfg.status, cfg.status])
}

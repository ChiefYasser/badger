# METADATA
# title: Journalisation activee / Logging enabled
# description: >
#   FR : Chaque VPC possede un journal de flux couvrant tout le trafic, chaque groupe de journaux
#   conserve au moins 30 jours, et le bucket de preuves journalise ses acces.
#   EN : Every VPC has a flow log covering all traffic, every log group keeps at least 30 days, and
#   the evidence bucket logs its accesses.
# custom:
#   controle: CTL-LOG-01
#   severite: haute
#   iso27001: ["A.8.15", "A.8.16"]
#   cis: ["CIS AWS Foundations v3.0 3.7"]
#   nist_800_53: ["AU-2", "AU-12", "AU-11"]
package terraform.logging_enabled

import data.lib.tfplan
import rego.v1

min_retention_days := 30

# FR : Les identifiants de VPC sont inconnus au moment du plan, la correspondance se fait par nombre.
# EN : VPC ids are unknown at plan time, so the match is done by count.
deny contains msg if {
	vpcs := count(tfplan.resources("aws_vpc"))
	flow_logs := count([rc | some rc in tfplan.resources("aws_flow_log"); tfplan.after(rc).traffic_type == "ALL"])
	vpcs > flow_logs
	msg := sprintf("[CTL-LOG-01] %d VPC pour %d journaux de flux (traffic_type ALL) / %d VPCs for %d flow logs", [vpcs, flow_logs, vpcs, flow_logs])
}

deny contains msg if {
	some rc in tfplan.resources("aws_cloudwatch_log_group")
	retention := object.get(tfplan.after(rc), "retention_in_days", 0)
	retention != 0
	retention < min_retention_days
	msg := sprintf("[CTL-LOG-01] %s : retention %d jours, minimum %d / retention %d days, minimum %d", [rc.address, retention, min_retention_days, retention, min_retention_days])
}

deny contains msg if {
	some rc in tfplan.resources("aws_s3_bucket")
	endswith(tfplan.after(rc).bucket, "-evidence")
	not tfplan.bucket_covered_by(rc, "aws_s3_bucket_logging")
	msg := sprintf("[CTL-LOG-01] %s : le bucket de preuves doit journaliser ses acces / evidence bucket must log accesses", [rc.address])
}

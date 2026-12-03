# Policy-as-Code: the Cloudflare settings in infra/terraform may not be weakened.
# Checked in the pipeline on the Terraform code itself (Conftest, HCL parser).
package badger.cloudflare

import rego.v1

setting_value(id) := value if {
	some blocks in input.resource.cloudflare_zone_setting
	some block in blocks
	block.setting_id == id
	value := block.value
}

deny contains msg if {
	not setting_value("ssl") == "strict"
	msg := "ssl mode must be set to strict"
}

deny contains msg if {
	not setting_value("min_tls_version") in {"1.2", "1.3"}
	msg := "minimum TLS version must be 1.2 or higher"
}

deny contains msg if {
	not setting_value("always_use_https") == "on"
	msg := "always_use_https must be on"
}

rules contains rule if {
	some blocks in input.resource.cloudflare_ruleset
	some block in blocks
	block.phase == "http_request_firewall_custom"
	some rule in block.rules
}

deny contains "there must be at least one WAF custom rule" if count(rules) == 0

deny contains msg if {
	some rule in rules
	rule.action == "skip"
	msg := sprintf("WAF rule %q skips protection", [rule.description])
}

# A rule must name the host it applies to, so it cannot change how other sites behave.
deny contains msg if {
	some rule in rules
	not contains(rule.expression, "http.host eq")
	msg := sprintf("WAF rule %q is not limited to one host", [rule.description])
}

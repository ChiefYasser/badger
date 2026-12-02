package badger.cloudflare_test

import rego.v1

import data.badger.cloudflare

good := {"resource": {
	"cloudflare_zone_setting": {
		"ssl": [{"setting_id": "ssl", "value": "strict"}],
		"tls": [{"setting_id": "min_tls_version", "value": "1.2"}],
		"https": [{"setting_id": "always_use_https", "value": "on"}],
	},
	"cloudflare_ruleset": {"waf": [{"phase": "http_request_firewall_custom", "rules": [{"description": "r", "action": "block", "expression": "(http.host eq \"x\")"}]}]},
}}

test_good_config_passes if {
	count(cloudflare.deny) == 0 with input as good
}

test_weak_ssl_denied if {
	bad := json.patch(good, [{"op": "replace", "path": "/resource/cloudflare_zone_setting/ssl/0/value", "value": "flexible"}])
	"ssl mode must be set to strict" in cloudflare.deny with input as bad
}

test_old_tls_denied if {
	bad := json.patch(good, [{"op": "replace", "path": "/resource/cloudflare_zone_setting/tls/0/value", "value": "1.0"}])
	"minimum TLS version must be 1.2 or higher" in cloudflare.deny with input as bad
}

test_rule_without_host_denied if {
	bad := json.patch(good, [{"op": "replace", "path": "/resource/cloudflare_ruleset/waf/0/rules/0/expression", "value": "(true)"}])
	count(cloudflare.deny) > 0 with input as bad
}

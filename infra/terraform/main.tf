variable "zone_name" {
  type    = string
  default = "snmi.sarl"
}

variable "site" {
  type    = string
  default = "badger.snmi.sarl"
}

data "cloudflare_zones" "this" {
  name = var.zone_name
}

locals {
  zone_id = data.cloudflare_zones.this.result[0].id
}

# ---------------------------------------------------------------- DNS (read only)
# The record is only read. The policy check fails if it is not proxied by Cloudflare.
data "cloudflare_dns_records" "site" {
  zone_id = local.zone_id
  name = {
    exact = var.site
  }
}

# ---------------------------------------------------------------- TLS and transport
resource "cloudflare_zone_setting" "ssl" {
  zone_id    = local.zone_id
  setting_id = "ssl"
  value      = "strict" # the origin has a valid Let's Encrypt certificate
}

resource "cloudflare_zone_setting" "min_tls" {
  zone_id    = local.zone_id
  setting_id = "min_tls_version"
  value      = "1.2"
}

resource "cloudflare_zone_setting" "https_only" {
  zone_id    = local.zone_id
  setting_id = "always_use_https"
  value      = "on"
}

resource "cloudflare_zone_setting" "tls13" {
  zone_id    = local.zone_id
  setting_id = "tls_1_3"
  value      = "on"
}

# ---------------------------------------------------------------- WAF custom rules (BADGER host only)
resource "cloudflare_ruleset" "waf" {
  zone_id     = local.zone_id
  name        = "badger-waf"
  description = "Managed by Terraform"
  kind        = "zone"
  phase       = "http_request_firewall_custom"

  rules = [
    {
      description = "BADGER: only read methods"
      action      = "block"
      enabled     = true
      expression  = "(http.host eq \"${var.site}\" and not http.request.method in {\"GET\" \"HEAD\" \"OPTIONS\"})"
    },
    {
      description = "BADGER: block probes for secrets and admin paths"
      action      = "block"
      enabled     = true
      expression  = "(http.host eq \"${var.site}\" and (http.request.uri.path contains \"/.env\" or http.request.uri.path contains \"/.git\" or http.request.uri.path contains \"/wp-admin\" or http.request.uri.path contains \"/phpmyadmin\"))"
    },
  ]
}

output "site_dns_records" {
  description = "What Cloudflare currently has for the site (read only)."
  value = [for r in data.cloudflare_dns_records.site.result : {
    type    = r.type
    proxied = r.proxied
  }]
}

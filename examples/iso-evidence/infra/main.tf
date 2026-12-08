# The cloud side of the orders service, managed as code. Nothing is clicked in a console.

terraform {
  required_version = "~> 1.9"
  required_providers {
    example = {
      source  = "example/example"
      version = "5.2.0"
    }
  }
}

# The edge refuses anything below TLS 1.2 and redirects plain HTTP.
resource "example_zone_setting" "tls_minimum" {
  zone_id = var.zone_id
  name    = "min_tls_version"
  value   = "1.2"
}

resource "example_zone_setting" "ssl_mode" {
  zone_id = var.zone_id
  name    = "ssl"
  value   = "strict"
}

resource "example_zone_setting" "always_https" {
  zone_id = var.zone_id
  name    = "always_use_https"
  value   = "on"
}

# A small, declared set of reachable ports. Everything else is refused at the edge.
resource "example_firewall" "orders" {
  zone_id        = var.zone_id
  allowed_ports  = [443]
  default_action = "deny"
}

# The database volume is encrypted at rest with a customer-managed key, and the key is rotated.
resource "example_volume" "orders_data" {
  name                = "orders-data"
  size_gb             = 40
  encrypted           = true
  kms_key_id          = var.kms_key_id
  key_rotation_days   = 90
  deletion_protection = true
}

# Two instances in two zones, so one failure does not take the service down.
resource "example_instance" "orders" {
  count             = 2
  name              = "orders-${count.index}"
  availability_zone = var.zones[count.index]
  image             = var.image_digest
}

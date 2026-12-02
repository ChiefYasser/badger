terraform {
  required_version = ">= 1.6"

  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.0"
    }
  }
}

# The token is read from the CLOUDFLARE_API_TOKEN environment variable. It is never stored in a file.
provider "cloudflare" {}

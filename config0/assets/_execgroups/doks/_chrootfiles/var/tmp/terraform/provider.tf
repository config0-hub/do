terraform {
  required_version = ">= 1.1.0"

  required_providers {
    digitalocean = {
      source  = "digitalocean/digitalocean"
      version = "= 2.114.0"
    }
  }
}

# Authentication is typically provided via environment variables:
# DIGITALOCEAN_TOKEN or DIGITALOCEAN_ACCESS_TOKEN
provider "digitalocean" {}

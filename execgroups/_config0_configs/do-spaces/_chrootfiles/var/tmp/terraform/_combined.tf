terraform {
  required_version = ">= 1.1.0"

  required_providers {
    digitalocean = {
      source  = "digitalocean/digitalocean"
      version = "= 2.114.0"
    }
  }
}

provider "digitalocean" {}

variable "do_region" { type = string }

variable "spaces_bucket" {
  type = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$", var.spaces_bucket))
    error_message = "Choose a DNS-compatible bucket name with 3 to 63 lowercase letters, digits or hyphens."
  }
}

resource "digitalocean_spaces_bucket" "this" {
  name          = var.spaces_bucket
  region        = var.do_region
  acl           = "private"
  force_destroy = false
  versioning {
    enabled = true
  }
}

output "spaces_bucket" { value = digitalocean_spaces_bucket.this.name }
output "bucket_domain_name" { value = digitalocean_spaces_bucket.this.bucket_domain_name }
output "endpoint" { value = digitalocean_spaces_bucket.this.endpoint }

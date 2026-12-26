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
variable "postgres_cluster" { type = string }
variable "vpc_uuid" {
  type = string
  validation {
    condition     = can(regex("^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$", var.vpc_uuid))
    error_message = "Use the existing DigitalOcean VPC UUID."
  }
}
variable "postgres_version" { type = string }
variable "postgres_size" { type = string }
variable "postgres_nodes" { type = number }
variable "trusted_sources" {
  type = list(string)
  validation {
    condition = length(var.trusted_sources) > 0 && alltrue([
      for source in var.trusted_sources :
      can(cidrnetmask("${source}/32")) || can(regex("^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$", source))
    ])
    error_message = "Specify at least one trusted DOKS cluster UUID or individual IPv4 address."
  }
}

resource "digitalocean_database_cluster" "this" {
  name                 = var.postgres_cluster
  engine               = "pg"
  version              = var.postgres_version
  region               = var.do_region
  size                 = var.postgres_size
  node_count           = var.postgres_nodes
  private_network_uuid = var.vpc_uuid
  skip_credentials     = true
}

resource "digitalocean_database_firewall" "this" {
  cluster_id = digitalocean_database_cluster.this.id
  dynamic "rule" {
    for_each = toset(var.trusted_sources)
    content {
      type  = can(cidrnetmask("${rule.value}/32")) ? "ip_addr" : "k8s"
      value = rule.value
    }
  }
}

output "cluster_id" { value = digitalocean_database_cluster.this.id }
output "private_host" { value = digitalocean_database_cluster.this.private_host }
output "port" { value = digitalocean_database_cluster.this.port }
output "database" { value = digitalocean_database_cluster.this.database }

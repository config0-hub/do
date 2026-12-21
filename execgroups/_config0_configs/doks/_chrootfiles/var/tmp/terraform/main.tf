variable "do_region" {
  description = "DigitalOcean region slug for the cluster."
  type        = string
}

variable "doks_cluster_name" {
  description = "Cluster name and prefix for the node pool name."
  type        = string
}

variable "doks_cluster_version" {
  description = "Kubernetes version slug for the DOKS cluster."
  type        = string
  default     = "1.37"
}

variable "doks_cluster_pool_size" {
  description = "Droplet size slug for each worker node."
  type        = string
}

variable "doks_cluster_pool_node_count" {
  description = "Initial number of worker nodes."
  type        = number
}

variable "doks_cluster_autoscale_min" {
  description = "Minimum number of worker nodes the autoscaler keeps."
  type        = number
  default     = 1
}

variable "doks_cluster_autoscale_max" {
  description = "Maximum number of worker nodes the autoscaler can provision."
  type        = number
  default     = 3
}

variable "auto_upgrade" {
  description = "Allow DigitalOcean to upgrade the cluster automatically."
  default     = true
}

resource "digitalocean_kubernetes_cluster" "primary" {
  name         = var.doks_cluster_name
  version      = var.doks_cluster_version
  region       = var.do_region
  auto_upgrade = var.auto_upgrade
  tags         = [var.do_region, var.doks_cluster_name]

  node_pool {
    name       = "${var.doks_cluster_name}-pool"
    size       = var.doks_cluster_pool_size
    node_count = var.doks_cluster_pool_node_count

    auto_scale = true
    min_nodes  = var.doks_cluster_autoscale_min
    max_nodes  = var.doks_cluster_autoscale_max

    tags = [var.do_region, var.doks_cluster_name]
    labels = {
      "region"       = var.do_region
      "cluster_name" = var.doks_cluster_name
    }
  }
}

output "service_subnet" {
  description = "CIDR block for Kubernetes service IP addresses."
  value       = digitalocean_kubernetes_cluster.primary.service_subnet
}

output "id" {
  description = "DigitalOcean cluster ID."
  value       = digitalocean_kubernetes_cluster.primary.id
}

output "urn" {
  description = "DigitalOcean resource URN for the cluster."
  value       = digitalocean_kubernetes_cluster.primary.urn
}

output "endpoint" {
  description = "URL of the Kubernetes API server."
  value       = digitalocean_kubernetes_cluster.primary.endpoint
}

output "vpc_uuid" {
  description = "UUID of the VPC that contains the cluster."
  value       = digitalocean_kubernetes_cluster.primary.vpc_uuid
}

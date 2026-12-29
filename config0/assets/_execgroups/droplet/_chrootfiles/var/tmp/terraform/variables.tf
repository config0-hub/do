variable "cloud_tags" {
  description = "Tags to apply to the Droplet as key:value pairs."
  type        = map(string)
  default     = {}
}

variable "ssh_key_id" {
  description = "ID of the DigitalOcean SSH key to install on the Droplet."
  type        = string
}

variable "image" {
  description = "Image slug or ID for the Droplet."
  type        = string
  default     = "ubuntu-26-04-x64"
}

variable "hostname" {
  description = "Hostname to assign to the Droplet."
  type        = string
  default     = "config0-demo"
}

variable "do_region" {
  description = "DigitalOcean region slug for the Droplet."
  type        = string
  default     = "NYC1"
}

variable "size" {
  description = "Size slug that sets the Droplet CPU, memory and disk capacity."
  type        = string
  default     = "s-1vcpu-1gb"
}

variable "with_backups" {
  description = "Enable automatic Droplet backups."
  type        = bool
  default     = false
}

variable "with_monitoring" {
  description = "Install the DigitalOcean monitoring agent."
  type        = bool
  default     = false
}

variable "with_ipv6" {
  description = "Enable IPv6 on the Droplet."
  type        = bool
  default     = false
}

variable "with_resize_disk" {
  description = "Grow the disk when resizing to a larger Droplet."
  type        = bool
  default     = false
}

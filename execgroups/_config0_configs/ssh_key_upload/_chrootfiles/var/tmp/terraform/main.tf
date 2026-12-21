variable "ssh_key_name" {
  description = "Name of the SSH key in the DigitalOcean account."
}

variable "ssh_public_key" {
  description = "Base64-encoded SSH public key to register with DigitalOcean."
}

resource "digitalocean_ssh_key" "default" {
  name       = var.ssh_key_name
  public_key = base64decode(var.ssh_public_key)
}

output "ssh_key_id" {
  description = "DigitalOcean SSH key ID for use when creating Droplets."
  value       = digitalocean_ssh_key.default.id
}

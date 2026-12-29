output "ip" {
  description = "Public IPv4 address, also returned as public_ip."
  value       = digitalocean_droplet.default.ipv4_address
}

output "id" {
  description = "DigitalOcean Droplet ID."
  value       = digitalocean_droplet.default.id
}

output "image" {
  description = "Image used to create the Droplet."
  value       = digitalocean_droplet.default.image
}

output "urn" {
  description = "DigitalOcean resource URN for the Droplet."
  value       = digitalocean_droplet.default.urn
}

output "private_ip" {
  description = "Private IPv4 address of the Droplet."
  value       = digitalocean_droplet.default.ipv4_address_private
}

output "public_ip" {
  description = "Public IPv4 address of the Droplet."
  value       = digitalocean_droplet.default.ipv4_address
}

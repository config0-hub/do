# Create a DigitalOcean Droplet

The module creates one Droplet and installs the SSH key identified by `ssh_key_id`.
The key must already exist in the DigitalOcean account.

## Usage

```hcl
module "do_droplet" {
  source     = "./path/to/module"
  ssh_key_id = var.ssh_key_id
  hostname   = "my-droplet"
  do_region  = "nyc3"
  size       = "s-2vcpu-2gb"
}
```

## Requirements

- OpenTofu or Terraform `>= 1.1.0`
- `digitalocean/digitalocean` provider `~> 2.0`
- A token with permission to create Droplets in `DIGITALOCEAN_TOKEN` or `DIGITALOCEAN_ACCESS_TOKEN`

## Module inputs

These are the module defaults. The Config0 `droplet` workflow supplies its own
hostname default and does not declare an `image` argument.

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| ssh_key_id | The DigitalOcean SSH key ID to use for Droplet access | string | n/a | yes |
| cloud_tags | Each entry becomes one `key:value` tag on the Droplet | map(string) | `{}` | no |
| image | The Droplet image slug or ID to use for creation | string | `"ubuntu-26-04-x64"` | no |
| hostname | The hostname of the Droplet that will be created | string | `"config0-demo"` | no |
| do_region | The DigitalOcean region where the Droplet will be provisioned | string | `"NYC1"` | no |
| size | The Droplet size/plan to use (determines CPU, RAM, and disk) | string | `"s-1vcpu-1gb"` | no |
| with_backups | Enable automatic backups | bool | `false` | no |
| with_monitoring | Install the monitoring agent | bool | `false` | no |
| with_ipv6 | Enable IPv6 | bool | `false` | no |
| with_resize_disk | Whether to increase the disk size when resizing a Droplet | bool | `false` | no |

## Outputs

| Name | Description |
|------|-------------|
| ip | The public IPv4 address of the Droplet |
| id | The ID of the Droplet |
| image | The image of the Droplet |
| urn | The uniform resource name of the Droplet |
| private_ip | The private IPv4 address of the Droplet |
| public_ip | The public IPv4 address of the Droplet |

## Notes

`ip` and `public_ip` return the same address. The module sets the deprecated
`private_networking` argument to `false`.

## License

Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.

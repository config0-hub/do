# Jenkins on a DigitalOcean Droplet

Supply `DO_TOKEN` as an input variable for the SSH key upload and Droplet creation.

The `ssh_key` job creates `<name>-ssh-key` and uploads the public key to
DigitalOcean. The `droplet` job creates `<name>-vm`. The `jenkins_ans` job
then calls `jenkins_on_docker`.

The last job expects a `private_key` field on the key record. `new_do_ssh_key`
records an SSM parameter path instead, so the Jenkins step cannot read the key.

## Variables

### Required Variables

| Name | Description | Default |
|------|-------------|---------|
| name | Prefix for the SSH key and Droplet names | &nbsp; |

### Optional Variables

| Name | Description | Default |
|------|-------------|---------|
| do_region | DigitalOcean region | `NYC1` |
| size | Droplet size slug | `s-1vcpu-2gb` |
| ssh_key_id | DigitalOcean key ID. The default uses the `ssh_key_info` selector in `config0.yaml`. | `selector:::ssh_key_info::ssh_key_id` |
| with_monitoring | Enable monitoring for the Droplet | &nbsp; |
| with_backups | Enable backups for the Droplet | &nbsp; |
| with_ipv6 | Enable IPv6 for the Droplet | &nbsp; |
| with_resize_disk | Enable disk resizing for the Droplet | &nbsp; |
| cloud_tags_hash | Base64-encoded tag map. The Droplet receives each entry as `key:value`. | &nbsp; |

## Dependencies

### Subworkflows
- [config0-hub:::do::new_do_ssh_key](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/new_do_ssh_key)
- [config0-hub:::do::droplet](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/droplet)
- [config0-hub:::jenkins::jenkins_on_docker](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/jenkins_on_docker)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>

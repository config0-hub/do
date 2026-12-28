# DigitalOcean Droplet

The workflow creates one Droplet with an existing DigitalOcean SSH key. Supply
`DO_TOKEN` as an input variable. The execgroup uses `ubuntu-26-04-x64` by
default. The workflow sets a 600-second timeout.

## Variables

### Required Variables

| Name | Description | Default |
|------|-------------|---------|
| ssh_key_id | DigitalOcean ID of the SSH key to install | &nbsp; |

### Optional Variables

| Name | Description | Default |
|------|-------------|---------|
| hostname | Droplet hostname. Unset, a name derived from the schedule, the same on every rerun | `None` |
| do_region | DigitalOcean region | `NYC1` |
| size | Droplet size slug | `s-1vcpu-1gb` |
| with_backups | Enable automatic backups | `false` |
| with_monitoring | Install the monitoring agent | `false` |
| with_ipv6 | Enable IPv6 | `false` |
| with_resize_disk | Grow the disk when resizing to a larger Droplet | `false` |

## Dependencies

### Subworkflows
- [config0-hub:::config0_core::tf_executor](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/stacks/config0-hub/tf_executor/default)

### Execgroups
- [config0-hub:::do::droplet](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/exec/groups/config0-hub/do/droplet/default)

### Scripts
- [config0-hub:::terraform::resource_wrapper](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/scripts/config0-hub/terraform/resource_wrapper/default)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>

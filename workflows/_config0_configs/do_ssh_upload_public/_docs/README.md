# Upload an SSH public key to DigitalOcean

Set `key_name` to the name to register in DigitalOcean. Supply `DO_TOKEN` as
an input variable. The workflow accepts the public key in two forms:

- Pass plain SSH public key text in the `public_key` workflow argument.
- If you omit that argument, provide base64-encoded key text in the `public_key` input variable.

The workflow fails if neither source provides a key. It sets a 600-second timeout.

## Dependencies

### Subworkflows
- [config0-hub:::config0_core::tf_executor](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/stacks/config0-hub/tf_executor/default)

### Execgroups
- [config0-hub:::do::ssh_key_upload](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/exec/groups/config0-hub/do/ssh_key_upload/default)

### Scripts
- [config0-hub:::terraform::resource_wrapper](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/scripts/config0-hub/terraform/resource_wrapper/default)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>

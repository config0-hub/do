# Upload a recorded SSH key to DigitalOcean

Supply `key_name` or `name`. If both are set, `key_name` wins. The workflow looks
for an `ssh_key_pair` with that name, then tries `ssh_public_key` if no pair
matches. More than one match at either step stops the upload.

The record must contain `public_key_hash` in base64 or `public_key` as text.
The workflow reads `DO_TOKEN` from input variables and sets a 600-second timeout.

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

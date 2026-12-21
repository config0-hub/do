# Config0 DigitalOcean stacks

Use `droplet` for a virtual machine or `doks` for a Kubernetes cluster.
Both stacks read `DO_TOKEN` from the project's input variables.

`do_ssh_upload` looks up a recorded public key. `do_ssh_upload_public` accepts
key text. `new_do_ssh_key` creates an EC2 key pair before registering the public
key in DigitalOcean. `jenkins_on_do` combines key creation, a Droplet and Jenkins.

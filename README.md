# Config0 DigitalOcean workflows

Use `droplet` for a virtual machine or `doks` for a Kubernetes cluster.
[do_postgres](workflows/_config0_configs/do_postgres/_docs/README.md)
creates a managed PostgreSQL cluster and its trusted sources. These
workflows read `DO_TOKEN` from the run_definition's input variables.

[do_spaces](workflows/_config0_configs/do_spaces/_docs/README.md) creates a
versioned private bucket with a separate pair of Spaces access keys.

`do_ssh_upload` looks up a recorded public key. `do_ssh_upload_public` accepts
key text. `new_do_ssh_key` creates an EC2 key pair before registering the public
key in DigitalOcean. `jenkins_on_do` combines key creation, a Droplet and Jenkins.

## Replay

Use a run_definition input-variable set on day one. For DOKS and PostgreSQL
use `DO_TOKEN` in the run_definition and `DIGITALOCEAN_TOKEN` in the hub.
For Spaces use `SPACES_ACCESS_KEY_ID` and `SPACES_SECRET_ACCESS_KEY`
in both. Isolate the DigitalOcean team and restrict the keys.

Treat every writer in every GitOps repository using this hub as trusted
with its provider credentials. A writer can trigger a plan before review
and reference other parameters under `/openci-tf/env/`. Folder ownership
does not isolate credentials. If writers have different trust levels,
keep these credentials off the shared hub.

The owner supplies a hub SSM SecureString in the openci-tf region.
From the openci-tf checkout, use a protected dotenv file outside Git and
the hub credentials. For example,

```sh
AWS_REGION=ap-northeast-1 just install-ssm-env /openci-tf/env/market/web-doks "$DOTENV_FILE"
```

Every Create Replay writes the runtime and state location but omits
the hub parameter path. Before planning, restore the path in the
exported folder's `.openci_tf/config.yaml` through a reviewed change.
Keep the original state key and bucket.

```yaml
ssm_env_paths:
  - /openci-tf/env/market/web-doks
```

Scheduled drift can run before this change and fail authentication.
After merging the reference, repeat the check. Use approval for Replay
on latest main. Keep autonomous Replay off unless blocking checks reject
deletes and replacements. Review region, bucket name and cluster changes.
Verify the live resources and check drift.

During rotation update the run_definition input set, the hub parameter and
the target SecureString identified by the resource's `ssm_name`.
Remove Run Workflow needs that target copy. A workflow Rerun refreshes it but
also reapplies the workflow inputs. Reconcile them with Git first. Verify
the new credentials before revoking the old ones. After removal, have
the owner retire the hub parameter when no other folder needs it.

# Create a DigitalOcean PostgreSQL cluster with trusted sources

Draft. Live validation is pending.

Run `config0-hub:::do::do_postgres` for a new cluster. Put `DO_TOKEN`
in a run_definition input-variable set with database and firewall permissions.
For example, set `postgres_cluster=store` in `do_region=lon1`. Provide an
existing `vpc_uuid` and either `doks_cluster_id` or a literal list of
DOKS cluster UUIDs or individual IPv4 addresses in `trusted_sources`.

In a run_definition with a workflow named `doks`, set `dependencies: [doks]` and
`selectors: [web_cluster]` on the database workflow. For a DOKS cluster
created with `doks_cluster_name=web`, define this top-level selector.

```yaml
web_cluster:
  match:
    filter:
      resource_type: doks
    keys:
      name: web
```

The selector must match exactly one DOKS cluster for the owner across
run_definitions. Use `selector:::web_cluster::cluster_id`
for `doks_cluster_id` and `selector:::web_cluster::vpc_uuid` for `vpc_uuid`.
The workflow combines the resolved ID with any literal trusted sources.
A cluster entry trusts its nodes. Use a dedicated application login.

Defaults are `postgres_version=17`, `postgres_size=db-s-1vcpu-1gb` and
`postgres_nodes=1`. Choose a compatible larger plan for standby nodes.
DigitalOcean creates the cluster before it can accept firewall rules.
The public endpoint can be reachable during creation or after a firewall
failure. Check the [trusted sources](https://docs.digitalocean.com/reference/terraform/reference/resources/database_firewall/)
in DigitalOcean before use. Do not attach this workflow to an existing cluster.

Verify `cluster_id` and connect from a trusted client in the VPC using
`private_host`, `port`, `database` and TLS with full certificate verification.
Get the CA and login separately through the owner. Check `SELECT 1` and
verify a client outside the trusted sources cannot connect. No passwords
or connection strings are returned. Use `DIGITALOCEAN_TOKEN` for
[Replay](../../../../README.md#replay). Reject unexpected firewall changes,
major upgrades or replacements. Exported Terraform records the resolved
IDs. If you intentionally replace the cluster, review the database VPC
and trusted sources in Git against the new IDs before Replay.

# DigitalOcean Kubernetes cluster

The draft changes to the provider, release selection, autoscaling,
kubeconfig handling and `cluster_id` output are pending live validation.

`doks` creates one cluster with an autoscaling node pool. Supply `DO_TOKEN`
as an input variable. The workflow sets a 2,700-second timeout.

Choose a [supported minor release](https://docs.digitalocean.com/products/kubernetes/details/supported-releases/)
or a full DOKS release slug. A minor selects the latest available patch
in that series on each plan. If the default is unavailable, set the minor
explicitly. Check the planned version before approval. Only a minor enables
automatic patch upgrades. A new patch can show as drift until the cluster
upgrades. If DigitalOcean stops listing the minor, update Git to a supported
minor before the next plan. With an exact slug, review and update the pin
before the release ages out. Never approve a downgrade or replacement.
The initial pool count must fit the autoscaling range.
Verify the returned cluster ID, resolved version and pool health in
DigitalOcean. To authorize this cluster in `do_postgres`, use the returned
`do_region` and `vpc_uuid` and pass `cluster_id` as `doks_cluster_id`.
The provider skips kubeconfig retrieval. Retrieve operator access separately. Follow the [Replay steps](../../../../README.md#replay).

The cluster gets no cloud tags. Its tags are the region and the cluster name.
After creation the autoscaler owns the node count: a rerun does not set
the pool back to `doks_cluster_pool_node_count`.

## Variables

### Required Variables

| Name              | Description                           | Default |
|-------------------|---------------------------------------|---------|
| doks_cluster_name | Kubernetes cluster name               | &nbsp;  |

### Optional Variables

| Name                         | Description                              | Default         |
|------------------------------|------------------------------------------|-----------------|
| do_region                    | DigitalOcean region slug                 | `lon1`            |
| doks_cluster_version         | Kubernetes version for DOKS              | `1.37`            |
| doks_cluster_pool_size       | Node pool size/instance type             | `s-1vcpu-2gb-amd` |
| doks_cluster_pool_node_count | Initial node count in cluster            | `1`               |
| doks_cluster_autoscale_min   | Minimum node count for autoscaling       | `1`               |
| doks_cluster_autoscale_max   | Maximum node count for autoscaling       | `3`               |
| tf_runtime                   | Runtime for the Terraform execgroup      | `tofu:1.13.11`    |

## Dependencies

### Subworkflows
- [config0-hub:::config0_core::tf_executor](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/stacks/config0-hub/tf_executor/default)

### Execgroups
- [config0-hub:::do::doks](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/exec/groups/config0-hub/do/doks/default)

### Scripts
- [config0-hub:::terraform::resource_wrapper](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/scripts/config0-hub/terraform/resource_wrapper/default)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>

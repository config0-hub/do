"""Create a DigitalOcean PostgreSQL cluster with trusted sources."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(wf):
    wf.run_timeout = 3600

    wf.required("do_region", types="str", tags="tfvar,db")
    postgres_cluster = wf.required("postgres_cluster", types="str", tags="tfvar,db")
    wf.required("vpc_uuid", types="str", tags="tfvar,db")
    wf.optional("trusted_sources", types="list", default=[], tags="tfvar")
    doks_cluster_id = wf.optional("doks_cluster_id", types="str")
    wf.optional("postgres_version", types="str", tags="tfvar,db", default="17")
    wf.optional("postgres_size", types="str", tags="tfvar,db", default="db-s-1vcpu-1gb")
    wf.optional("postgres_nodes", types="int", tags="tfvar,db", default=1)

    wf.add_execgroup("config0-hub:::do::do-postgres", "tf_execgroup")
    wf.add_subworkflow("config0-hub:::config0_core::tf_executor")

    wf.verify_variables()

    if wf.get_attr("doks_cluster_id"):
        wf.set_variable("trusted_sources", [*wf.vars.trusted_sources, doks_cluster_id],
                        types="list", tags="tfvar")
    if not wf.vars.trusted_sources:
        raise ValueError("Specify doks_cluster_id or trusted_sources before creating PostgreSQL.")

    wf.vars.timeout = 2700
    credentials = {
        "DIGITALOCEAN_TOKEN": shlex.quote(wf.inputvars["DO_TOKEN"]),
    }
    tf = TFConstructor(workflow=wf, provider="do", execgroup_name=wf.execgroups.tf_execgroup.name,
                       resource_name=postgres_cluster, resource_type="do_postgres", ssm_obj=credentials)
    tf.output(keys=["cluster_id", "private_host", "port", "database"])
    wf.workflows.tf_executor.insert(display=True, **tf.get())

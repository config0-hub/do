"""Create a DigitalOcean PostgreSQL cluster with trusted sources."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 3600
    workflow.parse.add_required(key="do_region", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="postgres_cluster", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="vpc_uuid", types="str", tags="tfvar,db")
    workflow.parse.add_optional(key="trusted_sources", types="list", default=[], tags="tfvar")
    workflow.parse.add_optional(key="doks_cluster_id", types="str")
    workflow.parse.add_optional(key="postgres_version", types="str", tags="tfvar,db", default="17")
    workflow.parse.add_optional(key="postgres_size", types="str", tags="tfvar,db", default="db-s-1vcpu-1gb")
    workflow.parse.add_optional(key="postgres_nodes", types="int", tags="tfvar,db", default=1)
    workflow.add_execgroup("config0-hub:::do::do-postgres", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()
    workflow.verify_variables()

    if workflow.get_attr("doks_cluster_id"):
        workflow.set_variable("trusted_sources", [*workflow.trusted_sources, workflow.doks_cluster_id], types="list", tags="tfvar")
    if not workflow.trusted_sources:
        raise ValueError("Specify doks_cluster_id or trusted_sources before creating PostgreSQL.")

    workflow.set_variable("timeout", 2700)
    credentials = {
        "DIGITALOCEAN_TOKEN": shlex.quote(workflow.inputvars["DO_TOKEN"]),
    }
    tf = TFConstructor(workflow=workflow, provider="do", execgroup_name=workflow.tf_execgroup.name,
                       resource_name=workflow.postgres_cluster, resource_type="do_postgres", ssm_obj=credentials)
    tf.output(keys=["cluster_id", "private_host", "port", "database"])
    workflow.tf_executor.insert(display=True, **tf.get())
    return workflow.get_results()

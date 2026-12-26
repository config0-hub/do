"""Create a DigitalOcean PostgreSQL cluster with trusted sources."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(stackargs):
    stack = newStack(stackargs)
    stack.archive.run_timeout = 3600
    stack.parse.add_required(key="do_region", types="str", tags="tfvar,db")
    stack.parse.add_required(key="postgres_cluster", types="str", tags="tfvar,db")
    stack.parse.add_required(key="vpc_uuid", types="str", tags="tfvar,db")
    stack.parse.add_optional(key="trusted_sources", types="list", default=[], tags="tfvar")
    stack.parse.add_optional(key="doks_cluster_id", types="str")
    stack.parse.add_optional(key="postgres_version", types="str", tags="tfvar,db", default="17")
    stack.parse.add_optional(key="postgres_size", types="str", tags="tfvar,db", default="db-s-1vcpu-1gb")
    stack.parse.add_optional(key="postgres_nodes", types="int", tags="tfvar,db", default=1)
    stack.add_execgroup("config0-hub:::do::do-postgres", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()
    stack.verify_variables()

    if stack.get_attr("doks_cluster_id"):
        stack.set_variable("trusted_sources", [*stack.trusted_sources, stack.doks_cluster_id], types="list", tags="tfvar")
    if not stack.trusted_sources:
        raise ValueError("Specify doks_cluster_id or trusted_sources before creating PostgreSQL.")

    stack.set_variable("timeout", 2700)
    credentials = {
        "DIGITALOCEAN_TOKEN": shlex.quote(stack.inputvars["DO_TOKEN"]),
    }
    tf = TFConstructor(stack=stack, provider="do", execgroup_name=stack.tf_execgroup.name,
                       resource_name=stack.postgres_cluster, resource_type="do_postgres", ssm_obj=credentials)
    tf.output(keys=["cluster_id", "private_host", "port", "database"])
    stack.tf_executor.insert(display=True, **tf.get())
    return stack.get_results()

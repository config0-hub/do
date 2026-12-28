"""Create a private, versioned DigitalOcean Spaces bucket."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="do_region", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="spaces_bucket", types="str", tags="tfvar,db")
    workflow.add_execgroup("config0-hub:::do::do-spaces", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()
    workflow.verify_variables()

    workflow.set_variable("timeout", 1200)
    credentials = {
        "SPACES_ACCESS_KEY_ID": shlex.quote(workflow.inputvars["SPACES_ACCESS_KEY_ID"]),
        "SPACES_SECRET_ACCESS_KEY": shlex.quote(workflow.inputvars["SPACES_SECRET_ACCESS_KEY"]),
    }
    tf = TFConstructor(workflow=workflow, provider="do", execgroup_name=workflow.tf_execgroup.name,
                       resource_name=workflow.spaces_bucket, resource_type="do_spaces", ssm_obj=credentials)
    tf.output(keys=["spaces_bucket", "bucket_domain_name", "endpoint"])
    workflow.tf_executor.insert(display=True, **tf.get())
    return workflow.get_results()

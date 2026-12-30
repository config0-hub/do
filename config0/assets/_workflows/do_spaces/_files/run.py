"""Create a private, versioned DigitalOcean Spaces bucket."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(wf):
    wf.required("do_region", types="str", tags="tfvar,db")
    spaces_bucket = wf.required("spaces_bucket", types="str", tags="tfvar,db")

    wf.add_execgroup("config0-hub:::do::do-spaces", "tf_execgroup")
    wf.add_subworkflow("config0-hub:::config0_core::tf_executor")

    wf.verify_variables()

    wf.vars.timeout = 1200
    credentials = {
        "SPACES_ACCESS_KEY_ID": shlex.quote(wf.inputvars["SPACES_ACCESS_KEY_ID"]),
        "SPACES_SECRET_ACCESS_KEY": shlex.quote(wf.inputvars["SPACES_SECRET_ACCESS_KEY"]),
    }
    tf = TFConstructor(workflow=wf, provider="do", execgroup_name=wf.execgroups.tf_execgroup.name,
                       resource_name=spaces_bucket, resource_type="do_spaces", ssm_obj=credentials)
    tf.output(keys=["spaces_bucket", "bucket_domain_name", "endpoint"])
    wf.workflows.tf_executor.insert(display=True, **tf.get())

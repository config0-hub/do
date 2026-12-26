"""Create a private, versioned DigitalOcean Spaces bucket."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="do_region", types="str", tags="tfvar,db")
    stack.parse.add_required(key="spaces_bucket", types="str", tags="tfvar,db")
    stack.add_execgroup("config0-hub:::do::do-spaces", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()
    stack.verify_variables()

    stack.set_variable("timeout", 1200)
    credentials = {
        "SPACES_ACCESS_KEY_ID": shlex.quote(stack.inputvars["SPACES_ACCESS_KEY_ID"]),
        "SPACES_SECRET_ACCESS_KEY": shlex.quote(stack.inputvars["SPACES_SECRET_ACCESS_KEY"]),
    }
    tf = TFConstructor(stack=stack, provider="do", execgroup_name=stack.tf_execgroup.name,
                       resource_name=stack.spaces_bucket, resource_type="do_spaces", ssm_obj=credentials)
    tf.output(keys=["spaces_bucket", "bucket_domain_name", "endpoint"])
    stack.tf_executor.insert(display=True, **tf.get())
    return stack.get_results()

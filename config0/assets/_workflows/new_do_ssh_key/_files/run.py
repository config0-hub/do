"""
# Copyright (C) 2025 Gary Leong <gary@config0.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    """Create an EC2 key pair and register the public key in DigitalOcean."""
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 900

    workflow.parse.add_optional(key="name", types="str", tags="upload")
    workflow.parse.add_optional(key="ssh_key_name", types="str")

    # EC2 stores the private key in Parameter Store in this AWS region.
    workflow.parse.add_optional(key="aws_default_region",
                                default="ap-northeast-1",
                                tags="tfvar,db,resource,tf_exec_env",
                                types="str")

    workflow.parse.add_optional(key="cloud_tags_hash",
                                types="str",
                                tags="upload")

    workflow.add_execgroup("config0-hub:::aws::ssh_key_pair", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.add_subworkflow("config0-hub:::do::do_ssh_upload")

    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    if not workflow.get_attr("name") and workflow.get_attr("ssh_key_name"):
        workflow.set_variable("name",
                              workflow.ssh_key_name,
                              tags="upload",
                              types="str")

    if not workflow.get_attr("name"):
        raise Exception("either name or ssh_key_name required")

    workflow.set_variable("key_name", workflow.name, tags="tfvar,db", types="str")

    workflow.verify_variables()

    # Record the SSM path, not the private key.
    tf = TFConstructor(workflow=workflow,
                       provider="aws",
                       execgroup_name=workflow.tf_execgroup.name,
                       tf_runtime="tofu:1.13.11",
                       resource_name=workflow.key_name,
                       resource_type="ssh_key_pair")

    tf.include(keys=["key_name",
                     "key_pair_id",
                     "public_key",
                     "private_key_ssm_path"])

    workflow.tf_executor.insert(display=True, **tf.get())

    # do_ssh_upload looks up the public key by name in the ssh_key_pair record.
    arguments = workflow.get_tagged_vars(tag="upload", output="dict")
    human_description = f"upload ssh_public_key {workflow.name} to DO"
    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": human_description
    }
    workflow.do_ssh_upload.insert(display=True, **inputargs)

    return workflow.get_results()

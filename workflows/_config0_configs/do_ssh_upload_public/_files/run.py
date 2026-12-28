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
    """Register a supplied SSH public key in DigitalOcean."""
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 600

    workflow.parse.add_required(key="key_name", types="str")
    workflow.parse.add_optional(key="public_key", types="str")

    workflow.add_execgroup("config0-hub:::do::ssh_key_upload", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")

    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    # Encode literal key text once. The input variable already holds base64.
    public_key = workflow.get_attr("public_key")
    if public_key:
        public_key = workflow.serialize(public_key, json=False)
    else:
        public_key = workflow.inputvars.get("public_key")

    if not public_key:
        msg = "public_key is missing"
        raise Exception(msg)

    workflow.set_variable("ssh_public_key", public_key, tags="tfvar", types="str")
    workflow.set_variable("ssh_key_name", workflow.key_name, tags="tfvar,db", types="str")
    workflow.set_variable("timeout", 600)

    ssm_obj = {
        "DIGITALOCEAN_TOKEN": workflow.inputvars["DO_TOKEN"],
        "DIGITALOCEAN_ACCESS_TOKEN": workflow.inputvars["DO_TOKEN"]
    }

    tf = TFConstructor(workflow=workflow,
                       execgroup_name=workflow.tf_execgroup.name,
                       provider="do",
                       tf_runtime="tofu:1.13.11",
                       ssm_obj=ssm_obj,
                       resource_name=workflow.ssh_key_name,
                       resource_type="ssh_public_key")

    # A DigitalOcean SSH key has no region, so the state keys on "global".
    tf.include(values={
        "name": workflow.ssh_key_name,
        "ssh_key_name": workflow.ssh_key_name
    })

    tf.include(maps={"id": "ssh_key_id"})

    tf.output(keys=["id", "name", "ssh_key_id"])

    workflow.tf_executor.insert(display=True, **tf.get())

    return workflow.get_results()

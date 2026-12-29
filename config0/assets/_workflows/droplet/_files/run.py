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

import hashlib

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    """Declare a Droplet with an existing DigitalOcean SSH key."""
    workflow = newWorkflow(workflowargs)

    workflow.parse.add_required(key="ssh_key_id",
                                tags="tfvar,db",
                                types="str")

    workflow.parse.add_optional(key="hostname",
                                tags="tfvar,db",
                                default=None,
                                types="str")

    workflow.parse.add_optional(key="do_region",
                                tags="tfvar,db",
                                types="str",
                                default="NYC1")

    workflow.parse.add_optional(key="size",
                                tags="tfvar,db",
                                types="str",
                                default="s-1vcpu-1gb")

    workflow.parse.add_optional(key="with_backups",
                                tags="tfvar",
                                types="bool")

    workflow.parse.add_optional(key="with_monitoring",
                                tags="tfvar",
                                types="bool")

    workflow.parse.add_optional(key="with_ipv6",
                                tags="tfvar",
                                types="bool")

    workflow.parse.add_optional(key="with_resize_disk",
                                tags="tfvar",
                                types="bool")

    workflow.add_execgroup("config0-hub:::do::droplet", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")

    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    # Unset, the hostname is derived from the schedule, so a rerun keeps the same Droplet.
    if not workflow.get_attr("hostname"):
        workflow.set_variable("hostname",
                              f"h{hashlib.md5(f'{workflow.schedule_id}:hostname'.encode()).hexdigest()[:15]}",
                              tags="tfvar,db",
                              types="str")

    ssm_obj = {
        "DIGITALOCEAN_TOKEN": workflow.inputvars["DO_TOKEN"],
        "DIGITALOCEAN_ACCESS_TOKEN": workflow.inputvars["DO_TOKEN"]
    }

    workflow.set_variable("timeout", 600)

    tf = TFConstructor(workflow=workflow,
                       execgroup_name=workflow.tf_execgroup.name,
                       ssm_obj=ssm_obj,
                       provider="do",
                       resource_name=workflow.hostname,
                       resource_type="server")

    # Use the hostname for both name and hostname on the server record.
    tf.include(values={
        "do_region": workflow.do_region,
        "name": workflow.hostname,
        "hostname": workflow.hostname
    })

    tf.output(keys=["id",
                    "hostname",
                    "image",
                    "private_ip",
                    "public_ip",
                    "do_region",
                    "urn"])

    workflow.tf_executor.insert(display=True, **tf.get())

    return workflow.get_results()

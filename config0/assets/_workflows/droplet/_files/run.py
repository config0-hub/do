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


def run(wf):
    """Declare a Droplet with an existing DigitalOcean SSH key."""

    wf.required("ssh_key_id", tags="tfvar,db", types="str")
    wf.optional("hostname", tags="tfvar,db", default=None, types="str")
    do_region = wf.optional("do_region", tags="tfvar,db", types="str", default="NYC1")
    wf.optional("size", tags="tfvar,db", types="str", default="s-1vcpu-1gb")
    wf.optional("with_backups", tags="tfvar", types="bool")
    wf.optional("with_monitoring", tags="tfvar", types="bool")
    wf.optional("with_ipv6", tags="tfvar", types="bool")
    wf.optional("with_resize_disk", tags="tfvar", types="bool")

    wf.add_execgroup("config0-hub:::do::droplet", "tf_execgroup")
    wf.add_subworkflow("config0-hub:::config0_core::tf_executor")

    # Unset, the hostname is derived from the schedule, so a rerun keeps the same Droplet.
    if not wf.get_attr("hostname"):
        wf.set_variable("hostname",
                        f"h{hashlib.md5(f'{wf.schedule_id}:hostname'.encode()).hexdigest()[:15]}",
                        tags="tfvar,db",
                        types="str")

    ssm_obj = {
        "DIGITALOCEAN_TOKEN": wf.inputvars["DO_TOKEN"],
        "DIGITALOCEAN_ACCESS_TOKEN": wf.inputvars["DO_TOKEN"]
    }

    wf.vars.timeout = 600

    tf = TFConstructor(workflow=wf,
                       execgroup_name=wf.execgroups.tf_execgroup.name,
                       ssm_obj=ssm_obj,
                       provider="do",
                       resource_name=wf.vars.hostname,
                       resource_type="server")

    # Use the hostname for both name and hostname on the server record.
    tf.include(values={
        "do_region": do_region,
        "name": wf.vars.hostname,
        "hostname": wf.vars.hostname
    })

    tf.output(keys=["id",
                    "hostname",
                    "image",
                    "private_ip",
                    "public_ip",
                    "do_region",
                    "urn"])

    wf.workflows.tf_executor.insert(display=True, **tf.get())

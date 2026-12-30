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

import shlex

from config0_publisher.terraform import TFConstructor


def run(wf):
    """Declare a DigitalOcean Kubernetes cluster with one autoscaling node pool."""
    wf.run_timeout = 3600

    doks_cluster_name = wf.required("doks_cluster_name", tags="tfvar,db", types="str")
    wf.required("do_region", tags="tfvar,db", types="str", default="lon1")
    wf.optional("doks_cluster_version", tags="tfvar,db", types="str", default="1.37")
    wf.optional("doks_cluster_pool_size", tags="tfvar", types="str", default="s-1vcpu-2gb-amd")
    wf.optional("doks_cluster_pool_node_count", tags="tfvar", types="int", default="1")
    wf.optional("doks_cluster_autoscale_min", tags="tfvar", types="int", default="1")
    wf.optional("doks_cluster_autoscale_max", tags="tfvar", types="int", default="3")
    tf_runtime = wf.optional("tf_runtime", default="tofu:1.13.11", types="str")

    wf.add_execgroup("config0-hub:::do::doks", "tf_execgroup")
    wf.add_subworkflow("config0-hub:::config0_core::tf_executor")

    wf.vars.timeout = 2700

    tf = TFConstructor(workflow=wf,
                       execgroup_name=wf.execgroups.tf_execgroup.name,
                       provider="do",
                       ssm_obj={"DIGITALOCEAN_TOKEN": shlex.quote(wf.inputvars["DO_TOKEN"])},
                       tf_runtime=tf_runtime,
                       resource_name=doks_cluster_name,
                       resource_type="doks")

    tf.output(keys=["cluster_id",
                    "doks_version",
                    "do_region",
                    "service_subnet",
                    "urn",
                    "vpc_uuid",
                    "endpoint"])

    wf.workflows.tf_executor.insert(display=True, **tf.get())

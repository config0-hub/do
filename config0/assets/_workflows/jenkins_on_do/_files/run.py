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


class Main(newSchedWorkflow):

    def __init__(self, workflowargs):
        newSchedWorkflow.__init__(self, workflowargs)
        wf = self.wf
        # Add required subworkflows
        wf.add_subworkflow("config0-hub:::do::new_do_ssh_key")
        wf.add_subworkflow("config0-hub:::do::droplet")
        wf.add_subworkflow("config0-hub:::jenkins::jenkins_on_docker")

    def _declare_common_inputs(self):
        wf = self.wf
        # Add required parameters
        wf.required("name", types="str")
        wf.required("do_region", tags="droplet", types="str", default="NYC1")
        wf.required("size", tags="droplet", types="str", default="s-1vcpu-2gb")

        # Add optional parameters
        wf.optional("with_monitoring", tags="droplet", types="bool")
        wf.optional("with_backups", tags="droplet", types="bool")
        wf.optional("with_ipv6", tags="droplet", types="bool")
        wf.optional("with_resize_disk", tags="droplet", types="bool")
        wf.optional("cloud_tags_hash", tags="ssh_key,droplet", types="str")

    def _set_hostname(self):
        wf = self.wf
        wf.set_variable(
            "hostname", f"{wf.vars.name}-vm", tags="droplet,jenkins", types="str"
        )

    def _set_ssh_key_name(self):
        wf = self.wf
        wf.set_variable(
            "ssh_key_name", f"{wf.vars.name}-ssh-key", tags="ssh_key,jenkins", types="str"
        )

    def run_ssh_key(self):
        wf = self.wf
        self._declare_common_inputs()
        self._set_ssh_key_name()
        wf.verify_variables()

        arguments = wf.get_tagged_vars(tag="ssh_key", output="dict")

        human_description = f"Create and upload ssh key name {wf.vars.ssh_key_name}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return wf.workflows.new_do_ssh_key.insert(display=True, **inputargs)

    def run_droplet(self):
        wf = self.wf
        self._declare_common_inputs()

        # by default, it references a selector defined in the config0.yml
        wf.required(
            "ssh_key_id",
            tags="droplet",
            types="str",
            default="selector:::ssh_key_info::ssh_key_id",
        )

        self._set_hostname()
        wf.verify_variables()

        arguments = wf.get_tagged_vars(tag="droplet", output="dict")

        human_description = f'Create droplet hostname {wf.vars.hostname}'
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return wf.workflows.droplet.insert(display=True, **inputargs)

    def run_jenkins_ans(self):
        wf = self.wf
        self._declare_common_inputs()
        self._set_ssh_key_name()
        self._set_hostname()
        wf.verify_variables()

        arguments = wf.get_tagged_vars(tag="jenkins", output="dict")

        human_description = f"Install Jenkins on hostname {wf.vars.hostname}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return wf.workflows.jenkins_on_docker.insert(display=True, **inputargs)

    def run(self):
        self.add_job("ssh_key")
        self.add_job("droplet")
        self.add_job("jenkins_ans")

        return self.finalize_jobs()

    def schedule(self):
        # Create and upload SSH key
        sched = self.new_schedule()
        sched.job = "ssh_key"
        sched.archive.run_timeout = 900
        sched.archive.timewait = 120
        sched.human_description = "Create and upload ssh-key to DO"
        sched.on_success = ["droplet"]
        self.add_schedule()

        # Create droplet
        sched = self.new_schedule()
        sched.job = "droplet"
        sched.archive.run_timeout = 1200
        sched.archive.timewait = 180
        sched.human_description = "Create droplet on DO"
        sched.on_success = ["jenkins_ans"]
        self.add_schedule()

        # Install Jenkins
        sched = self.new_schedule()
        sched.job = "jenkins_ans"
        sched.archive.run_timeout = 1800
        sched.archive.timewait = 180
        sched.human_description = "Install Jenkins on VM"
        self.add_schedule()

        return self.get_schedules()

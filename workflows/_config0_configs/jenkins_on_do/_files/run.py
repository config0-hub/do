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

        # Add required parameters
        self.parse.add_required(key="name", types="str")
        self.parse.add_required(key="do_region", tags="droplet", types="str", default="NYC1")
        self.parse.add_required(key="size", tags="droplet", types="str", default="s-1vcpu-2gb")

        # Add optional parameters
        self.parse.add_optional(key="with_monitoring", tags="droplet", types="bool")
        self.parse.add_optional(key="with_backups", tags="droplet", types="bool")
        self.parse.add_optional(key="with_ipv6", tags="droplet", types="bool")
        self.parse.add_optional(key="with_resize_disk", tags="droplet", types="bool")
        self.parse.add_optional(key="cloud_tags_hash", tags="ssh_key,droplet", types="str")

        # Add required subworkflows
        self.workflow.add_subworkflow("config0-hub:::do::new_do_ssh_key")
        self.workflow.add_subworkflow("config0-hub:::do::droplet")
        self.workflow.add_subworkflow("config0-hub:::jenkins::jenkins_on_docker")

        self.workflow.init_subworkflows()

    def _set_hostname(self):
        self.workflow.set_variable("hostname",
                                   f"{self.workflow.name}-vm",
                                   tags="droplet,jenkins",
                                   types="str")

    def _set_ssh_key_name(self):
        self.workflow.set_variable("ssh_key_name",
                                   f"{self.workflow.name}-ssh-key",
                                   tags="ssh_key,jenkins",
                                   types="str")

    def run_ssh_key(self):
        self.workflow.init_variables()
        self._set_ssh_key_name()
        self.workflow.verify_variables()

        arguments = self.workflow.get_tagged_vars(tag="ssh_key", output="dict")

        human_description = f"Create and upload ssh key name {self.workflow.ssh_key_name}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return self.workflow.new_do_ssh_key.insert(display=True, **inputargs)

    def run_droplet(self):
        # by default, it references a selector defined in the config0.yml
        self.parse.add_required(key="ssh_key_id",
                                tags="droplet",
                                types="str",
                                default="selector:::ssh_key_info::ssh_key_id")

        self.workflow.init_variables()
        self._set_hostname()
        self.workflow.verify_variables()

        arguments = self.workflow.get_tagged_vars(tag="droplet", output="dict")

        human_description = f'Create droplet hostname {self.workflow.hostname}'
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return self.workflow.droplet.insert(display=True, **inputargs)

    def run_jenkins_ans(self):
        self.workflow.init_variables()
        self._set_ssh_key_name()
        self._set_hostname()
        self.workflow.verify_variables()

        arguments = self.workflow.get_tagged_vars(tag="jenkins", output="dict")

        human_description = f"Install Jenkins on hostname {self.workflow.hostname}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return self.workflow.jenkins_on_docker.insert(display=True, **inputargs)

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

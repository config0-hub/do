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


def _find_key_row(stack, resource_type):
    """Return the only matching key or None so the caller can try another source."""
    rows = stack.get_resource(resource_type=resource_type, name=stack.key_name)

    if len(rows) > 1:
        raise Exception(f"expected at most one {resource_type} named "
                        f"{stack.key_name}, found {len(rows)}")

    if not rows:
        return None

    stack.logger.debug(f"found public key {resource_type} {stack.key_name}")
    return rows[0]


def _get_ssh_public_key(stack):
    """Prefer a key pair and return the public key as base64 for Terraform."""
    results = _find_key_row(stack, "ssh_key_pair")

    if not results:
        results = _find_key_row(stack, "ssh_public_key")

    # No inputvars lookup: an inputvars row holds only its SSM path, never the
    # set's values.
    if not results:
        raise Exception("could not retrieve public key")

    public_key_hash = results.get("public_key_hash")

    if public_key_hash:
        return public_key_hash

    public_key = results.get("public_key")

    if public_key:
        return stack.serialize(public_key, json=False)

    raise Exception("could not retrieve public key/public key hash from query")


def run(stackargs):
    """Register a public key from a Config0 resource in DigitalOcean."""
    stack = newStack(stackargs)
    stack.archive.run_timeout = 600

    stack.parse.add_optional(key="key_name")
    stack.parse.add_optional(key="name", types="str")

    stack.add_execgroup("config0-hub:::do::ssh_key_upload", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")

    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()

    if not stack.get_attr("key_name") and stack.get_attr("name"):
        stack.set_variable("key_name", stack.name, types="str")

    if not stack.get_attr("key_name"):
        raise Exception("key_name or name variable has to be set")

    stack.set_variable("ssh_key_name", stack.key_name, tags="tfvar,db", types="str")
    stack.set_variable(
        "ssh_public_key", _get_ssh_public_key(stack), tags="tfvar", types="str"
    )
    stack.set_variable("timeout", 600)

    ssm_obj = {
        "DIGITALOCEAN_TOKEN": stack.inputvars["DO_TOKEN"],
        "DIGITALOCEAN_ACCESS_TOKEN": stack.inputvars["DO_TOKEN"]
    }

    tf = TFConstructor(
        stack=stack,
        execgroup_name=stack.tf_execgroup.name,
        provider="do",
        tf_runtime="tofu:1.13.11",
        ssm_obj=ssm_obj,
        resource_name=stack.ssh_key_name,
        resource_type="ssh_public_key"
    )

    # A DigitalOcean SSH key has no region, so the state keys on "global".
    tf.include(values={
        "name": stack.ssh_key_name,
        "ssh_key_name": stack.ssh_key_name
    })

    stack.tf_executor.insert(display=True, **tf.get())

    return stack.get_results()

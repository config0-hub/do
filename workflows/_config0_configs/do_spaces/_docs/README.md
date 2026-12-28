# Create a private, versioned DigitalOcean Spaces bucket

Draft. Live validation is pending.

Run `config0-hub:::do::do_spaces` with a unique `spaces_bucket` such as
`acme-web-artifacts` and a Spaces region such as `do_region=fra1`.
The workflow creates a new bucket. Upload objects separately with private ACLs.

Supply `SPACES_ACCESS_KEY_ID` and `SPACES_SECRET_ACCESS_KEY` through a
run_definition input-variable set. The provider only uses the Spaces keys.
DigitalOcean requires [full Spaces access](https://docs.digitalocean.com/products/spaces/how-to/manage-access/)
to create buckets and configure versioning. Isolate the team and restrict
who can run or change this code. Use separate bucket-scoped keys for apps.
Follow the [Replay steps](../../../../README.md#replay) with the two
Spaces environment names. Do not reuse the provisioning keys in apps.

Check the returned `endpoint` and `bucket_domain_name` in DigitalOcean.
Verify versioning, write two versions of a test object as an authorized
client and check that an anonymous GET fails. Compare live permissions
before approval. The bucket ACL alone cannot prevent a public object ACL.
Versions consume storage. Destroy will fail while objects or versions
remain. The workflow never empties the bucket.

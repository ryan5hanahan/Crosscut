# Disposable recon VPS (Terraform / OpenTofu)

Stands up a throwaway, clean-IP cloud box preloaded with OSS recon tooling, so
**authorized** bug-bounty recon runs from a fresh IP you tear down after the
engagement. **Compute is AWS** (EC2 + optional Elastic IP); there is **no inbound
service and no DNS** — recon is outbound, so the box only needs SSH in and
everything out. `tofu` (shipped in crosscut) works in place of `terraform`.

Preloaded for the non-root `recon` user (via ProjectDiscovery's `pdtm` + a couple
of extras, all upstream installs): subfinder, dnsx, httpx, nuclei (+ templates),
naabu, katana and the rest of `pdtm -ia`, plus ffuf. Go is installed so you can
`go install` anything else you need on the spot.

> **Authorized use only.** Run this only against targets you are explicitly
> permitted to test. A clean IP is not permission.

## Prerequisites

- AWS credentials in your environment, and an existing **EC2 key pair** (`ssh_key_name`).
- Your current public IP, for `ssh_allowed_cidr` (as `your_ip/32`).

## Use

```sh
cd infra/recon-vps
cp terraform.tfvars.example terraform.tfvars   # edit: your_ip/32, key name, arch
terraform init
terraform apply                                # (or: tofu init && tofu apply)
```

`terraform.tfvars`, state and `.terraform/` are gitignored — your source IP and
key name never enter the repo. After apply:

```sh
terraform output ssh              # ssh ec2-user@<ip>
ssh ec2-user@<ip>
sudo -iu recon                    # become the recon user; tools are on PATH
subfinder -d target.example.com | httpx -silent
```

First boot installs Go and the tools via cloud-init; give it a few minutes. Watch
`/var/log/recon-provision.log` on the box if anything looks missing — a tool that
fails to install is logged there and skipped rather than aborting the whole box.
Keep recon output in **`/home/recon`** (the `recon` user's home) and pull it off the
box before you destroy it.

## OPSEC

The clean, rotating IP is the whole point of this module — treat it that way:

- **Tear down after each engagement** (`terraform destroy`). A long-lived recon box
  accrues logs, fingerprints and attribution; a fresh one per program keeps your
  source IP clean and uncorrelated.
- **Stay within program scope and rate limits.** A VPS can hammer a target far
  faster than your laptop — throttle nuclei/naabu/ffuf to what the program allows.
  Out-of-scope hosts stay out of scope even when they resolve.
- **AUTHORIZED targets only.** Recon is still testing; only point these tools at
  assets a program explicitly lists.
- **Lock SSH** to your own `/32` (the variable validation already refuses
  `0.0.0.0/0`); the box has no other inbound.
- Set `assign_eip = false` if you'd rather rotate the IP on every stop/start instead
  of holding one Elastic IP for the engagement.

## Cost & teardown

A `t3.medium`/`t4g.medium` + (if `assign_eip`) an in-use Elastic IP — a few
USD/month if left up, which you shouldn't.

```sh
terraform destroy
```

## Porting to another cloud

Compute (`aws_instance`, `aws_eip`, SG) is the only AWS-specific part. Swap it for a
GCP/Azure equivalent to port it — the user-data provisioning is cloud-agnostic.

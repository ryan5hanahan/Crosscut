# Recon fleet (Terraform / OpenTofu)

A deliberately **minimal, axiom-style** recon fleet: `count = var.fleet_size`
disposable EC2 nodes (Amazon Linux 2023) plus a dispatch script that splits a
target list across them, runs a recon command on each in parallel, and collects
the output. **Compute is AWS**; there is **no DNS** — nodes are reached by public
IP over SSH only. `tofu` (shipped in crosscut) works in place of `terraform`.

This is **not** a reimplementation of [axiom](https://github.com/pry0cc/axiom) —
no fleet manager, no images, no scan wrappers. Just `count=N` instances and a
`scp`+`ssh` fan-out script.

> **Authorized use only.** Run this only against targets you are permitted to
> test. A fleet multiplies your request rate by the number of nodes — you are
> responsible for staying within each program's **scope and rate limits**. Run
> nothing against anyone you are not authorized to test.

## What you get

- `var.fleet_size` EC2 nodes sharing **one** security group: inbound **SSH only**
  from `ssh_allowed_cidr` (the variable refuses `0.0.0.0/0`), egress open.
- Each node has a `recon` user with Go and the ProjectDiscovery toolset
  (`httpx`, `nuclei`, `subfinder`, ...) installed via `pdtm` and symlinked onto
  the default `PATH`. Individual tool failures are tolerated at boot.
- `fleet-dispatch.sh` to drive the whole fleet from your laptop.

## Prerequisites

- AWS credentials in your environment, and an existing **EC2 key pair**
  (`ssh_key_name`). The private key must be loaded in your SSH agent (or default
  key path) so `ssh`/`scp` can reach the nodes.
- `terraform` (or `tofu`), plus `jq` and `ssh`/`scp` for the dispatch script
  (all ship in crosscut).

## Use

```sh
cd infra/recon-fleet
cp terraform.tfvars.example terraform.tfvars   # edit: region, key name, your_ip/32, fleet_size
terraform init
terraform apply                                # (or: tofu init && tofu apply)
```

`terraform.tfvars`, state and `.terraform/` are gitignored — your source IP and
key name never enter the repo. Give the nodes a minute to finish installing the
toolset, then dispatch:

```sh
./fleet-dispatch.sh targets.txt 'httpx -l targets.txt -silent'
./fleet-dispatch.sh targets.txt 'nuclei -l targets.txt'
```

The script splits `targets.txt` into one nearly-equal chunk per node, `scp`s each
chunk to that node as `/home/recon/targets.txt`, runs the command on every node
in parallel, and writes each node's stdout to `./fleet-results/<ip>.out` (stderr
to `<ip>.err`). Re-running overwrites both — it is idempotent.

## OPSEC

- **Scope + rate limits first.** The fleet fans your traffic out across N source
  IPs at N× the rate; keep per-node flags conservative and respect the program.
- **Lock SSH** to your own `/32` (the variable validation refuses `0.0.0.0/0`).
- **Disposable.** These are throwaway boxes — tear them down between engagements
  so logs and attribution don't accrue.

## Cost & teardown

`var.fleet_size` × a small instance, billed while running. Destroy when done:

```sh
terraform destroy
```

## Porting to another cloud

The only AWS-specific parts are `aws_instance`, the AMI lookup and the security
group. Swap them for a GCP/Azure equivalent that yields a list of public IPs and
`fleet-dispatch.sh` keeps working — not implemented until there's a need.

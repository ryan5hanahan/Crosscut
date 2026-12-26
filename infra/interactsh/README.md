# Self-hosted interactsh (Terraform / OpenTofu)

Stands up your **own** [interactsh](https://github.com/projectdiscovery/interactsh)
OOB-interaction server on a domain you control, so blind SSRF/RCE/XXE callbacks go
to infrastructure you own instead of the shared public `oast.*` servers. Default
provider is **AWS** (EC2 + Elastic IP + Route53). `tofu` (shipped in crosscut) works
in place of `terraform`.

> **Authorized use only.** Run this for your own testing against targets you are
> permitted to test. The DNS/HTTP/SMTP/LDAP ports are world-open by necessity (that
> is how OOB capture works); SSH is restricted to `ssh_allowed_cidr`.

## Prerequisites

- An AWS account with credentials in your environment (`aws configure` / env vars).
- A domain whose **public hosted zone already exists in Route53** (`parent_domain`).
  The module delegates a subdomain (`oob.example.com`) to the server inside it.
- An existing **EC2 key pair** (`ssh_key_name`) in the chosen region.

## Use

```sh
cd infra/interactsh
cp terraform.tfvars.example terraform.tfvars   # then edit: domain, IP/32, token
terraform init
terraform apply                                # (or: tofu init && tofu apply)
```

`terraform.tfvars`, state and `.terraform/` are gitignored — your domain, source IP
and token never enter the repo.

After apply, DNS delegation takes a few minutes to propagate and the server
ACME-issues its TLS cert on first use. Then point the client (interactsh-client is
already in crosscut):

```sh
interactsh-client -server https://oob.example.com -token <your auth_token>
```

Outputs give the domain, public IP, nameservers and the exact client command.

## How it works

- One **Elastic IP** is allocated first, then baked into the server's user-data and
  published as `ns1`/`ns2` A records — so the box is its own authoritative NS.
- The subdomain is **delegated** (NS record in the parent zone) to those names.
- **user-data** installs the pinned `interactsh-server` release (arch-matched) and
  runs it under systemd, authoritative for the OOB domain.

## Cost & teardown

Roughly a `t3.micro`/`t4g.micro` + an in-use Elastic IP — a few USD/month. Tear it
all down with:

```sh
terraform destroy
```

## Porting to another cloud

The only provider-specific resources are compute (`aws_instance`, `aws_eip`) and DNS
(`aws_route53_record`). Swap those for the GCP/Azure equivalents and keep
`variables.tf` / `user-data.sh.tftpl` as-is. Not implemented until there's a need.

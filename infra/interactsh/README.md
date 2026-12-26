# Self-hosted interactsh (Terraform / OpenTofu)

Stands up your **own** [interactsh](https://github.com/projectdiscovery/interactsh)
OOB-interaction server on a domain you control, so blind SSRF/RCE/XXE callbacks go
to infrastructure you own instead of the shared public `oast.*` servers. **Compute is
AWS** (EC2 + Elastic IP); **DNS delegation is pluggable** (`manual` / `cloudflare` /
`route53`). `tofu` (shipped in crosscut) works in place of `terraform`.

> **Authorized use only.** Run this for your own testing against targets you are
> permitted to test. The DNS/HTTP/SMTP/LDAP ports are world-open by necessity (that
> is how OOB capture works); SSH is restricted to `ssh_allowed_cidr`.

## The one hard rule about DNS

interactsh **is the authoritative nameserver** for the OOB domain — it answers DNS
queries itself to catch DNS-based callbacks. So the OOB (sub)domain must be
**delegated** to your server's IP with `NS` + glue `A` records. Two consequences:

- You delegate a **subdomain** (e.g. `oob.example.com`), keeping the rest of the
  domain wherever it already lives.
- The OOB subdomain must be **DNS-only** — never proxied/forwarded. (More under OPSEC.)

## Prerequisites

- AWS credentials in your environment, and an existing **EC2 key pair** (`ssh_key_name`).
- A domain you control, plus a way to add records at its DNS host (see below).

## Use

```sh
cd infra/interactsh
cp terraform.tfvars.example terraform.tfvars   # edit: domain, your_ip/32, token, dns_mode
terraform init
terraform apply                                # (or: tofu init && tofu apply)
```

`terraform.tfvars`, state and `.terraform/` are gitignored — your domain, source IP
and token never enter the repo. After apply:

```sh
terraform output dns_records        # the records to create (if dns_mode = manual)
terraform output client_command     # how to point the client
interactsh-client -server https://oob.example.com -token <your token>
```

DNS delegation takes a few minutes to propagate; the server ACME-issues TLS on first use.

## DNS setup — your stack (Namecheap registrar + Cloudflare DNS)

Your domains are **registered at Namecheap** but their DNS is **hosted at
Cloudflare** (Namecheap → Domain → Nameservers = Cloudflare's). That is the normal,
recommended setup — and it means **you add the delegation in Cloudflare, and touch
Namecheap for nothing.**

### Option 1 — Cloudflare, automated (easiest)

Set in `terraform.tfvars`:

```hcl
dns_mode             = "cloudflare"
cloudflare_api_token = "…"   # a token with Zone:DNS:Edit on the parent zone
```

`terraform apply` creates, in your Cloudflare zone, all **DNS-only** (grey-cloud):
`ns1.oob` A → EIP, `ns2.oob` A → EIP, and two `oob` NS records → `ns1/ns2.oob.<domain>`.

### Option 2 — Cloudflare, by hand (`dns_mode = "manual"`)

In the Cloudflare dashboard → your domain → **DNS → Records**, add (take the IP from
`terraform output public_ip`):

| Type | Name       | Content / Target        | Proxy      |
|------|------------|-------------------------|------------|
| A    | `ns1.oob`  | `<EIP>`                 | DNS only   |
| A    | `ns2.oob`  | `<EIP>`                 | DNS only   |
| NS   | `oob`      | `ns1.oob.example.com`   | (n/a)      |
| NS   | `oob`      | `ns2.oob.example.com`   | (n/a)      |

**Grey cloud / DNS-only is mandatory** — an orange-clouded (proxied) record sends
traffic through Cloudflare and OOB capture breaks.

### When you'd touch Namecheap instead

Only if you want a **whole dedicated domain** for OOB *not* on Cloudflare (nice for
OPSEC — see below). Then at Namecheap → Domain → **Nameservers → Custom DNS**, set
`ns1.yourdomain.tld` / `ns2.yourdomain.tld`, and register their glue under
**Advanced DNS → Personal DNS Server** (or the "Nameserver registration" tool),
pointing both at the EIP. interactsh is then authoritative for the entire domain;
run it with `subdomain = ""`-style config (set `parent_domain` to that domain and
delegate at the apex). This path is manual at the registrar; Terraform still builds
the server + prints `dns_records`.

## OPSEC

For bug bounty the bar is low, but a few habits matter — and they answer the
"domain fronting?" question:

- **Domain fronting is effectively dead.** AWS CloudFront, Cloudflare, Google and
  Azure all broke it (SNI/Host mismatch rejected) around 2018. You can't front an
  interactsh server anyway — OOB needs the domain **delegated to your NS**, which a
  CDN edge won't do. Don't plan around it. The modern equivalent for C2/HTTP is a
  **redirector** (an nginx/Caddy box or a CDN with a legitimately-categorized domain
  in front of the real server) — overkill for OOB, relevant only to C2 egress.
- **Use a dedicated throwaway domain**, not one tied to your name/main infra — the
  OOB domain and server IP are visible to the target and logged. Rotate per program
  if you care about correlation.
- **Keep the subdomain DNS-only** (no Cloudflare proxy): it both breaks OOB *and*
  would route your callbacks through a third party.
- **Set `auth_token`** so only your client can register/poll; leaving it empty makes
  an open relay anyone can use.
- **Lock SSH** to your own `/32` (the variable validation already refuses
  `0.0.0.0/0`); the OOB ports must stay open, SSH must not.
- **Tear down between engagements** (`terraform destroy`) — a long-lived OOB box
  accrues logs and attribution.

## Cost & teardown

A `t3.micro`/`t4g.micro` + an in-use Elastic IP — a few USD/month.

```sh
terraform destroy
```

## Porting to another cloud

Compute (`aws_instance`, `aws_eip`, SG) is the only AWS-specific part; DNS is already
pluggable in `dns.tf`. Swap the compute for a GCP/Azure equivalent to port it — not
implemented until there's a need.

# DNS delegation — the OOB subdomain is delegated to the interactsh server, which is
# the authoritative nameserver for it. Two NS labels pointing at the one EIP satisfy
# resolvers (the A records are the glue). Pick how it's created with var.dns_mode:
#
#   manual     (default) — this module creates NOTHING here; read the `dns_records`
#                output and add them at your DNS host (see README: Namecheap/Cloudflare).
#   cloudflare           — created in your Cloudflare zone (needs cloudflare_api_token).
#   route53              — created in your Route53 hosted zone.

# ---------- Cloudflare (the common case here) ----------
data "cloudflare_zone" "parent" {
  count = var.dns_mode == "cloudflare" ? 1 : 0
  name  = var.parent_domain
}

resource "cloudflare_record" "ns1_a" {
  count   = var.dns_mode == "cloudflare" ? 1 : 0
  zone_id = data.cloudflare_zone.parent[0].id
  name    = "ns1.${var.subdomain}" # relative to the zone -> ns1.<subdomain>.<domain>
  type    = "A"
  content = aws_eip.is.public_ip
  ttl     = 300
  proxied = false # MUST be DNS-only; proxying breaks OOB
}

resource "cloudflare_record" "ns2_a" {
  count   = var.dns_mode == "cloudflare" ? 1 : 0
  zone_id = data.cloudflare_zone.parent[0].id
  name    = "ns2.${var.subdomain}"
  type    = "A"
  content = aws_eip.is.public_ip
  ttl     = 300
  proxied = false
}

# Cloudflare needs one NS record per nameserver (single value each).
resource "cloudflare_record" "ns_delegation_1" {
  count   = var.dns_mode == "cloudflare" ? 1 : 0
  zone_id = data.cloudflare_zone.parent[0].id
  name    = var.subdomain
  type    = "NS"
  content = "ns1.${local.oob_domain}"
  ttl     = 300
}

resource "cloudflare_record" "ns_delegation_2" {
  count   = var.dns_mode == "cloudflare" ? 1 : 0
  zone_id = data.cloudflare_zone.parent[0].id
  name    = var.subdomain
  type    = "NS"
  content = "ns2.${local.oob_domain}"
  ttl     = 300
}

# ---------- Route53 ----------
data "aws_route53_zone" "parent" {
  count        = var.dns_mode == "route53" ? 1 : 0
  name         = var.parent_domain
  private_zone = false
}

resource "aws_route53_record" "ns1_a" {
  count   = var.dns_mode == "route53" ? 1 : 0
  zone_id = data.aws_route53_zone.parent[0].zone_id
  name    = "ns1.${local.oob_domain}"
  type    = "A"
  ttl     = 300
  records = [aws_eip.is.public_ip]
}

resource "aws_route53_record" "ns2_a" {
  count   = var.dns_mode == "route53" ? 1 : 0
  zone_id = data.aws_route53_zone.parent[0].zone_id
  name    = "ns2.${local.oob_domain}"
  type    = "A"
  ttl     = 300
  records = [aws_eip.is.public_ip]
}

resource "aws_route53_record" "delegation" {
  count   = var.dns_mode == "route53" ? 1 : 0
  zone_id = data.aws_route53_zone.parent[0].zone_id
  name    = local.oob_domain
  type    = "NS"
  ttl     = 300
  records = ["ns1.${local.oob_domain}", "ns2.${local.oob_domain}"]
}

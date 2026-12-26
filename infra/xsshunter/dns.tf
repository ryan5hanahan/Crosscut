# DNS — XSS Hunter Express just needs a single A record for its host pointing at
# the EIP (it is NOT an authoritative nameserver; it serves callbacks over
# HTTP/HTTPS). Pick how the record is created with var.dns_mode:
#
#   manual     (default) — this module creates NOTHING here; read the `dns_records`
#                output and add the record at your DNS host (see README).
#   cloudflare           — created in your Cloudflare zone, DNS-only (needs cloudflare_api_token).
#   route53              — created in your Route53 hosted zone.

# ---------- Cloudflare (the common case here) ----------
data "cloudflare_zone" "parent" {
  count = var.dns_mode == "cloudflare" ? 1 : 0
  name  = var.parent_domain
}

resource "cloudflare_record" "a" {
  count   = var.dns_mode == "cloudflare" ? 1 : 0
  zone_id = data.cloudflare_zone.parent[0].id
  name    = var.subdomain # relative to the zone -> <subdomain>.<domain>
  type    = "A"
  content = aws_eip.xss.public_ip
  ttl     = 300
  proxied = false # MUST be DNS-only; proxying hides the EIP and breaks ACME/callbacks
}

# ---------- Route53 ----------
data "aws_route53_zone" "parent" {
  count        = var.dns_mode == "route53" ? 1 : 0
  name         = var.parent_domain
  private_zone = false
}

resource "aws_route53_record" "a" {
  count   = var.dns_mode == "route53" ? 1 : 0
  zone_id = data.aws_route53_zone.parent[0].zone_id
  name    = local.host
  type    = "A"
  ttl     = 300
  records = [aws_eip.xss.public_ip]
}

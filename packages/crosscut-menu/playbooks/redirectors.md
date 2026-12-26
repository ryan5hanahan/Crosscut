# Redirectors (C2 / OOB infrastructure)

> **Authorized engagements only.** Redirectors are standard red-team / pentest
> infrastructure for hiding and protecting your own team server during work you are
> contracted/permitted to perform. Use them against targets you are authorized to test.

## Why (and why not domain fronting)

**Domain fronting is dead.** AWS CloudFront, Cloudflare, Google and Azure all began
rejecting requests whose TLS SNI ≠ HTTP Host (~2018), which is exactly what fronting
relied on. Don't design around it. The durable replacement is a **redirector**: a
cheap, disposable host (or CDN) that sits in front of the real team server and
forwards only legitimate C2/callback traffic to it.

A redirector buys you:
- **Attribution hiding** — the target only ever sees the redirector's IP/domain; the
  team server IP is never exposed and is firewalled to accept only the redirector.
- **Traffic filtering** — drop/redirect sandbox, scanner and IR traffic (wrong URI,
  User-Agent, header, or method) to a decoy site; only your beacon profile passes.
- **Resilience** — burn a flagged redirector and stand up another without moving the
  team server.
- **Categorization / TLS** — put a legit-looking, categorized domain + valid cert in
  front.

```
 target  ──HTTPS──▶  redirector (disposable VPS / CDN)  ──restricted──▶  team server
                      filters by URI/UA/header                           (SG: only redirector)
```

## Types

| Type | Tool | Filtering | Notes |
|------|------|-----------|-------|
| Dumb TCP | `socat`, iptables DNAT | none | simplest; relays everything, incl. scanners |
| HTTP(S) | nginx / Apache mod_rewrite / Caddy | rich (URI/UA/header) | the workhorse; pair with your C2 malleable profile |
| DNS | `dnsmasq` / bind forwarder, or a second interactsh-style NS | limited | for DNS C2 / OOB |
| CDN ("domain borrowing") | Cloudflare Workers, CloudFront behavior | at the edge | the fronting successor; categorized edge domain |

## Recipes

### 1. Dumb TCP relay (socat)

```sh
# redirector :443  ->  team-server:443   (no filtering — use only when you must)
socat TCP4-LISTEN:443,fork,reuseaddr TCP4:TEAM_SERVER_IP:443
```

### 2. nginx HTTPS redirector (filter + decoy fallback)

Only requests matching your beacon profile reach the team server; everything else
gets a benign decoy. TLS via certbot.

```nginx
# /etc/nginx/conf.d/redir.conf
map $http_user_agent $is_beacon {
    default                 0;
    "~^Mozilla/5.0 .*CrosscutBeacon" 1;   # match YOUR C2 profile UA exactly
}

server {
    listen 443 ssl http2;
    server_name cdn.example.com;                 # categorized, valid-cert domain
    ssl_certificate     /etc/letsencrypt/live/cdn.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/cdn.example.com/privkey.pem;

    # Beacon paths + UA  ->  team server
    location ~ ^/(api/v1/jobs|cdn/assets|updates)/ {
        if ($is_beacon = 0) { return 302 https://www.example-decoy.com$request_uri; }
        proxy_pass https://TEAM_SERVER_IP:443;
        proxy_ssl_verify off;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
    }

    # Everything else  ->  decoy (what a curious analyst / scanner sees)
    location / { return 302 https://www.example-decoy.com$request_uri; }
}
```

```sh
certbot certonly --nginx -d cdn.example.com   # valid TLS; then reload nginx
```

### 3. Apache mod_rewrite (.htaccess-style, Cobalt-Strike-classic)

```apache
RewriteEngine On
# Only the exact beacon URIs + UA pass; else redirect to decoy.
RewriteCond %{REQUEST_URI}       ^/(api/v1/jobs|cdn/assets)/ [NC]
RewriteCond %{HTTP_USER_AGENT}   CrosscutBeacon              [NC]
RewriteRule ^.*$ https://TEAM_SERVER_IP:443%{REQUEST_URI} [P,L]
RewriteRule ^.*$ https://www.example-decoy.com/? [R=302,L]
```

### 4. Caddy (automatic TLS, least config)

```caddy
cdn.example.com {
    @beacon {
        path /api/v1/jobs/* /cdn/assets/*
        header User-Agent *CrosscutBeacon*
    }
    reverse_proxy @beacon https://TEAM_SERVER_IP:443 {
        transport http { tls_insecure_skip_verify }
    }
    redir https://www.example-decoy.com{uri} 302    # default: decoy
}
```

## Matching your C2

Make the redirector's allow-rules match your framework's HTTP listener exactly:
- **Sliver** — set the HTTP C2 `PollTimeout`/paths and a custom profile; mirror its
  URIs + headers in the redirector allowlist.
- **Mythic** — the HTTP (C2 profile) `GET/POST` URIs and headers in the profile JSON.
- **Empire** — listener `DefaultProfile` (URIs|UA|headers); copy those into the rule.

Keep one redirector per channel (HTTP, DNS) so burning one doesn't take the rest.

## OPSEC

- **Firewall the team server** to accept C2 ports ONLY from the redirector's IP (in
  crosscut terms: on the handler host use `crosscut-fw listen <port>` only while
  working, and restrict the cloud SG to the redirector). The team server should never
  be directly reachable by targets.
- **Disposable redirectors** — cheap VPS or CDN, one per engagement, torn down after.
- **Categorized domain + valid TLS** on the redirector; aged/categorized domains
  survive proxy inspection better than fresh ones.
- **Decoy everything that doesn't match** — a scanner or analyst should see a boring
  real-looking site, not a 404 or an open proxy.
- **Scrub/rotate logs** on the redirector; it sees target IPs.

## References

- Cobalt Strike redirector guides (mod_rewrite profiles) — concepts apply to any C2.
- ProjectDiscovery interactsh (self-hosted OOB) — see `infra/interactsh/` in this repo.
- RedTeam Infrastructure Wiki (bluescreenofjeff) — Apache/nginx redirector patterns.

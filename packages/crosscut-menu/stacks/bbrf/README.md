# bbrf — CouchDB backend for the BBRF recon client

Single-node [CouchDB](https://couchdb.apache.org/) that the `bbrf` client
(crosscut extra, `pipx install bbrf`) stores its recon data in: programs, scope,
domains, IPs, URLs, services, tags, alerts.

- UI (Fauxton): http://localhost:5984/_utils
- Admin login: `admin` / `crosscut-bbrf`  (demo password — fine for a local,
  loopback-only DB; change it in `compose.yaml` if you expose this box)
- Bound to `127.0.0.1` only. Not reachable off-host.

```bash
crosscut-stack bbrf up      # pull + start CouchDB
crosscut-stack bbrf down    # stop + remove (named volume "couchdata" persists data)
```

## One-time BBRF init

CouchDB starts empty. Run this **once**, after `up`, to create the system
databases, a low-privilege `bbrf` user for the client, the `bbrf` database, its
security doc, and the design doc (views) the client queries. Adapted from the
upstream `bbrf-server` `couchdb/bbrf-init.sh`, pointed at this local node.

```bash
COUCHDB=http://localhost:5984
ADMIN=admin:crosscut-bbrf      # the compose admin creds
BBRF_USER=bbrf
BBRF_PASSWORD='change-me-bbrf' # the password the client will log in with

# system databases (standalone node needs these created explicitly)
curl -sf -u "$ADMIN" -X PUT "$COUCHDB/_users"
curl -sf -u "$ADMIN" -X PUT "$COUCHDB/_replicator"

# the client's low-priv user
curl -sf -u "$ADMIN" -X PUT "$COUCHDB/_users/org.couchdb.user:$BBRF_USER" \
     -H 'Content-Type: application/json' \
     -d '{"name":"'"$BBRF_USER"'","password":"'"$BBRF_PASSWORD"'","roles":[],"type":"user"}'

# the bbrf database + access grant for that user
curl -sf -u "$ADMIN" -X PUT "$COUCHDB/bbrf"
curl -sf -u "$ADMIN" -X PUT "$COUCHDB/bbrf/_security" \
     -H 'Content-Type: application/json' \
     -d '{"admins":{"names":[],"roles":[]},"members":{"names":["'"$BBRF_USER"'"],"roles":[]}}'

# the design doc (views) — fetched from the bbrf-server repo
curl -sf https://raw.githubusercontent.com/honoki/bbrf-server/main/couchdb/views.json -o /tmp/bbrf-views.json
curl -sf -u "$ADMIN" -X PUT "$COUCHDB/bbrf/_design/bbrf" \
     -H 'Content-Type: application/json' -d @/tmp/bbrf-views.json
```

## Point the client at it

Create `~/.bbrf/config.json`. The `couchdb` URL is the base plus the `/bbrf`
database name, and `username`/`password` are the low-priv user from init above:

```json
{
    "username": "bbrf",
    "password": "change-me-bbrf",
    "couchdb": "http://localhost:5984/bbrf",
    "ignore_ssl_errors": false
}
```

Then:

```bash
bbrf new test
bbrf inscope add '*.example.com'
bbrf scope in
```

See https://github.com/honoki/bbrf-client for the full client workflow.

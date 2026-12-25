# heartleech — DEFERRED

Blocker: heartleech.c (v1.0.0i, 2014) directly accesses the OpenSSL internal
struct member `ssl->tlsext_heartbeat`, which is opaque in OpenSSL 3.x (Fedora
45). Compilation fails; patching requires reworking against the OpenSSL 3 API.

Alternative: use the heartbleed test in `nmap --script ssl-heartbleed` or
`testssl.sh`, or carry a patch set that reimplements the heartbeat probe
without touching opaque OpenSSL structs.

#!/usr/bin/env python3
# DRAFT (P4/v1, gate G5) — shared parse+JSON helper for the release scripts.
# No third-party deps: stdlib only. Run with -I (isolated) by the .sh wrappers.
#
# Three subcommands, all fed a NORMALISED manifest on stdin so image and repo
# look identical to this code:
#     name|epoch|version|release|arch|disturl|license      (one per line)
# kiwi's *.packages is already in this shape; the repo wrapper synthesises it
# from rpm filenames (epoch/license unknown -> "(none)").
#
#   sbomlib.py sbom     --sources F --artifact ID --releasever N ...   -> CycloneDX JSON
#   sbomlib.py verify   --sbom F --sources F                           -> exit!=0 on drift
#   sbomlib.py provenance --sources F ... (no stdin)                   -> provenance JSON
#
# SBOM format: CycloneDX 1.5 JSON. syft is the preferred generator (the .sh
# picks it when present); this is the fail-closed fallback that needs no new
# host tools. Vendored-from-source tools (inventory/SOURCES.tsv) carry their
# upstream url + pinned sha256 as provenance; the full 106-pin set is recorded
# under metadata so verify can prove every pin is accounted for.
import argparse
import datetime
import hashlib
import json
import sys


def read_sources(path):
    """inventory/SOURCES.tsv -> {id: {version, filename, sha256, url}}. Cols:
    id<TAB>version<TAB>filename<TAB>sha256<TAB>url ; '#'/blank lines skipped."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            f = line.split("\t")
            if len(f) < 4:
                continue
            sid, ver, fn, sha = f[0], f[1], f[2], f[3]
            url = f[4] if len(f) > 4 else ""
            out[sid] = {"version": ver, "filename": fn, "sha256": sha, "url": url}
    return out


def read_manifest(fh):
    """Normalised pipe manifest -> list of dicts. license is the last field and
    may contain spaces (never '|'), so split with a fixed field count."""
    pkgs = []
    for line in fh:
        line = line.rstrip("\n")
        if not line:
            continue
        f = line.split("|", 6)
        if len(f) < 5:
            continue
        f += ["(none)"] * (7 - len(f))
        name, epoch, ver, rel, arch, _disturl, lic = f[:7]
        pkgs.append({
            "name": name,
            "epoch": None if epoch in ("(none)", "") else epoch,
            "version": ver,
            "release": rel,
            "arch": arch,
            "license": None if lic in ("(none)", "") else lic,
        })
    return pkgs


def purl(p):
    s = "pkg:rpm/fedora/%s@%s-%s" % (p["name"], p["version"], p["release"])
    q = []
    if p["arch"] and p["arch"] != "(none)":
        q.append("arch=%s" % p["arch"])
    if p["epoch"]:
        q.append("epoch=%s" % p["epoch"])
    return s + ("?" + "&".join(q) if q else "")


def component(p, sources):
    c = {
        "type": "library",
        "name": p["name"],
        "version": "%s-%s" % (p["version"], p["release"]),
        "purl": purl(p),
        "properties": [
            {"name": "crosscut:rpm.epoch", "value": p["epoch"] or "(none)"},
            {"name": "crosscut:rpm.release", "value": p["release"]},
            {"name": "crosscut:rpm.arch", "value": p["arch"]},
        ],
    }
    if p["license"]:
        c["licenses"] = [{"license": {"name": p["license"]}}]
    src = sources.get(p["name"])
    if src:
        # Vendored-from-source tool: bind upstream provenance + pinned digest.
        c["properties"].append({"name": "crosscut:source.pinned_version",
                                "value": src["version"]})
        c["hashes"] = [{"alg": "SHA-256", "content": src["sha256"]}]
        if src["url"] and src["url"] != "TODO":
            c["externalReferences"] = [{"type": "vcs", "url": src["url"]}]
    return c


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cmd_sbom(a):
    sources = read_sources(a.sources)
    pkgs = read_manifest(sys.stdin)
    comps = [component(p, sources) for p in sorted(pkgs, key=lambda x: x["name"].lower())]
    vendored = sum(1 for p in pkgs if p["name"] in sources)
    bom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "timestamp": now(),
            "tools": [{"vendor": "crosscut", "name": "sbomlib.py", "version": "draft"}],
            "component": {
                "type": a.component_type,
                "name": a.artifact,
                "version": a.releasever,
                "hashes": ([{"alg": "SHA-256", "content": a.artifact_sha}]
                           if a.artifact_sha else []),
            },
            "properties": [
                {"name": "crosscut:arch", "value": a.arch},
                {"name": "crosscut:releasever", "value": a.releasever},
                {"name": "crosscut:git.commit", "value": a.git},
                {"name": "crosscut:artifact.path", "value": a.artifact_path},
                {"name": "crosscut:sources.count", "value": str(len(sources))},
                {"name": "crosscut:sources.present", "value": str(vendored)},
            ],
        },
        "components": comps,
        # Fallback extension: the complete pinned-source set so verify can prove
        # every SOURCES.tsv sha256 is recorded regardless of image membership.
        "crosscut:sources": [
            {"id": k, "version": v["version"], "filename": v["filename"],
             "sha256": v["sha256"], "url": v["url"]}
            for k, v in sorted(sources.items())
        ],
    }
    json.dump(bom, sys.stdout, indent=2)
    sys.stdout.write("\n")


def cmd_verify(a):
    with open(a.sbom, encoding="utf-8") as fh:
        bom = json.load(fh)
    # SBOM-recorded package set: name -> version string.
    recorded = {c["name"]: c.get("version") for c in bom.get("components", [])}
    # Re-derived set from the artifact (stdin manifest).
    derived = {p["name"]: "%s-%s" % (p["version"], p["release"])
               for p in read_manifest(sys.stdin)}
    errs = []
    missing = sorted(set(derived) - set(recorded))
    extra = sorted(set(recorded) - set(derived))
    mism = sorted(n for n in set(derived) & set(recorded)
                  if derived[n] != recorded[n])
    for n in missing:
        errs.append("in artifact but not in SBOM: %s" % n)
    for n in extra:
        errs.append("in SBOM but not in artifact: %s" % n)
    for n in mism:
        errs.append("version drift %s: artifact=%s sbom=%s"
                    % (n, derived[n], recorded[n]))
    # Every SOURCES.tsv sha256 must be recorded in the SBOM.
    sources = read_sources(a.sources)
    recorded_shas = {s["sha256"] for s in bom.get("crosscut:sources", [])}
    for sid, s in sorted(sources.items()):
        if s["sha256"] not in recorded_shas:
            errs.append("SOURCES pin not recorded in SBOM: %s (%s)" % (sid, s["sha256"]))
    if errs:
        sys.stderr.write("verify-sbom: FAIL (%d)\n" % len(errs))
        for e in errs:
            sys.stderr.write("  - %s\n" % e)
        sys.exit(1)
    print("verify-sbom: OK  packages=%d  sources_pinned=%d" % (len(derived), len(sources)))


def cmd_provenance(a):
    prov = {
        "_type": "crosscut-provenance/draft",
        "artifact": a.artifact,
        "artifact_path": a.artifact_path,
        "artifact_sha256": a.artifact_sha,
        "git_commit": a.git,
        "releasever": a.releasever,
        "arch": a.arch,
        "builder_image_digest": a.builder_digest,
        "fedora_base": a.fedora_base,
        "sources_tsv_sha256": a.sources_sha,
        "build_timestamp": a.timestamp or now(),
    }
    json.dump(prov, sys.stdout, indent=2)
    sys.stdout.write("\n")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sbom")
    s.add_argument("--sources", required=True)
    s.add_argument("--artifact", required=True)
    s.add_argument("--artifact-path", default="")
    s.add_argument("--artifact-sha", default="")
    s.add_argument("--component-type", default="file")
    s.add_argument("--arch", default="")
    s.add_argument("--releasever", default="")
    s.add_argument("--git", default="")
    s.set_defaults(func=cmd_sbom)

    v = sub.add_parser("verify")
    v.add_argument("--sbom", required=True)
    v.add_argument("--sources", required=True)
    v.set_defaults(func=cmd_verify)

    p = sub.add_parser("provenance")
    p.add_argument("--sources", required=True)  # unused but kept for symmetry
    p.add_argument("--artifact", required=True)
    p.add_argument("--artifact-path", default="")
    p.add_argument("--artifact-sha", default="")
    p.add_argument("--git", default="")
    p.add_argument("--releasever", default="")
    p.add_argument("--arch", default="")
    p.add_argument("--builder-digest", default="")
    p.add_argument("--fedora-base", default="")
    p.add_argument("--sources-sha", default="")
    p.add_argument("--timestamp", default="")
    p.set_defaults(func=cmd_provenance)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()

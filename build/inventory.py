#!/usr/bin/env python3
"""Validate tools.tsv against the frozen schema (docs/inventory-schema.md) and
emit expected profile manifests + coverage gaps. TB.0 / `make inventory`.

Pure text validation: no builds, no network. Provider verification against the
pinned Fedora target (`dnf repoquery`) is TB.2, not here. `pkg`/`fedora` mean
*planned* delivery, so every installed entry is reported as unverified until a
candidate records evidence [SPEC §4].

Usage: inventory.py [tools.tsv] [--out out/inventory]
Exit 0 only when there are no hard errors.
"""
import re
import sys
from pathlib import Path

COLUMNS = ["id", "tool", "summary", "upstream", "source_refs", "category",
           "sets", "architectures", "status", "rpm", "note", "tier",
           "maintainer", "offline", "privileges", "test_id"]
CATEGORIES = {"recon", "vuln", "web", "passwords", "wireless", "exploit",
              "c2", "sniff-spoof", "post-exploit", "forensics", "reversing",
              "crypto-stego", "reporting", "hardware", "cloud", "privacy",
              "malware"}
STATUS = {"fedora", "pkg", "equiv", "fetch", "skip", "todo"}
TIERS = {"core", "supported", "community", "experimental", "retired"}
OFFLINE = {"yes", "no", "optional"}
PRIV = {"user", "netadmin", "root", "special"}
ARCHES = {"x86_64", "aarch64"}
SETS = {"top", "default"}
SOURCES = {"kali", "parrot", "pd", "sans-slingshot", "sans-sift",
           "sans-remnux", "fsl", "req"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")      # also the safe test_id shape
SREF_RE = re.compile(r"^([a-z0-9-]+):([^:\s]+):([^:\s]+)$")


def load(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f]
    if not lines:
        return None, ["empty file"]
    header = lines[0].split("\t")
    if header != COLUMNS:
        return None, [f"header mismatch: want {COLUMNS}, got {header}"]
    errs = []
    for n, ln in enumerate(lines[1:], start=2):
        if ln == "":
            continue
        cells = ln.split("\t")
        if len(cells) != len(COLUMNS):
            errs.append(f"row {n}: {len(cells)} fields, want {len(COLUMNS)}")
            continue
        rows.append(dict(zip(COLUMNS, cells)))
    return rows, errs


def validate(rows, checks_dir):
    errs, dups, unknown_tests, bad_sources, unverified, unresolved = [], [], [], [], [], []
    seen, prev = set(), None
    for r in rows:
        rid = r["id"]
        tag = f"row '{rid}'"
        if not ID_RE.match(rid):
            errs.append(f"{tag}: bad id (want ^[a-z0-9][a-z0-9-]*$)")
        if rid in seen:
            dups.append(rid)
        seen.add(rid)
        if prev is not None and rid < prev:
            errs.append(f"{tag}: not sorted (follows '{prev}')")
        prev = rid

        for col, ok in [("category", r["category"] in CATEGORIES),
                        ("status", r["status"] in STATUS),
                        ("tier", r["tier"] in TIERS),
                        ("offline", r["offline"] in OFFLINE),
                        ("privileges", r["privileges"] in PRIV)]:
            if not ok:
                errs.append(f"{tag}: invalid {col}={r[col]!r}")
        for req in ("tool", "summary", "upstream"):
            if not r[req].strip():
                errs.append(f"{tag}: empty {req}")

        sets = [s for s in r["sets"].split(",") if s]
        if any(s not in SETS for s in sets):
            errs.append(f"{tag}: invalid sets={r['sets']!r}")
        if "top" in sets and "default" not in sets:
            errs.append(f"{tag}: in 'top' but not 'default'")
        arches = [a for a in r["architectures"].split(",") if a]
        if not arches or any(a not in ARCHES for a in arches):
            errs.append(f"{tag}: invalid architectures={r['architectures']!r}")

        st = r["status"]
        if st in ("fedora", "pkg") and not r["rpm"].strip():
            errs.append(f"{tag}: status={st} needs rpm")
        if st == "equiv" and not (r["rpm"].strip() and r["note"].strip()):
            errs.append(f"{tag}: equiv needs rpm (substitute) and note")
        if st in ("fetch", "skip") and not r["note"].strip():
            errs.append(f"{tag}: status={st} needs note")
        if st == "todo":
            unresolved.append(rid)              # drafting-only; fatal under --release
        if st in ("fedora", "pkg"):
            unverified.append(rid)              # planned, not proven [SPEC §4]

        if r["tier"] in ("core", "supported") and not r["maintainer"].strip():
            errs.append(f"{tag}: tier={r['tier']} needs a named maintainer")

        refs = r["source_refs"].split()
        if not refs:
            bad_sources.append(f"{rid}: no source_refs")
        for ref in refs:
            m = SREF_RE.match(ref)
            if not m:
                bad_sources.append(f"{rid}: malformed source_ref {ref!r}")
            elif m.group(1) not in SOURCES:
                bad_sources.append(f"{rid}: unknown source {m.group(1)!r}")

        tid = r["test_id"]
        if tid != "none":
            if not ID_RE.match(tid):           # reject shell/exec as selector
                errs.append(f"{tag}: unsafe test_id {tid!r}")
            elif not (checks_dir / f"{tid}.sh").exists():
                unknown_tests.append(f"{rid}: {tid}")

    return errs, dups, unknown_tests, bad_sources, unverified, unresolved


def manifests(rows):
    """Eligible providers only (fedora/pkg/equiv) enter package lists."""
    def rpms(pred):
        return sorted({r["rpm"] for r in rows
                       if r["status"] in ("fedora", "pkg", "equiv")
                       and r["rpm"].strip() and pred(r)})
    sets_of = lambda r: {s for s in r["sets"].split(",") if s}
    return {
        "top": rpms(lambda r: "top" in sets_of(r)),
        "default": rpms(lambda r: "default" in sets_of(r)),
        "all": rpms(lambda r: True),
    }


def main(argv):
    tsv = Path(argv[1]) if len(argv) > 1 and not argv[1].startswith("-") else Path("tools.tsv")
    out = Path("out/inventory")
    if "--out" in argv:
        out = Path(argv[argv.index("--out") + 1])
    release = "--release" in argv
    root = Path(__file__).resolve().parent.parent
    checks = root / "tests" / "checks"

    rows, load_errs = load(tsv)
    if rows is None:
        print("\n".join(f"ERROR: {e}" for e in load_errs))
        return 2
    errs, dups, unk_tests, bad_src, unverified, unresolved = validate(rows, checks)
    errs = load_errs + errs

    print(f"inventory: {len(rows)} rows from {tsv}")
    for label, items in [("duplicate ids", dups),
                         ("unknown test ids (no tests/checks/<id>.sh)", unk_tests),
                         ("missing/unknown sources", bad_src)]:
        print(f"\n== {label}: {len(items)} ==")
        for i in items:
            print(f"  - {i}")
    print(f"\n== planned-but-unverified providers (fedora/pkg; need a candidate): {len(unverified)} ==")
    print("  " + (", ".join(unverified) if unverified else "(none)"))
    print(f"\n== unresolved delivery (status=todo; drafting only{', FATAL under --release' if release else ''}): {len(unresolved)} ==")
    print("  " + (", ".join(unresolved[:40]) + (" ..." if len(unresolved) > 40 else "") if unresolved else "(none)"))

    man = manifests(rows)
    out.mkdir(parents=True, exist_ok=True)
    for name, pkgs in man.items():
        (out / f"{name}.manifest").write_text("\n".join(pkgs) + ("\n" if pkgs else ""))
    print(f"\n== expected manifests (eligible providers) -> {out} ==")
    for name, pkgs in man.items():
        print(f"  {name}: {len(pkgs)} packages")

    gaps = [f"{r['id']} ({r['status']}): {r['note'] or r['tier']}"
            for r in rows if r["status"] in ("skip", "fetch", "todo")]
    (out / "gaps.txt").write_text("\n".join(gaps) + ("\n" if gaps else ""))
    print(f"  gaps (skip/fetch/todo): {len(gaps)} -> {out}/gaps.txt")

    hard = errs + ([f"duplicate id: {d}" for d in dups]
                   + [f"unknown test: {t}" for t in unk_tests]
                   + [f"source: {s}" for s in bad_src]
                   + ([f"unresolved todo (release): {r}" for r in unresolved] if release else []))
    print(f"\n== hard errors: {len(hard)} ==")
    for e in hard:
        print(f"  ERROR: {e}")
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

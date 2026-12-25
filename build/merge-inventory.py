#!/usr/bin/env python3
"""Merge per-source raw catalogs (out/inventory/raw/<source>.tsv) into the
canonical tools.tsv. TB.1 consolidation step.

Each raw file is 5-col TSV (no header): tool, category, upstream, summary, entry.
The filename stem is the source name (must be in the frozen source registry).
Revisions come from out/inventory/raw/REVISIONS.tsv (source<TAB>revision), or `-`.

Dedup is by stable id (slug of tool name): the SAME tool from several sources
becomes ONE row whose source_refs lists every mapping [SPEC §4 "retain all
mappings"]. Category conflicts are resolved deterministically (majority, then a
fixed source priority) and every conflict is logged for TB.3 review.

TB.1 is MAPPING only — delivery/tier/tests are later tasks, so merged rows
default to status=todo/tier=community, EXCEPT rows a Fedora Security Lab entry
provides, which get status=fedora + rpm (planned; TB.2 verifies via repoquery).

Usage: merge-inventory.py [--raw out/inventory/raw] [--out tools.tsv]
"""
import re
import sys
from collections import Counter
from pathlib import Path

SOURCES = {"kali", "parrot", "pd", "sans-slingshot", "sans-sift",
           "sans-remnux", "fsl", "req"}
CATEGORIES = {"recon", "vuln", "web", "passwords", "wireless", "exploit",
              "c2", "sniff-spoof", "post-exploit", "forensics", "reversing",
              "crypto-stego", "reporting", "hardware", "cloud", "privacy",
              "malware"}
# Category tie-break when sources disagree and there is no majority. Kali/Parrot
# and the purpose-specific SANS distros have real security taxonomies; FSL is a
# loose Fedora comps grouping, so it ranks LAST for category (it still wins for
# provider/delivery via status=fedora). All conflicts are logged for TB.3 review.
CAT_PRIORITY = ["req", "kali", "parrot", "sans-remnux", "sans-sift",
                "sans-slingshot", "pd", "fsl"]
COLUMNS = ["id", "tool", "summary", "upstream", "source_refs", "category",
           "sets", "architectures", "status", "rpm", "note", "tier",
           "maintainer", "offline", "privileges", "test_id"]


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return s or "x"


def clean(s):
    return s.replace("\t", " ").strip()


def best_upstream(a, b):
    # prefer a real URL; prefer github/official over blank
    for x in (a, b):
        pass
    cand = [x for x in (a, b) if x.startswith("http")]
    if not cand:
        return a or b
    gh = [x for x in cand if "github.com" in x]
    return (gh or cand)[0]


def main(argv):
    raw = Path(argv[argv.index("--raw") + 1]) if "--raw" in argv else Path("inventory/raw")
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else Path("tools.tsv")

    revs = {}
    rf = raw / "REVISIONS.tsv"
    if rf.exists():
        for ln in rf.read_text().splitlines():
            if "\t" in ln:
                s, r = ln.split("\t", 1)
                revs[s.strip()] = r.strip() or "-"

    rows = {}          # id -> merged record
    cat_votes = {}     # id -> [(source, category), ...]
    collisions = []    # same id, different display names — merged (informational)
    skipped = []

    for f in sorted(raw.glob("*.tsv")):
        if f.name == "REVISIONS.tsv":
            continue
        source = f.stem
        if source not in SOURCES:
            skipped.append(f"{f.name}: unknown source '{source}'")
            continue
        rev = revs.get(source, "-")
        for n, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not ln.strip():
                continue
            parts = ln.split("\t")
            if len(parts) < 5:
                skipped.append(f"{f.name}:{n}: <5 cols")
                continue
            tool, category, upstream, summary, entry = (clean(p) for p in parts[:5])
            category = category.lower()
            if category not in CATEGORIES:
                skipped.append(f"{f.name}:{n}: bad category '{category}' ({tool})")
                continue
            rid = slug(tool)
            sref = f"{source}:{rev}:{slug(entry) or 'all'}"
            if rid not in rows:
                rows[rid] = {"id": rid, "tool": tool, "summary": summary,
                             "upstream": upstream, "source_refs": [sref],
                             "category": category, "fsl_rpm": tool if source == "fsl" else ""}
                cat_votes[rid] = [(source, category)]
            else:
                r = rows[rid]
                if r["tool"] != tool and slug(r["tool"]) == rid:
                    collisions.append(f"{rid}: '{r['tool']}' vs '{tool}' ({source})")
                if sref not in r["source_refs"]:
                    r["source_refs"].append(sref)
                if len(summary) > len(r["summary"]):
                    r["summary"] = summary
                r["upstream"] = best_upstream(r["upstream"], upstream)
                if source == "fsl" and not r["fsl_rpm"]:
                    r["fsl_rpm"] = tool
                cat_votes[rid].append((source, category))

    # Collapse duplicate ids into one row, remapping overlay keys so decisions
    # follow. Two sources of dups: (1) separator/case variants (7-zip vs 7zip),
    # same alnum-only key; (2) explicit same-tool aliases in inventory/aliases.tsv
    # (thc-hydra->hydra etc.). Distinct tools sharing a package are NOT listed.
    merged_dups = []
    idremap = {}

    def merge_into(other, keep):
        if other == keep or other not in rows or keep not in rows:
            return
        r = rows.pop(other); k = rows[keep]
        for s in r["source_refs"]:
            if s not in k["source_refs"]:
                k["source_refs"].append(s)
        if len(r["summary"]) > len(k["summary"]):
            k["summary"] = r["summary"]
        k["upstream"] = best_upstream(k["upstream"], r["upstream"])
        if r["fsl_rpm"] and not k["fsl_rpm"]:
            k["fsl_rpm"] = r["fsl_rpm"]
        cat_votes[keep] += cat_votes.pop(other)
        idremap[other] = keep
        merged_dups.append(f"{other} -> {keep}")

    canon = {}
    for rid in list(rows):
        canon.setdefault(re.sub(r"[^a-z0-9]", "", rid), []).append(rid)
    for key, ids in canon.items():
        if len(ids) > 1:
            keep = key if key in ids else min(ids, key=len)
            for other in ids:
                merge_into(other, keep)

    af = raw.parent / "aliases.tsv"
    if af.exists():
        for ln in af.read_text().splitlines():
            if ln.strip() and not ln.startswith("#") and "\t" in ln:
                other, keep = (x.strip() for x in ln.split("\t", 1))
                merge_into(idremap.get(other, other), idremap.get(keep, keep))

    # resolve categories
    cat_conflicts = []
    for rid, votes in cat_votes.items():
        cats = [c for _, c in votes]
        if len(set(cats)) > 1:
            tally = Counter(cats)
            top = tally.most_common()
            if len(top) > 1 and top[0][1] == top[1][1]:   # tie -> priority
                by_src = {s: c for s, c in votes}
                chosen = next((by_src[s] for s in CAT_PRIORITY if s in by_src), cats[0])
            else:
                chosen = top[0][0]
            cat_conflicts.append(f"{rid}: {dict(tally)} -> {chosen}")
            rows[rid]["category"] = chosen

    # Overlays keep tools.tsv reproducible = raw + evidence + decisions.
    # providers.tsv (TB.2): id<TAB>rpm  — a verified Fedora provider -> status=fedora.
    # decisions.tsv (TB.3): id then any of status,rpm,note,tier,maintainer,sets,
    #   offline,privileges,test_id as col=value pairs; blanks leave the default.
    providers = {}      # id -> (rpm, arches)
    pf = raw.parent / "providers.tsv"
    if pf.exists():
        for ln in pf.read_text().splitlines():
            if not ln.strip() or ln.startswith("#"):
                continue
            c = ln.split("\t")
            if len(c) >= 2:
                providers[c[0].strip()] = (c[1].strip(),
                                           c[2].strip() if len(c) > 2 else "")
    # Decision overlays: inventory/decisions.tsv plus every inventory/decisions.d/*.tsv
    # (agent-written slices). decisions.tsv wins last (it holds the curated L3 calls).
    decisions = {}
    dfiles = sorted((raw.parent / "decisions.d").glob("*.tsv")) if (raw.parent / "decisions.d").is_dir() else []
    dfiles += [raw.parent / "decisions.tsv"]
    for df in dfiles:
        if not df.exists():
            continue
        for ln in df.read_text().splitlines():
            if not ln.strip() or ln.startswith("#"):
                continue
            cols = ln.split("\t")
            decisions.setdefault(cols[0].strip(), {}).update(
                dict(c.split("=", 1) for c in cols[1:] if "=" in c))

    for dropped, keep in idremap.items():   # overlays for a collapsed id follow it
        if dropped in providers and keep not in providers:
            providers[keep] = providers.pop(dropped)
        if dropped in decisions:
            merged = decisions.pop(dropped)
            merged.update(decisions.get(keep, {}))   # keep's own wins
            decisions[keep] = merged

    def fields(r):
        rid = r["id"]
        f = {"id": rid, "tool": r["tool"], "summary": r["summary"] or r["tool"],
             "upstream": r["upstream"] or "-",
             "source_refs": " ".join(sorted(set(r["source_refs"]))),
             "category": r["category"], "sets": "", "architectures": "x86_64,aarch64",
             "status": "todo", "rpm": "", "note": "", "tier": "community",
             "maintainer": "", "offline": "optional", "privileges": "user",
             "test_id": "none"}
        if r["fsl_rpm"]:                       # FSL source = known Fedora pkg
            f["status"], f["rpm"] = "fedora", r["fsl_rpm"]
        if rid in providers:                   # TB.2 repoquery evidence
            prpm, parch = providers[rid]
            f["status"], f["rpm"] = "fedora", prpm
            if parch:
                f["architectures"] = parch
        f.update({k: v for k, v in decisions.get(rid, {}).items() if k in f})
        # A pkg we build from source is named after the tool by default; the real
        # spec name is finalized at packaging (TD). Gives the required rpm [SPEC §4].
        if f["status"] == "pkg" and not f["rpm"]:
            f["rpm"] = rid
        # Usable-first default: Fedora-available tools (fedora/equiv) join `default`;
        # non-core `pkg` tools stay installable/opt-in (no base-image membership);
        # core `pkg` flagships get top,default from the tiers overlay. fetch/skip none.
        if f["status"] in ("fedora", "equiv") and not f["sets"]:
            f["sets"] = "default"
        return f

    lines = ["\t".join(COLUMNS)] + \
        ["\t".join(fields(rows[i])[c] for c in COLUMNS) for i in sorted(rows)]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    rep = Path("out/inventory/merge-report.txt")
    rep.parent.mkdir(parents=True, exist_ok=True)
    rep.write_text(
        f"merged {len(rows)} unique tools from {len(list(raw.glob('*.tsv')))-1} sources\n\n"
        f"== category conflicts ({len(cat_conflicts)}) ==\n" + "\n".join(cat_conflicts) +
        f"\n\n== collapsed id variants (7-zip->7zip etc.) ({len(merged_dups)}) ==\n" + "\n".join(merged_dups) +
        f"\n\n== slug collisions (different names, same id) ({len(collisions)}) ==\n" + "\n".join(collisions) +
        f"\n\n== skipped raw lines ({len(skipped)}) ==\n" + "\n".join(skipped) + "\n")

    print(f"merged {len(rows)} unique tools -> {out}")
    print(f"  category conflicts: {len(cat_conflicts)}  slug collisions: {len(collisions)}  skipped: {len(skipped)}")
    print(f"  revisions: {revs or '(none pinned — REVISIONS.tsv missing)'}")
    print(f"  report: {rep}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""Validate a phextura conversion of research.phext.

Checks (see MAPPING.md): scroll-for-scroll content accounting against
the source, L1 reference resolution, L2 address resolution through the
Collection 6 object table, warrant-edge target resolution, object-table
consistency, and the edition checksum (LAYER2 section 1.3).

Usage: python3 validate.py [--corpus research.phextura]
                           [--source ../research.phext]
                           [--report work/conversion-report.json]
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace" / "phext"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_phext import parse  # noqa: E402
import convert as C  # noqa: E402

HERE = Path(__file__).resolve().parent
FULL = re.compile(r"\b\d+\.\d+\.\d+/\d+\.\d+\.\d+/\d+\.\d+\.\d+\b")
PX2 = re.compile(r"px2:[^\s)\]]+")
HEADER = re.compile(r"^(@|key:|warrant:|tracker-class:)")

def strip_header(text):
    lines = text.splitlines()
    i = 0
    while i < len(lines) and HEADER.match(lines[i]):
        i += 1
    return "\n".join(lines[i:])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=str(HERE / "research.phextura"))
    ap.add_argument("--source", default=str(HERE.parent / "research.phext"))
    ap.add_argument("--report", default=str(HERE / "work" / "conversion-report.json"))
    a = ap.parse_args()

    tgt = {C.coord_tuple(c): t for c, t in parse(a.corpus)}
    src = {C.coord_tuple(c): t for c, t in parse(a.source)}
    report = json.loads(Path(a.report).read_text())
    out = {}

    from collections import Counter
    out["scrolls_total"] = len(tgt)
    out["scrolls_by_collection"] = dict(Counter(c[3] for c in tgt))

    # ---- content accounting
    accounted, char_delta, bad = 0, 0, []
    for c, stext in src.items():
        t = tgt.get(c)
        if t is None:
            bad.append((C.coord_str(c), "missing"))
            continue
        stripped = strip_header(t)
        accounted += 1
        char_delta += len(stripped) - len(stext.rstrip())
        a_, b_, _ = C.x_of(c)
        if not (a_ == 1 and b_ == 4):  # contraction check (not for §4 lists)
            contracted = FULL.sub(
                lambda m: m.group(0).split("/")[-1], stripped)
            if contracted != stext.rstrip():
                bad.append((C.coord_str(c), "contraction mismatch"))
    out["content_accounted"] = accounted
    out["content_bad"] = bad[:10]
    out["char_delta"] = char_delta
    out["expected_char_delta"] = 12 * report["rewrites"]
    out["char_accounting_ok"] = (char_delta == out["expected_char_delta"]
                                 and accounted == len(src))

    # ---- L1 references (Collection 5 supplements excluded: they are
    # data, not prose — the registry JSON quotes coordinates as data and
    # the conversion record quotes a Singular task coordinate, which is
    # a different scheme's string; cf. DESIGN section 3 opacity rule)
    refs, dangling = 0, []
    for c, t in tgt.items():
        if c[3] == 5:
            continue
        for m in FULL.finditer(t):
            refs += 1
            if C.coord_tuple(m.group(0)) not in tgt:
                dangling.append((C.coord_str(c), m.group(0)))
    out["l1_refs"] = refs
    out["l1_dangling"] = dangling[:20]
    out["l1_dangling_count"] = len(dangling)

    # ---- object table + L2 resolution
    index_text = tgt[(1, 1, 1, 6, 1, 1, 1, 1, 4)]
    table = {}
    for m in re.finditer(r"(?m)^(\w+):([\w-]+) -> (\S+)$", index_text):
        table[(m.group(1), m.group(2))] = C.coord_tuple(m.group(3))
    key_lines = Counter()
    for c, t in tgt.items():
        for m in re.finditer(r"(?m)^key: (\w+):([\w-]+)$", t):
            key_lines[(m.group(1), m.group(2))] += 1
    out["object_table_entries"] = len(table)
    out["key_lines"] = sum(key_lines.values())
    out["key_dupes"] = [k for k, v in key_lines.items() if v != 1]
    out["table_matches_keys"] = (set(table) == set(key_lines))

    l2refs, l2fail = 0, []
    for c, t in tgt.items():
        if c[3] == 5:
            continue
        for m in PX2.finditer(t):
            addr = m.group(0).rstrip(".,;")
            l2refs += 1
            ok = False
            mm = re.match(r"px2:corpus:research#(\w+):([\w-]+)$", addr)
            if mm and (mm.group(1), mm.group(2)) in table:
                target = table[(mm.group(1), mm.group(2))]
                ok = target in tgt and f"key: {mm.group(1)}:{mm.group(2)}" in tgt[target]
            if not ok:
                l2fail.append((C.coord_str(c), addr))
    out["l2_refs"] = l2refs
    out["l2_failed"] = l2fail[:20]
    out["l2_failed_count"] = len(l2fail)

    # ---- warrant edges
    edges, ebad = Counter(), []
    for c, t in tgt.items():
        if c[3] != 1:
            continue
        for m in re.finditer(r"(?m)^warrant: (\S+) (.+)$", t):
            kind, rest = m.group(1), m.group(2)
            edges[kind] += 1
            for tok in rest.split():
                if FULL.fullmatch(tok) and C.coord_tuple(tok) not in tgt:
                    ebad.append((C.coord_str(c), tok))
                elif tok.startswith("px2:"):
                    mm = re.match(r"px2:corpus:research#(\w+):([\w-]+)$", tok)
                    if not mm or (mm.group(1), mm.group(2)) not in table:
                        ebad.append((C.coord_str(c), tok))
    out["warrant_edges"] = dict(edges)
    out["warrant_bad_targets"] = ebad[:10]

    # ---- edition checksum
    man = tgt[(1, 1, 1, 6, 1, 1, 1, 1, 3)]
    declared = re.search(r"corpus-checksum: xxh3-128:([0-9a-f]+)", man).group(1)
    out["checksum_declared"] = declared
    out["checksum_recomputed"] = C.edition_checksum(tgt)
    out["checksum_ok"] = declared == out["checksum_recomputed"]

    print(json.dumps(out, indent=1))
    return 0 if (out["char_accounting_ok"] and not dangling and not l2fail
                 and not ebad and out["checksum_ok"]
                 and out["table_matches_keys"]) else 1

if __name__ == "__main__":
    sys.exit(main())

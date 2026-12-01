#!/usr/bin/env python3
"""Convert research.phext (R&D tracker) into phextura form.

Repeatable converter, not a one-off: re-running on the same source +
registry produces byte-identical output. See MAPPING.md for the design.

Usage:
  python3 convert.py [--source PATH] [--registry PATH] [--out PATH]
                     [--report PATH] [--name corpus:research]

Defaults convert the live tracker snapshot into research.phextura
alongside this script. The live tracker is only ever READ.
"""
import argparse, hashlib, json, re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace" / "phext"))
from parse_phext import parse  # noqa: E402

HERE = Path(__file__).resolve().parent
DELIM = [0x01, 0x1F, 0x1E, 0x1D, 0x1C, 0x1A, 0x19, 0x18, 0x17]
ROOT = (1, 1, 1)

def coord_str(c):
    return f"{c[0]}.{c[1]}.{c[2]}/{c[3]}.{c[4]}.{c[5]}/{c[6]}.{c[7]}.{c[8]}"

def coord_tuple(s):
    return tuple(int(x) for part in s.split("/") for x in part.split("."))

def x_of(c):
    return (c[6], c[7], c[8])

def slugify(text, cap=64):
    s = text.lower().replace("&", " and ").replace("'", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if len(s) > cap:
        s = s[:cap].rsplit("-", 1)[0]
    return s or "untitled"

def title_of(text):
    for line in text.strip().splitlines():
        line = line.strip().lstrip("#").strip()
        if line:
            return line
    return "(empty)"

# ---------------------------------------------------------------- classify
def classify(c, text):
    """Return (tracker_class, role_line, key_kind or None, slug_hint or None)."""
    a, b, s = x_of(c)
    t = title_of(text)
    if a == 1 and b == 1:
        kinds = {1: ("charter", "@charter", "section", "charter"),
                 2: ("narrative", "@narrative", "section", "narrative"),
                 3: ("source-index", "@index", "section", "source-index"),
                 4: ("oracle-ledger", "@ledger", "section", "oracle-ledger"),
                 5: ("concept-map", "@index", "section", "concept-map"),
                 6: ("detection-list", "@ledger", "section", "detection-list")}
        return kinds[s]
    if a == 1 and b == 2:
        name = t.split(":", 1)[1].strip() if ":" in t else t
        return ("concept", "@definition", "concept", slugify(name))
    if a == 1 and b == 3:
        if s in (1, 46):
            return ("foundation-layer" if s == 1 else "defined-words-register",
                    "@index", "section",
                    "foundations-layer" if s == 1 else "defined-words-register")
        if t.startswith("Foundation:"):
            return ("foundation", "@definition", "foundation",
                    slugify(t.split(":", 1)[1].strip()))
        if t.startswith("Defined word:"):
            w = re.split(r"\s+\(|\s+—", t.split(":", 1)[1].strip())[0]
            return ("defined-word", "@definition", "word", slugify(w))
        return ("foundation-other", "@definition", "foundation", slugify(t))
    if a == 1 and b == 4:
        slugs = {1: "registry-framing", 2: "registry-true", 3: "registry-false",
                 4: "registry-unknown", 5: "registry-fiction", 6: "registry-transitions"}
        return ("registry", "@registry", "section", slugs[s])
    if a == 1 and b == 5:
        slugs = {1: "area-map", 2: "area-state-machines", 3: "area-statements",
                 4: "area-reference", 5: "area-path", 6: "area-researchers",
                 7: "oracle-build-1", 8: "oracle-build-2"}
        role = "@area" if s <= 6 else "@prose"
        return ("area", role, "section", slugs[s])
    # chapters 2..19
    if b == 1:
        cls = "chapter-record"
        if (a >= 10 and s == 6) or (a in (12, 13, 14) and s == 3):
            cls = "author-check"
        return (cls, "@delta", "section" if s == 1 else None,
                f"chapter-{a}" if s == 1 else None)
    if b == 2 and s == 1:
        return ("synthesis", "@prose +synthesis", None, None)
    if b == 2 and s == 2:
        return ("questions", "@question", None, None)
    if b == 3:
        return ("standoff", "@standoff", None, None)
    return ("chapter-other", "@prose", None, None)

# ---------------------------------------------------------------- warrants
SHORT = re.compile(r"(?<![\d.])(\d{1,2})\.(\d)\.(\d{1,3})(?![\d.])")
ARXIV = re.compile(r"arXiv:(\d{4}\.\d{4,5})")

def warrant_edges(entry, coord, chapter_lead, bib_by_arxiv):
    """Map one MVO registry entry to phextura warrant edge lines (P11)."""
    if entry is None:
        return []
    basis, ev = entry["basis"], str(entry.get("evidence", ""))
    if basis == "stipulation":
        return ["warrant: stipulation asserted-by tracker basis mvo:stipulation"]
    if basis == "verified":
        targets = []
        for m in SHORT.finditer(ev):
            t = (1, 1, 1, 1, 1, 1, int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if t not in targets:
                targets.append(t)
        if not targets:
            targets = [(1, 1, 1, 1, 1, 1, 1, 1, 3)]
        tgt = " ".join(coord_str(t) for t in targets[:4])
        return [f"warrant: citation {tgt} asserted-by emise basis mvo:verified"]
    if basis == "attributed":
        m = ARXIV.search(ev)
        if m and m.group(1) in bib_by_arxiv:
            return [f"warrant: citation px2:corpus:research#bibentry:{bib_by_arxiv[m.group(1)]}"
                    " asserted-by emise basis mvo:attributed"]
        tgt = chapter_lead or (1, 1, 1, 1, 1, 1, 1, 1, 3)
        return [f"warrant: citation {coord_str(tgt)} asserted-by emise basis mvo:attributed"]
    if basis == "synthesis":
        tgt = chapter_lead or (1, 1, 1, 1, 1, 1, 1, 1, 2)
        return [f"warrant: citation {coord_str(tgt)} asserted-by emise basis mvo:synthesis"]
    if basis == "estimate":
        return ["warrant: measurement 1.1.1/1.1.1/1.1.4 1.1.1/1.1.1/1.1.1"
                " asserted-by emise basis mvo:estimate"]
    if basis == "open":
        return []  # no P11 kind; standing lives in the supplement + policy view
    if basis == "refuted":
        return [f"warrant: refutation {coord_str(chapter_lead)} asserted-by emise basis mvo:refuted"] if chapter_lead else []
    if basis == "construction":
        return ["warrant: fiction-device asserted-by emise basis mvo:construction"]
    return []

# ---------------------------------------------------------------- rewriting
def rewrite_refs(text, valid_x):
    """Expand short X refs (1.2.124) to full coordinates; count expansions."""
    n = 0
    def repl(m):
        nonlocal n
        key = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if key in valid_x:
            n += 1
            return f"1.1.1/1.1.1/{m.group(1)}.{m.group(2)}.{m.group(3)}"
        return m.group(0)
    out = SHORT.sub(repl, text)
    return out, n

# ---------------------------------------------------------------- implode
def implode(scrolls):
    coords = sorted(scrolls)
    cur = [1] * 9
    parts = []
    first = True
    for c in coords:
        text = scrolls[c].rstrip() + "\n"
        if first:
            parts.append(text)
            first = False
        else:
            i = next(k for k in range(9) if c[k] != cur[k])
            for lvl in range(i, 9):
                base = cur[lvl] if lvl == i else 1
                parts.append(bytes([DELIM[lvl]]) * (c[lvl] - base))
            parts.append(text)
        cur = list(c)
    return b"".join(p.encode("utf-8") if isinstance(p, str) else p for p in parts)

def edition_checksum(scrolls):
    """xxh3-128 over the corpus with the manifest checksum line excluded."""
    import xxhash
    stripped = dict(scrolls)
    man = (1, 1, 1, 6, 1, 1, 1, 1, 3)
    stripped[man] = "\n".join(
        ln for ln in scrolls[man].splitlines()
        if not ln.startswith("corpus-checksum:"))
    return xxhash.xxh3_128_hexdigest(implode(stripped))

# ---------------------------------------------------------------- main
def convert(source_path, registry_path, out_path, report_path):
    t0 = time.time()
    src_bytes = Path(source_path).read_bytes()
    src_sha = hashlib.sha256(src_bytes).hexdigest()
    src = {coord_tuple(c): t for c, t in parse(str(source_path))}
    registry = {e["coordinate"]: e for e in
                json.loads(Path(registry_path).read_text())["entries"]}
    valid_x = {x_of(c) for c in src}

    # ---- pass 1: classify + mint keys (collision-safe, coordinate order)
    info = {}
    used = {}
    for c in sorted(src):
        cls, role, kind, hint = classify(c, src[c])
        key = None
        if kind:
            slug = hint
            base, k = slug, 2
            while (kind, slug) in used:
                slug = f"{base}-{k}"; k += 1
            used[(kind, slug)] = c
            key = (kind, slug)
        info[c] = dict(cls=cls, role=role, key=key)

    # ---- questions: find each Q's defining scroll (contained objects)
    qdef = {}
    for c in sorted(src):
        a, b, s = x_of(c)
        if a < 2:
            continue
        hits = [(m.start(), int(m.group(1))) for m in
                re.finditer(r"(?m)^Q(\d{1,2})(?:\.\s| — )", src[c])]
        hits += [(m.start(), int(m.group(1))) for m in
                 re.finditer(r"Open question added: Q(\d{1,2})\s+—", src[c])]
        for _, q in sorted(hits):
            if q not in qdef:
                qdef[q] = c
    for q, c in sorted(qdef.items()):
        info[c].setdefault("contained", []).append(("question", f"q{q}"))
        used[("question", f"q{q}")] = c

    # ---- bibliography (Collection 2), generated from chapter lead scrolls
    bib = []
    bib_by_arxiv = {}
    chapters = sorted({x_of(c)[0] for c in src if x_of(c)[0] >= 2})
    for i, ch in enumerate(chapters):
        lead = (1, 1, 1, 1, 1, ch, 1, 1)
        text = src.get((1, 1, 1, 1, 1, 1, ch, 1, 1), "")
        t = title_of(text)
        m = ARXIV.search(text) or ARXIV.search(src.get((1, 1, 1, 1, 1, 1, ch, 1, 2), ""))
        arxiv = m.group(1) if m else None
        kind = "paper" if t.startswith("Paper") else "study"
        num = re.search(r"(Paper \d+|Study S\d+)", t)
        label = num.group(1) if num else f"Chapter {ch}"
        slug = f"arxiv-{arxiv.replace('.', '-')}" if arxiv else slugify(label)
        if arxiv:
            bib_by_arxiv[arxiv] = slug
        coord = (1, 1, 1, 2, 1, 1, 1, 1, i + 1)
        body = (f"kind: {kind}\nlabel: {label}\nchapter: {coord_str((1, 1, 1, 1, 1, 1, ch, 1, 1))}\n"
                + (f"arxiv: {arxiv}\n" if arxiv else "")
                + f"title: {t}\ntext: {label} — {t} (tracker Chapter {ch}; "
                  f"full source record at {coord_str((1, 1, 1, 1, 1, 1, ch, 1, 1))})")
        bib.append((coord, slug, body))
        used[("bibentry", slug)] = coord

    # ---- pass 2: body scrolls with headers, edges, rewritten refs
    out = {}
    report = dict(source=str(source_path), source_sha256=src_sha,
                  per_scroll={}, edges={}, rewrites=0)
    for c in sorted(src):
        inf = info[c]
        a, b, s = x_of(c)
        lead = (1, 1, 1, 1, 1, 1, a, 1, 1) if a >= 2 else None
        edges = warrant_edges(registry.get(coord_str(c)), c, lead, bib_by_arxiv)
        for e in edges:
            k = e.split()[1]
            report["edges"][k] = report["edges"].get(k, 0) + 1
        header = [inf["role"]]
        if inf["key"]:
            header.append(f"key: {inf['key'][0]}:{inf['key'][1]}")
        for kind, slug in inf.get("contained", []):
            header.append(f"key: {kind}:{slug}")
        header += edges
        header.append(f"tracker-class: {inf['cls']}")
        body, n = rewrite_refs(src[c].rstrip(), valid_x)
        report["rewrites"] += n
        out[c] = "\n".join(header) + "\n" + body
        report["per_scroll"][coord_str(c)] = dict(
            cls=inf["cls"], src_chars=len(src[c]), rewrites=n,
            key=f"{inf['key'][0]}:{inf['key'][1]}" if inf["key"] else None)

    # ---- derived collections
    for coord, slug, body in bib:
        out[coord] = f"key: bibentry:{slug}\ntracker-class: bibentry\n{body}"
    out[(1, 1, 1, 3, 1, 1, 1, 1, 1)] = (
        "media: none declared\nThe tracker corpus carries no media: the "
        "works it takes in are cited, not embedded. This scroll exists so "
        "Collection 3 is a declared, traversable division rather than a "
        "gap (a skipped collection materializes as a phantom empty scroll "
        "under dead-reckoning parsing).\ntracker-class: media-none")
    style = (1, 1, 1, 4, 1, 1, 1, 1, 1)
    out[style] = """tracker-display-policy: warrant view over edges
warrant-view: stipulation->True; verified->True; attributed->Unknown; synthesis->Unknown; open->Unknown (no edge; see registry supplement); estimate->Unknown; refutation edge->False; fiction-device->Fiction
role-vocabulary: phextura core + tracker extensions (charter, narrative, index, ledger, registry, area, delta, standoff, question)
citation-format: coordinate in text; bibentry entries by px2 address
tracker-class: style"""
    reg_coord = (1, 1, 1, 5, 1, 1, 1, 1, 1)
    out[reg_coord] = ("tracker-class: supplement-registry\n"
                      "The MVO registry of the source edition, verbatim "
                      "(claim paraphrase, status, basis, evidence per scroll). "
                      "In the phextura form the standings are a view over the "
                      "warrant edges under the Collection 4 policy; this "
                      "supplement is the audit trail.\n"
                      + Path(registry_path).read_text().strip())
    conv_coord = (1, 1, 1, 5, 1, 1, 1, 1, 2)
    out[conv_coord] = (f"tracker-class: supplement-conversion\n"
                       f"source: research.phext sha256 {src_sha}\n"
                       f"source-scrolls: {len(src)}\nconverter: convert.py (phextura re-run, task 26.7.9/9.7.11/6.6.10)\n"
                       "mapping: MAPPING.md (classes, warrant mapping table, lossy corners C1-C12)")
    n_keys = len(used)
    meta = (1, 1, 1, 6, 1, 1, 1, 1, 1)
    out[meta] = f"""title: research.phext — R&D Tracker world-model (phextura form)
declared-name: corpus:research (self-asserted)
source: research.phext sha256 {src_sha}
style: {coord_str(style)}
abstract: {coord_str((1, 1, 1, 6, 1, 1, 1, 1, 2))}
manifest: {coord_str((1, 1, 1, 6, 1, 1, 1, 1, 3))}
tracker-class: metadata"""
    out[(1, 1, 1, 6, 1, 1, 1, 1, 2)] = (
        "A living world-model of research papers and source studies, kept as "
        "one phext corpus: canonical concepts held once each, level-zero "
        "foundations and defined words, one delta chapter per work taken in, "
        "an epistemic registry carried as warrant edges, area indexes, and "
        "the Research Oracle ledger. This is the phextura conversion of "
        "research.phext; the live tracker remains canonical until a cutover "
        "is called.\ntracker-class: abstract")
    index_lines = [f"{k}:{s} -> {coord_str(used[(k, s)])}"
                   for (k, s) in sorted(used, key=lambda ks: (ks[0], ks[1]))]
    out[(1, 1, 1, 6, 1, 1, 1, 1, 4)] = (
        "Object table — index (derived; regenerated by the converter, never "
        "hand-edited). LAYER2 section 4.1.\n" + "\n".join(index_lines)
        + "\ntracker-class: object-table-index")
    out[(1, 1, 1, 6, 1, 1, 1, 1, 5)] = (
        "Object table — ledger (append-only).\n"
        f"minted: {n_keys} keys at conversion from source sha256 {src_sha[:16]} "
        "(initial L2 enablement; deterministic slug minting from titles, "
        "collisions suffixed in coordinate order)\naliases: none\ntombstones: none\n"
        "tracker-class: object-table-ledger")
    man = (1, 1, 1, 6, 1, 1, 1, 1, 3)
    out[man] = f"""manifest: phextura corpus (tracker conversion)
declared-name: corpus:research
work-ref: corpus:research
body: collection 1 — {len(src)} scrolls (coordinate-identical to source)
bibliography: collection 2 — {len(bib)} entries (generated)
media: collection 3 — 1 scroll (declared empty: the tracker carries no media)
styles: collection 4 — 1 scroll (tracker display policy)
supplements: collection 5 — 2 scrolls (MVO registry verbatim; conversion record)
metadata: collection 6 — 5 scrolls (metadata, abstract, manifest, object table index, object table ledger)
object-table: {coord_str((1, 1, 1, 6, 1, 1, 1, 1, 4))} (index), {coord_str((1, 1, 1, 6, 1, 1, 1, 1, 5))} (ledger)
keyed-objects: {n_keys}
extension-roles: charter narrative index ledger registry area delta standoff question
extension-kinds: foundation word question
corpus-checksum: xxh3-128:PENDING
tracker-class: manifest"""
    out[man] = out[man].replace("xxh3-128:PENDING",
                                "xxh3-128:" + edition_checksum(out))

    data = implode(out)
    # round-trip self-check
    back = {coord_tuple(c): t for c, t in parse_bytes(data)}
    assert back == {c: t.rstrip() + "\n" for c, t in out.items()}, "round-trip mismatch"
    Path(out_path).write_bytes(data)
    report.update(out=str(out_path), out_sha256=hashlib.sha256(data).hexdigest(),
                  out_bytes=len(data), out_scrolls=len(out), body_scrolls=len(src),
                  bibentries=len(bib), keyed_objects=n_keys,
                  questions_keyed=len(qdef),
                  questions_missing=[q for q in range(1, 57) if q not in qdef],
                  seconds=round(time.time() - t0, 2))
    Path(report_path).write_text(json.dumps(report, indent=1))
    return report

def parse_bytes(data):
    tmp = HERE / "work" / "_roundtrip.phext"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(data)
    return parse(str(tmp))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=str(HERE.parent / "research.phext"))
    ap.add_argument("--registry", default=str(HERE.parent / "epistemic" / "registry.json"))
    ap.add_argument("--out", default=str(HERE / "research.phextura"))
    ap.add_argument("--report", default=str(HERE / "work" / "conversion-report.json"))
    a = ap.parse_args()
    r = convert(a.source, a.registry, a.out, a.report)
    print(json.dumps({k: v for k, v in r.items() if k != "per_scroll"}, indent=1))

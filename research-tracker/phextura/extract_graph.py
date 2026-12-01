#!/usr/bin/env python3
"""Extract a knowledge graph from a phextura corpus (read-only prototype).

Nodes: keyed research objects (concept/foundation/word/question/bibentry/
section) + claim scrolls carrying warrant edges.
Edges: warrant edges (claim -> warrant target), L2 citations found in text,
and bibliography membership (bibentry -> arXiv id).

This is the Stage-0 graph prototype for ARXIV-REENCODE-PLAN.md: it proves
the phextura shadow corpus is already graph-queryable without touching the
live tracker. Output is JSON: {nodes, edges, counts, sample_queries}.

Usage: python3 extract_graph.py [--corpus research.phextura]
                                [--out work/graph.json]
Requires: xxhash NOT needed (no checksum work); uses ~/workspace/phext/parse_phext.py.
"""
import argparse, json, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace" / "phext"))
from parse_phext import parse  # noqa: E402

HERE = Path(__file__).resolve().parent
KEY = re.compile(r"(?m)^key: (\w+):([\w-]+)$")
ROLE = re.compile(r"(?m)^(@\S+)")
WARRANT = re.compile(r"(?m)^warrant: (\S+) (.+)$")
PX2 = re.compile(r"px2:[^\s)\]]+")
FULL = re.compile(r"\b\d+\.\d+\.\d+/\d+\.\d+\.\d+/\d+\.\d+\.\d+\b")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=str(HERE / "research.phextura"))
    ap.add_argument("--out", default=str(HERE / "work" / "graph.json"))
    a = ap.parse_args()

    scrolls = dict(parse(a.corpus))  # coordinate string -> text
    nodes, edges = {}, []
    # object table: (kind, slug) -> coordinate
    table = {}
    for coord, text in scrolls.items():
        for m in KEY.finditer(text):
            table[(m.group(1), m.group(2))] = coord
            nid = f"{m.group(1)}:{m.group(2)}"
            nodes[nid] = {"id": nid, "kind": m.group(1), "coord": coord}

    def node_for_coord(coord):
        for (k, s), c in table.items():
            if c == coord:
                return f"{k}:{s}"
        return f"scroll:{coord}"

    warrant_kinds = Counter()
    for coord, text in scrolls.items():
        src = node_for_coord(coord)
        for m in WARRANT.finditer(text):
            kind, rest = m.group(1), m.group(2)
            warrant_kinds[kind] += 1
            for tok in rest.split():
                if FULL.fullmatch(tok):
                    edges.append({"type": "warrant", "kind": kind,
                                  "from": src, "to": node_for_coord(tok),
                                  "to_coord": tok})
                elif tok.startswith("px2:"):
                    mm = re.match(r"px2:corpus:research#(\w+):([\w-]+)$", tok)
                    if mm:
                        edges.append({"type": "warrant", "kind": kind,
                                      "from": src,
                                      "to": f"{mm.group(1)}:{mm.group(2)}"})
        for m in PX2.finditer(text):
            addr = m.group(0).rstrip(".,;")
            mm = re.match(r"px2:corpus:research#(\w+):([\w-]+)$", addr)
            if mm:  # warrant targets already counted above as warrant edges;
                # record only non-warrant-line occurrences as citations
                line_start = text.rfind("\n", 0, m.start()) + 1
                if not text[line_start:m.start()].startswith("warrant:"):
                    edges.append({"type": "citation", "from": src,
                                  "to": f"{mm.group(1)}:{mm.group(2)}"})

    # sample queries a reader would actually ask
    def warrants_of(nid):
        return [e for e in edges if e["type"] == "warrant" and e["from"] == nid]
    def cited_by(nid):
        return [e for e in edges if e.get("to") == nid]
    # NOTE: LAYER2.md §7 illustrates this concept as #concept:onsager-correction,
    # but the converter mints the full-title slug below — spec/example drift,
    # recorded in ARXIV-REENCODE-PLAN.md.
    sample_concept = "concept:the-onsager-correction-subtracting-a-models-memory-of-its-own"
    samples = {
        "warrants_of_concept_onsager_correction": warrants_of(sample_concept),
        "edges_into_bibentry_arxiv_2510_01346": cited_by("bibentry:arxiv-2510-01346"),
        "edges_into_bibentry_arxiv_2611_11959": cited_by("bibentry:arxiv-2611-11959"),
    }
    out = {
        "corpus": str(a.corpus),
        "scrolls": len(scrolls),
        "nodes": sorted(nodes.values(), key=lambda n: n["id"]),
        "edges": edges,
        "counts": {
            "nodes": len(nodes),
            "nodes_by_kind": dict(Counter(n["kind"] for n in nodes.values())),
            "edges": len(edges),
            "edges_by_type": dict(Counter(e["type"] for e in edges)),
            "warrant_kinds": dict(warrant_kinds),
        },
        "sample_queries": samples,
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out["counts"], indent=1))
    print("sample: warrants_of onsager-correction =", len(samples["warrants_of_concept_onsager_correction"]),
          "| edges into P014 bibentry =", len(samples["edges_into_bibentry_arxiv_2510_01346"]),
          "| into P012 bibentry =", len(samples["edges_into_bibentry_arxiv_2611_11959"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())

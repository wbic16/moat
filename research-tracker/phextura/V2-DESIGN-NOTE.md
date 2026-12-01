# V2 DESIGN NOTE — the composition-native alternative (preserved, not built)

Provenance: distilled 2026-11-11 by Emise from the Phase 0 design-mapping audit of the
research.phext → phextura conversion program (task 26.7.9/9.7.11/6.6.10), as reported in the
conversion coordinator's supplement handoff. The audit's full text existed only in its
handoff to the coordinator; this note preserves its architecture and findings so the v2
option stays available. The v1 conversion actually built is the lossless-first,
coordinate-identical step (see MAPPING.md, REPLAY.md); it keeps every later restructuring
available because all coordinates are stable and P1 mapping is trivially satisfiable.

## The alternative architecture

Against a single corpus at identical coordinates, the audit argued for P13 composition:

- A **Model volume at Z=1.1.1**: the canonical layer (concepts, foundations) decomposed
  into cluster Books.
- **One Series per source work** (1.1.2 … 1.1.19): each paper/study keeps its own
  phextura identity instead of becoming chapters of one file.
- The **§4 registry, Oracle ledger, detection list, concept map, and questions are
  demoted from authored scrolls to derived views / data**:
  - questions become first-class blocks with a lifecycle;
  - ledger rows become per-volume Collection 6 metadata;
  - the registry becomes a traversal over warrant edges under a stated display policy.

This is the more phextura-native end-state: the tracker stops being one big file that
imitates a database and becomes a composition of works bound by L2 citations.

## Additional losses / frictions from the audits (L1–L9, GF1–GF12; sharpest preserved)

- **L8 — MVO's False→Unknown transition is unrepresentable in P11's add-only warrant
  graph.** A refuted claim whose refutation receipt is later invalidated must be able to
  FALL BACK to Unknown; an add-only edge set cannot express the retraction. P11 needs an
  invalidation mechanism (edge tombstones / superseding edges) — a design gap, found by
  the conversion, not by the derivation loop.
- **L4 — the Lean `Accurate` theorem does not transfer** until the warrant display policy
  is formalized as a function and the registry re-scoped to claim-bearing blocks.
  Re-proving is new work (budgeted in the audit's Collection 5 checker-cargo proposal).
- **GF1 — DESIGN has no living-artifact class**: no notion of edition cadence or a
  "current edition" pointer; a tracker is not a paper, and the design currently only
  knows papers.
- **GF3/GF4 — a corpus-wide claim registry as derived matter, and the warrant display
  policy itself, have no legal home in the design** (the conversion's Coll. 4 policy
  scroll is exactly the stopgap GF4 predicts).
- **GF12 — "builds on" is a third edge species**, neither warrant nor produced-by
  (independently reached by the converter as C3).
- **L3 (corroboration)** — the converter's choice never to map `verified` →
  `formal-proof` was confirmed correct by the audit.

## Tooling addenda

- The converted corpus carries BOTH hashes: SHA-256 (source identity, registry pin) and
  xxh3-128 (L2 edition checksum). Which gates the future Lean pipeline vs L2 resolution
  is an open decision for Will.
- The Singular checker will flag `px2:`/slug lines as words — header and object-table
  lines need a grammar exemption before any Singular audit runs on the phextura corpus.
- Object-table discipline corroborated against LAYER2: index regenerated, never
  hand-edited; ledger append-only; keys minted on the cited surface.

# REPLAY — Paper 012 absorbed again, phextura-natively

Phase 2 of the phextura re-run (task 26.7.9/9.7.11/6.6.10). Method:
the real pre-012 tracker (402 scrolls; git commit `55224e0`, sha256
`2f9ab7de…`) was converted with the same converter, then Paper 012's
absorption was re-run as a **transaction** — inserts and replaces at
coordinates, derived collections regenerated — and the result compared
scroll-for-scroll against the direct conversion of the post-012
tracker. Replay script: `replay_p012.py`; machine result:
`work/replay-result.json`. The live tracker was never touched.

## The transaction (Body, Collection 1)

**27 inserts, 15 replaces, 0 removes** — and nothing else moved.

Inserts: 7 concepts (1.2.124–130, cluster O extended) · 7 foundations
+ 4 defined words (1.3.145–155) · the 9 Chapter 19 scrolls (6 delta
record incl. author check, synthesis, questions, standoff).

Replaces: 1 concept revision (1.2.116, the dated rider — the revision
the sealed skim foretold *at this address*) · narrative · source
index · Oracle ledger · concept map · detection list · 4 of 6 §4
registry scrolls · 5 of 8 area scrolls.

Derived regeneration: bibliography +1 entry (Coll. 2, 1.1.18) ·
registry supplement redrawn · object table index regenerated ·
**23 keys minted** (7 concepts, 11 foundations/words, chapter section,
bibentry, Q54–Q56) · manifest + edition checksum recomputed.

**Result: 454/454 comparable scrolls identical** to the direct
conversion. The only differences are the two scrolls that are
*history by design* — the object-table ledger (the replay's minting
path is recorded in it) and the conversion/replay record — and
therefore the edition checksum: replay `36e0930d…` vs direct
`7dbf77f1…`. Same content, different edition, because the path is
part of the artifact (P10). Unpinned L2 addresses resolve identically
in both. The replayed file also passes the full validator
(456 scrolls; L1 3,863 refs, 0 dangling; L2 142 refs, 0 failed;
checksum verified).

## Skim scorecard (sealed BEFORE vs actual, from Ch. 19.1.5)

| Field | Sealed (blind, vs 123 concepts) | Actual |
|---|---|---|
| New concepts | 6 | **7** (skim merged self-regularization and its decomposition into one) |
| Revised | 1, candidate named 1.2.116 | **1 — landed on 1.2.116** (first address hit of the Thirst) |
| Axis | no | no |
| Novelty Index | 0.050 | 0.0577 (error 0.0073) |
| Links | 6 (4 internal / 2 cross) | 12 (10 / 2 — internal under-read, cross exact) |
| Questions | 3 | 3 (Q54–Q56), none closed |
| Oracle after | ~55% (45–65) | ~60% (50–70) |

In phextura terms the scorecard is not prose: it is the transaction
shape. NI = (inserts_concepts + 0.5 × replaces_concepts) /
concepts-after is *computable from the transaction log* — the replay
makes the tracker's headline metric a derived quantity instead of a
hand-kept one. That is the strongest single argument the replay
produced for the phextura form.

## Friction — where the form resisted (five sharpest, then the rest)

**R1. Sub-scroll edits don't exist; ledgers pay whole-scroll prices.**
15 of 42 ops are replaces, several of them 10–29k-char scrolls
(narrative, concept map, §4 lists, areas) rewritten to change a
fraction of their lines. Phextura's operations are scroll-grained
(insert/replace/remove), so P9's "cost ∝ the change" holds at scroll
grain and fails below it. A daily ingestion touches ~15 aggregate
scrolls; at tracker scale that's fine (≈0.5 s end-to-end here), but
the *form* offers no line-level transaction, and every aggregate
rewrite is an opportunity for silent collateral edits — the diff
*is* the audit, and nothing in the corpus marks which lines were
allowed to change.

**R2. §4 and the registry are generated views with no generated-ness
marker.** The replay had to replace 4 §4 scrolls + the Coll. 5
supplement from a registry drawn *outside* the corpus (the existing
extractor reads the old phext and pins its SHA). In the phextura
form the registry must be derived from warrant edges + policy —
that extractor is designed (MAPPING §4) but **not built**, and until
it is, a phextura ingestion still depends on the old-world registry
pipeline. This is the largest remaining tooling gap.

**R3. The warrant-kind gap is exercised by every real paper.**
Paper 012's own scrolls hit all three weak mappings in one
ingestion: its author check is `verified` (no P11 kind — carried as
`citation` + basis), its questions are `open` (no edge at all), its
concepts are `attributed` (the one clean mapping, and it works
beautifully — citation edges to `px2:…#bibentry:arxiv-2611-11959`).
A *receipt-of-check* warrant kind would close the worst of it;
flagged to the design as F-conv-1 (MAPPING C10).

**R4. New prose arrives in short-ref style; the decidable grammar
can't see it.** The chapter text an ingestion writes cites
`(1.2.124)`; phextura validation only recognizes full coordinates
and px2 addresses. The converter's expansion is a batch heuristic
(3,330 expansions, existence-checked) — a live phextura editor
needs expansion *at write time*, or new references are invisible
rather than dangling: silent, the failure mode P2 exists to forbid.

**R5. Edition identity is path-dependent.** Replay and direct
conversion produce the same content and *different editions*
(ledger + checksum differ), forever. That's P10 working as
designed — provenance rides inside — but it means "the phextura
research corpus" is not one checksum until one path is canonized
by the cutover. Anyone pinning `px2:corpus:research@e:…` before
cutover pins a conversion artifact, not the tracker.

The rest, briefly: **R6.** Questions mint as contained objects
inside a cumulative register — adding Q54–56 meant replacing the
whole register scroll *and* appending three keys that point into
its middle; resolution lands on the register, not the question
(C7). **R7.** The object table index is regenerated wholesale per
ingestion (379 → 397 entries here); cheap, but the index/ledger
split means the *ledger* is the only durable record and it is one
scroll — an ingestion that crashes mid-transaction can leave index
and ledger in different editions. No transaction atomicity story
exists in the design yet. **R8.** Bibliography generation parses
prose (title lines, arXiv regex) — it worked for all 18 works, but
it is the same semi-structured swamp as demo friction F5, one
tracker-shaped instance of it. **R9.** The Singular audit has no
phextura mode: header lines (role/key/warrant vocabulary) are not
Singular prose and would flag; unaudited in this program. **R10.**
The Lean registry proof does not carry over automatically — the
instance theorem proves the *old* registry accurate; a phextura
registry needs its data regenerated from edges (see R2) and the
instance re-proved. Bookkeeping only, but it is a step in every
ingestion until automated.

## Verdict of the replay

The phextura form carried a real ingestion end-to-end: correct
transaction shape, exact end state, validation green, and one
genuine dividend (NI from the transaction log). What stands between
here and daily use is not the corpus design — it is three pieces of
tooling (edge-derived registry extractor, write-time reference
expansion, §4/derived-scroll regeneration as one atomic transaction)
and one design gap (a receipt-of-check warrant kind). All four are
named, scoped, and none requires re-converting the corpus.

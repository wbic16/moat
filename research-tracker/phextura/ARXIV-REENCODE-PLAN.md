# ARXIV-REENCODE-PLAN — scaling Phextura from the tracker corpus to arXiv

**Origin:** Will's daily goal, morning commute 2026-11-11: Phextura as the
unifying format for academic fields — legible reproducibility, and claims
that must carry their warrant so a paper that sounds intelligent but is
drivel cannot pass. Concrete direction: start re-encoding arXiv in
Phextura terms and build toward the graph of all human knowledge at
Phextura's level of detail (finer than existing knowledge graphs).

**Status of this plan:** staged proposal, written 2026-11-11 from primary
files (see §1 — every number below was re-verified this pass, not copied
from summaries). It extends task 26.7.9/9.7.11/6.6.10 (re-run research.phext
as a phextura; iterate until daily ingestion works). It does **not**
authorize a cutover: dual maintenance is standing policy (Will,
2026-11-11) — `research.phext` stays canonical, `research.phextura` stays
its shadow, until Will calls otherwise. MVO no-pruning applies throughout:
minimum = smallest organization, never smallest content; False/Fiction/
Unknown stay reachable; retirement is relocation with a redirect.

---

## 1. Verified current state (2026-11-11, this pass)

### 1.1 Canonical tracker — `~/workspace/research-tracker/research.phext`
- 492 scrolls (research.index.json), 947,652 bytes,
  SHA-256 `9a05801d2924b390d0d4c6e295c946f3f5e73c6f473fb597730446347de6855c`.
- MVO registry (`epistemic/registry.json`, extracted 2026-11-11, pinned to
  that same SHA): 492 entries — True 233 (206 stipulation, 27 verified),
  Unknown 259 (222 attributed, 21 synthesis, 14 open, 2 estimate),
  False 0, Fiction 0. The honest young-tracker picture: mostly attributed.
- Content: 20 works absorbed (Papers 001–014, Studies S001–S006),
  158 concepts (1.2.x), foundations + defined words at 1.3.x, §4 registry,
  areas, Oracle ledger. Latest paper: 014 (arXiv:2510.01346, Aristotle).

### 1.2 Phextura shadow — `phextura/research.phextura`
- 521 scrolls = 492 Body (coordinate-identical to canonical) + 20
  bibliography (Coll. 2) + 1 media-declared-empty (Coll. 3) + 1 style/
  policy (Coll. 4) + 2 supplements (Coll. 5: MVO registry verbatim +
  conversion record) + 5 metadata/object-table (Coll. 6).
  1,233,978 bytes, SHA-256 `d6773bfc…` — byte-identical to
  `work/research-replay-p014.phextura` (the *native absorption* artifact),
  **not** to a fresh direct conversion (see 1.3).
- Validator run this pass (validate.py, exit 0, green on every check):
  content accounted 492/492 with character delta exact
  (47,412 = 12 × 3,951 short-ref expansions); L1 references 4,549,
  0 dangling; L2 references 180, 0 failed; object table 454 entries =
  454 `key:` lines, no duplicates; warrant edges 478
  (206 stipulation / 270 citation / 2 measurement), 0 bad targets;
  edition checksum self-consistent (`75680eae…`).

### 1.3 Converter repeatability — verified, with one named subtlety
- Re-ran `convert.py` this pass against the live canonical + registry,
  writing only to `work/plan-check/` (live files untouched). Output
  SHA-256 `167bc83e…`, byte-identical to the recorded direct conversion
  of the post-014 tracker (`work/research-post014.phextura`,
  conversion-report-post014.json: 521 scrolls, 454 keyed objects,
  64 questions keyed, 0 missing, 0.25 s). **The converter is
  deterministic and repeatable.**
- Subtlety (REPLAY.md R11, confirmed live): the *live* shadow differs
  from a fresh direct conversion in exactly the two history scrolls —
  the object-table ledger and the absorption/conversion record — because
  the live file arrived by native transaction (Paper 014 replay), not by
  conversion. Comparable scrolls: 519/519 identical
  (work/replay-result-p014.json). The edition checksum therefore can
  never be the success test for a native absorption; the
  comparable-scroll comparison is. Any scaling pipeline must keep both
  tests and know which one applies.

### 1.4 Dual-write for the latest paper — worked, with a seam
- Paper 014 was the first native absorption under dual maintenance
  (REPLAY.md, Paper 014 section): shadow first re-converted from the
  post-013 canonical state (452 body scrolls), then Paper 014 applied as
  a native transaction — 40 inserts / 14 replaces / 0 removes, 37 keys
  minted, 1 bibliography insert — ending 519/519 comparable-identical to
  direct conversion, validator green. The Novelty Index dividend paid
  again: NI = 20 concept inserts / 158 concepts after = 0.1266, read off
  the transaction log alone, matching the canonical figure.
- The seam: Paper 013 reached the shadow only folded into that sync
  re-conversion — it never had a native transaction of its own. And the
  P014 transaction itself was *derived by diffing two full conversions*
  (R12), with its §4 registry lists and Coll. 5 supplement *carried from
  the conversion*, not regenerated from the absorbed corpus's own
  warrant edges (R13). Dual-write works today, but it works by running a
  conversion beside every absorption. That is the main thing Stage 0
  below removes.

### 1.5 What already exists toward arXiv scale
- **One complete arXiv paper already encoded as a phextura corpus:**
  the demo corpus `~/workspace/phextura-design/demo/2611.08794.phext`
  (tracker Paper 010) — 1,154 scrolls, 1,421,714 bytes: 37 theorem-family
  blocks, 29 proofs, 637 display equations, 39 bibliography entries,
  9 figures, 6 tables, 2 algorithms, 16 books. It predates LAYER2 and
  the amended warrant design (no `key:` lines, no object table, no
  warrant edges) — it proves the *layout* carries a real paper; it does
  not yet prove the L2/warrant layer on a standalone paper.
- **Design corpus:** `~/workspace/phextura-design/DESIGN.md` (+ repo copy
  in `wbic16/phextura`), PRINCIPLES.md (P1–P14; P11 = warrant graph),
  `LAYER2.md` v0.1 DRAFT (the px2: global address scheme; §10 lists
  eight integration amendments for Will, none applied).
- **Tooling in this directory:** `convert.py` (deterministic, above),
  `validate.py` (L1/L2/warrant/checksum, green), `replay_p012.py`,
  `replay_p014.py`, and — new this pass — `extract_graph.py` (§4).
- **Known tooling gaps (from REPLAY.md verdict + R2/R4/R7/R10/R13/R14,
  all still open):**
  1. Edge-derived registry extractor — the registry is still produced
     from the *old* phext by coordinate-class defaults + overrides and
     pinned by SHA; in phextura form it must be *derived* from warrant
     edges + the Coll. 4 policy view. Not built. (Largest gap.)
  2. Authored transactions — ingestion transactions are derived by
     diffing conversions; a native ingestion should be written as a
     transaction directly.
  3. Write-time short-ref expansion — new prose arrives in `(1.2.124)`
     short style; phextura validation sees only full coordinates and
     px2 addresses, so unexpanded refs are invisible, not dangling.
  4. Atomic derived-scroll regeneration — §4 lists, supplement, object
     table index/ledger and manifest checksum must regenerate as one
     transaction; today a mid-transaction crash can strand them in
     different editions.
  5. Declared environment — converter/validator/replay need `xxhash`;
     the system Python lacks it (PEP 668); this pass (like P014) ran
     under `~/workspace/p014-temp/venv`. A pinned venv/requirements for
     the phextura tooling is a precondition for daily, let alone bulk,
     use.
  6. Lean instance re-proof — still proves the *old-form* registry;
     it must consume the edge-derived registry once (1) exists.
- **Known design gaps (named, not solved here):** warrant-kind gap
  F-conv-1 (`verified` = receipt-of-check has no P11 kind; `open` has
  none; `synthesis`/`estimate` map only approximately — MAPPING.md C10);
  L8 — MVO's False→Unknown fallback is unrepresentable in P11's add-only
  warrant graph (needs edge invalidation/tombstones); C7 — questions are
  contained objects inside cumulative registers, not blocks; C3/GF12 —
  "builds on" foundation chains are prose, not a machine-walkable DAG;
  GF1 — DESIGN has no living-artifact (edition-cadence) class.
- **Spec/example drift found this pass:** LAYER2.md §7 illustrates the
  Onsager concept as `px2:corpus:research#concept:onsager-correction`,
  but the converter mints the full-title slug
  `concept:the-onsager-correction-subtracting-a-models-memory-of-its-own`
  (64-char cap). The §7 example does not resolve against the real corpus.
  Slug policy (short curated slugs vs full-title minting) needs one
  ruling — tooling or spec must move; see §7.

---

## 2. The claim/warrant edge model (the anti-drivel core)

This is the mechanism Will's goal actually turns on, so it is stated
first among the design pieces. A phextura paper in which a claim can
*sound* proved while carrying no warrant is a failure of the format,
not of the author.

**Model (DESIGN §3 + P11 as amended, MVO as the tracker instance):**
- Every claim-bearing block carries zero or more **warrant edges** as
  data lines after its role line:
  `warrant: <kind> <target(s)> [asserted-by …] [basis …]`.
  Kinds: `formal-proof`, `prose-proof`, `citation`, `measurement`,
  `assumption`, `conjecture`, `fiction-device`, `stipulation`,
  `refutation`.
- **There is no status field.** Displayed standing ("Theorem — proved",
  True/False/Unknown/Fiction in the tracker) is a *view* computed from
  the edges under a stated policy (tracker: Coll. 4 policy scroll).
  The author asserts edges; checkers produce validation results;
  readers/venues set display policy. No party both asserts and certifies.
- Validation is per kind and mechanical: `formal-proof` = the declared
  checker *runs and accepts* (a proof scroll merely existing is not
  validation; until the native proof format exists this kind is served
  only by a hoisted checker payload — Lean, provisional per Will's
  ruling); `prose-proof` = target resolves and is `@proof`;
  `measurement` = data + code scrolls resolve and checksums agree;
  `citation` = target resolves and the target edition's checksum is
  recorded (an upstream retraction then surfaces as an edition change,
  never silently inherited).
- Edges are **added, never silently edited** — a `refutation` edge
  supersedes by addition, so the history of belief is corpus data.
  (The L8 gap: invalidation of a refutation — False→Unknown — needs an
  edge-tombstone mechanism P11 does not yet have; flagged for design,
  §7.)
- MVO discipline carries over unchanged: a claim's standing may only
  move along legal, receipt-driven transitions (Unknown→True on a
  verification receipt, →False on refutation, etc.), and the registry
  of standings must be *provably* accurate (total, unique,
  basis-conformant, receipt-backed) — Lean proves the bookkeeping,
  never worldly truth; that honesty boundary stays printed wherever
  the proof is cited.

**Graph reading of the model (verified against the live shadow, §4):**
stipulation edges are targetless — in graph terms stipulation is a
*node attribute*, not an edge. Citation/measurement edges are true
graph edges claim→source. Synthesis warrants currently degrade to
self-citation of the chapter lead (MAPPING C10 approximation) and show
up in the extracted graph as self-loops (3 in the current corpus) —
a visible, countable marker of exactly where the model is weakest.

---

## 3. L2 addressing for cross-file composition

Per LAYER2.md v0.1 (DRAFT — grammar is Will's to ratify):

- **L1** coordinates name a scroll's position inside one file and mean
  nothing outside it. **L2** addresses name a research *object* in a
  named file and resolve in any verified copy:
  `px2:<work-ref>[@e:<edition-pin>][#<kind>:<slug>]`, where work-ref is
  a typed id (`arxiv:2510.01346`, `doi:…`), a declared name
  (`corpus:research`), or the checksum form (`sum:xxh3-128:…`).
- Keys are minted once on the object's own scroll (`key:` line),
  indexed in the file's Collection 6 object table (derived index +
  append-only ledger with aliases and tombstones), never reused,
  never silently renamed. Keys are minted on the *cited surface*
  (theorem-family, definitions, assumptions, sections, figures,
  tables, algorithms, bibentries, claims, concepts), not per scroll —
  the demo corpus needs ~200 keys, not 1,154.
- Resolution is self-certifying and registry-free: locate copies by
  manifest declaration, verify the copy's xxh3-128 edition checksum,
  resolve through its object table. Nine loud failure modes
  (MALFORMED … KIND-MISMATCH). Catalogs are data for *discovery*,
  never an authority in the resolution path.
- Composition = **citing**, not binding: files keep their own roots,
  coordinates, and editions; a validation pass over a library
  {A, B, C} verifies each file once (Θ(B) per file) and resolves every
  `px2:` reference — batch cost Θ(ΣB + ΣO + R). No merges, no re-basing.
  This is what makes an arXiv-scale graph possible at all: papers stay
  separate artifacts and still form one addressable literature.
- Warrant range extends with it: a claim in file B may carry
  `warrant: citation px2:arxiv:2611.08794#theorem:uniform-consistency`,
  and a refutation in file C targets B's claim by B's L2 address. The
  warrant graph becomes a graph over the literature, not over one file.

**Tracker bindings already live:** `px2:corpus:research#concept:…`,
`#foundation:…`, `#word:…`, `#question:q54`, and
`#bibentry:arxiv-2510-01346` (slug rule: the arXiv dot becomes a
hyphen) all resolve in the current shadow (180 L2 refs, 0 failed).

---

## 4. Knowledge-graph extraction — prototype built and verified this pass

`extract_graph.py` (new, this directory, read-only) parses the shadow
corpus and emits `work/graph.json`. Verified output on the live corpus:

- **Nodes: 454 keyed objects** — 158 concepts, 119 foundations,
  51 defined words, 64 questions, 42 sections, 20 bibentries.
- **Edges: 279 target-bearing warrant edges** extracted (of 478 warrant
  lines; the 206 stipulation lines are targetless stances → node
  attributes, per §2), kinds: citation 270, measurement 2, plus
  stipulation counted as attributes.
- **Sample queries answered from the graph alone:** the Onsager
  concept's warrant = citation → `bibentry:arxiv-2611-08794` (its source
  paper); 25 warrant edges land on Paper 014's bibentry
  (`arxiv-2510-01346`) — i.e. "everything the tracker holds on
  Aristotle's authority" is one reverse-index lookup; 12 land on
  Paper 012's. 3 self-loops expose the synthesis-warrant approximation.

**Graph schema for scale (what the plan commits to):**
- *Node kinds:* work (paper/study), bibentry, concept, foundation,
  word, question, claim, theorem-family (theorem/lemma/proposition/
  corollary), definition, assumption, proof, equation (lazy-keyed),
  figure, table, algorithm, section, author (per-file denotation only —
  cross-file author identity is an asserted claim in a registry corpus,
  never a silent slug merge; LAYER2 §9.3).
- *Edge kinds:* warrant edges (the nine P11 kinds, target-bearing
  subset), citation (in-text L2/L1 references), produced-by (evidence
  scroll → code + inputs + environment, DESIGN §5), builds-on
  (foundation chains — prose today, C3; becomes edges when foundations
  are re-encoded natively), contains (work → its objects, via object
  tables), supersedes/refutes (edge-addition history), alias/tombstone
  (object-table ledger).
- *Extraction is a traversal, not a scrape:* object tables give the
  node set per file; `key:`/`warrant:`/produced-by lines give typed
  edges; libphext `navmap` gives the L1 reference graph per file;
  L2 resolution (§3) stitches files. Per-file cost is the §1/§3
  validation cost; the graph is a *derived view* over corpora, rebuilt
  from them, never a second source of truth — the same discipline as
  the tracker's §4 and object-table index.

---

## 5. Ingestion pipeline shape (per paper, at scale)

Two lanes that meet in one transaction format. The tracker already runs
lane A by hand; arXiv re-encoding is lane B; both emit the same thing.

**The unit of work is a transaction:** inserts / replaces / removes at
coordinates + keys minted + warrant edges asserted + derived matter
regenerated (bibliography, §4/policy views, object table, manifest
checksum) — atomic, logged, and itself the audit (the P012/P014 replays
are the existence proofs; NI and friends are computed from the log).

Lane A — *tracker ingestion (existing, to be hardened):*
Will-posted or Thirst-cron paper → skim-before sealed → delta against
the world-model (charter rules 1–17) → transaction against
research.phext → registry redraw + Lean re-proof → shadow transaction
against research.phextura → validate.py green. Hardening = Stage 0.

Lane B — *standalone arXiv re-encoding (new):*
1. **Fetch:** arXiv HTML (or LaTeX source where HTML is lossy) for one
   arXiv ID; record source checksum + version (arXiv v1/v2… maps to
   phextura editions; a revised arXiv version = a new edition with a
   P1 mapping, never a silent overwrite).
2. **Segment:** split into blocks at phextura granularity — sections,
   theorem-family blocks, proofs, display equations (lazy-keyed),
   figures/tables (media headers + hoisted payloads, checksummed),
   bibliography entries (field lines where extractable + `text:` line
   always, per DESIGN §4). This is the `phokenize`-class step; the demo
   corpus converter is its prototype and its friction log
   (`phextura-design/demo/friction.md`) is the requirements list.
3. **Address:** lay blocks into Collections 1–6 at deterministic
   coordinates; declare typed id `arxiv:<id>` in metadata; mint keys
   on the cited surface only.
4. **Warrant:** assert the edges the paper itself supports — theorems
   → their proof blocks (`prose-proof`, or `formal-proof` only where a
   checker actually runs), empirical claims → `measurement` where data+
   code are embedded or `citation` where they are not, conjectures and
   assumptions as stances. **No edge is invented:** a claim whose
   warrant the source does not expose stays edgeless, and edgeless is
   a displayed fact, not a defect to be papered over. (This restraint
   is the anti-drivel mechanism working as intended.)
5. **Embed evidence where the source allows:** datasets/code the paper
   publishes become Coll. 3/5 scrolls with produced-by edges and
   checksums; what cannot be embedded is named in the manifest as an
   external dependency with version/checksum (closure rule, DESIGN §5).
6. **Validate:** L1 refs, L2 refs, warrant targets, media checksums,
   closure — validate.py generalized from the tracker corpus to any
   phextura file; failures reported at the citing scroll.
7. **Publish as its own corpus:** one file per paper,
   `px2:arxiv:<id>` — *not* merged into the tracker. The tracker then
   cites it (and is cited back) by L2, exactly as LAYER2 §6 works the
   three-file example. Binding (merge into volumes/proceedings) stays
   available as the special case (P13), never the default.
8. **Graph:** re-run extraction (§4) over the library; the new paper's
   nodes/edges join the graph; cross-file edges appear wherever the
   paper's bibliography entries correspond to already-encoded works
   (bibentry `work:` lines, LAYER2 §10.3) and wherever the tracker
   distilled its concepts from it.

**Throughput honesty:** the tracker converter runs a whole corpus in
~0.3 s; segmentation of a real paper is the expensive step and is
currently human/agent labour per paper (the demo corpus was one
paper, hand-built). No bulk rate is claimed until Stage 2 measures
one. All heavy work follows the standing placement rules (ranch-first,
small units); nothing in Stages 0–1 needs bulk compute.

---

## 6. Staged plan

### Stage 0 — Close the tooling trio + environment (tracker-internal)
*Goal: daily ingestion no longer depends on a side conversion.*
1. Edge-derived registry extractor: derive registry entries from the
   shadow's warrant edges + Coll. 4 policy; diff against the
   SHA-pinned registry until identical on the current corpus; then
   the Lean instance consumes the derived registry and is re-proved.
2. Authored-transaction ingestion: write the next ingestion's shadow
   transaction directly (not by diffing conversions); keep the
   comparable-scroll diff as the acceptance test.
3. Atomic derived regeneration: one transaction emits §4 views,
   supplement, object table, manifest checksum; crash = no partial
   edition (ledger records the attempt).
4. Declared environment: pinned venv for phextura tooling (xxhash et
   al.), replacing the borrowed p014-temp venv; converter/validator
   run from it by default.
5. Write-time short-ref expansion in the ingestion path (editor-side
   helper acceptable; batch heuristic stays as the audit).
*Exit test:* one full daily ingestion (Thirst or Will-posted) lands in
both forms with zero conversion runs beside it, validator green,
Lean re-proved, NI from the transaction log. — This completes task
26.7.9's acceptance in substance.

### Stage 1 — First demonstrable milestone: a queryable mini-library
*Goal: prove cross-file composition on real papers, end to end.*
- Re-encode **5 already-ingested tracker papers** as standalone
  phextura corpora (suggested set, chosen for spread: Paper 010 /
  arXiv:2611.08794 — already segmented as the demo corpus, needs
  L2-enablement: keys, object table, warrant edges; Paper 012 /
  arXiv:2611.11959 — exercises footnotes, DESIGN §10's named test;
  Paper 014 / arXiv:2510.01346 — theorem-proving paper, exercises
  `formal-proof` honesty; plus two from different clusters, e.g.
  Paper 001 as the seed and one study-adjacent paper).
- L2-enable the demo corpus as the first of the five (new edition,
  mapping scroll emitted, keys per §3).
- Tracker concepts distilled from these papers gain `source-*` L2
  edges to the papers' objects (the reverse edges of LAYER2 §6);
  the papers' bibentries for each other gain `work:` lines.
- **Milestone definition (demonstrable):** a library of ≥6 files
  (tracker shadow + 5 papers) where (a) composed validation passes —
  every L2 reference in every file resolves or fails loudly with its
  class; (b) the extracted graph answers, from data alone: *what
  warrants claim X in paper P; which tracker concepts derive from
  theorem T of paper Q; which encoded papers cite paper R and at
  which objects; which claims in the library carry no warrant edge;*
  (c) one upstream change is replayed (e.g. an arXiv v2 of one paper)
  and shown to register as an edition change at its citation sites,
  not silently inherited.
- Numbers to report at the milestone: 5 papers, their scroll/key/edge
  counts, graph totals (nodes/edges by kind), validation failures by
  class (an honest nonzero is information, not failure of the stage).

### Stage 2 — The arXiv lane at measured rate
- Generalize the demo segmentation into a repeatable lane-B pipeline
  (§5) with the friction log as its checklist; measure per-paper cost
  (agent time, compute, failure classes) on a 10-paper batch drawn
  from one arXiv category slice (suggested: the Thirst's own hunting
  ground, math/new — the daily quest becomes the intake funnel, one
  paper a day already flows; the lane adds *standalone* encoding
  beside the tracker delta).
- Batch discipline per standing rules: small units (one paper per
  unit), ranch-first execution, thermal/load gating as usual.
- Target to *measure toward* (not a promise): 25 standalone papers,
  graph queryable across all of them + the tracker; a written
  per-paper cost card that prices Stage 3 honestly (P12/P14 style:
  costs stated, delight unclaimed until benchmarked).

### Stage 3 — Field-by-field expansion (the unification claim, tested)
- Pick one field slice and encode its citation core: the papers the
  tracker's concepts actually rest on, recursively to depth 2 from
  the bibliography graph — the "graph of all human knowledge" grown
  from warrant-bearing demand, not from indiscriminate bulk. Each new
  field enters when its papers start citing across existing clusters
  (cross-cluster L2 edges are the measurable signal of unification).
- A public catalog corpus (discovery data per LAYER2 §4.4) mapping
  `arxiv:` ids → locations + edition checksums; phextura.com is the
  natural venue. Catalogs stay data: forkable, disputable, never a
  resolution authority.
- Venue/policy layer (readers' display policies for warrant standing)
  gets its first real test here: the same library rendered under two
  stated policies must show different standings for the same edges —
  policy as data, demonstrated.

### Explicitly not in any stage
- No cutover of the tracker (Will's call only). No pruning of False/
  Unknown/Fiction matter at any scale (MVO). No invented warrant
  edges. No global author-identity merges. No equation-entry syntax
  (see §7 — Will's session). No bulk arXiv mirroring: re-encoding is
  demand-led (tracker citations, Thirst intake, field slices), so
  every encoded paper is encoded because the graph needs it.

---

## 7. Open decisions that genuinely need Will

1. **The math session (blocking for Stage 2 quality, not for Stage 0/1
   mechanics).** Equation *entry* notation is deliberately unspecified
   in DESIGN §10: it must be linear plain text with **no expansion
   engine**, and paper-level macros (a paper's own definitions) need a
   declared home in the corpus — today they dangle semantically even
   when every coordinate resolves. Emise does not design this syntax;
   Will's taste is the spec. Until it lands, re-encoded papers store
   math as verbatim source text (self-contained where extractable,
   flagged where macro-dependent) and the flag is counted in reports.
2. **Receipt-of-check warrant kind (F-conv-1).** Add a P11 kind for
   `verified` (a check was run; here is its receipt) — or rule that
   `citation` + `basis mvo:verified` is the permanent form. Touches
   PRINCIPLES/DESIGN, so it is Will's amendment, not a converter choice.
3. **Warrant-graph invalidation (L8).** False→Unknown requires edge
   tombstones/supersession semantics in an add-only graph. Design
   ruling needed before any corpus carries a live False — the tracker
   currently has none, so this is not yet blocking, but arXiv scale
   guarantees refutations.
4. **Slug policy.** Curated short slugs (LAYER2 §7's examples) vs the
   converter's full-title minting (§1.5 drift). Affects every future
   key; cheapest to rule before Stage 1 mints standalone-paper keys.
5. **Hash gating.** SHA-256 (source identity, registry pin) vs
   xxh3-128 (L2 edition checksum) — which gates the Lean pipeline and
   which gates resolution is already split in practice; a one-line
   ruling makes it doctrine.
6. **§4's future.** In phextura form, §4 registry lists are a generated
   view: regenerate from the derived registry forever, or retire the
   lists and let readers use the Coll. 5 supplement + policy view?
   (MAPPING §4 flags this as a Will-level call.)
7. **LAYER2 ratification.** The grammar is DRAFT; §10's eight DESIGN
   amendments are proposed, none applied; PROPOSE (2)'s formal closing
   ("superseded by Layer 2") awaits Will's word. Stage 1 can proceed
   on the draft (keys/tables are edition data; a grammar change is a
   new edition, not a rewrite), but ratification should precede any
   public catalog.
8. **Persona/Volumen-class material** (from the MOAT thread) is a
   phextura design input Will has already expanded (nine seats);
   it is noted here only so the plan does not silently absorb it —
   it rides the design track, not this pipeline.

---

## 8. What this pass did (receipts)

- Read from primary files: tracker + shadow corpora, registry,
  MAPPING.md, REPLAY.md, V2-DESIGN-NOTE.md, convert.py, validate.py,
  DESIGN.md, LAYER2.md, rd-tracker + minimum-viable-oracle skills,
  task 26.7.9's record.
- Re-validated the live shadow: validator exit 0, all checks green
  (§1.2 numbers are from that run).
- Re-ran the converter to a scratch output: byte-identical to the
  recorded post-014 direct conversion (§1.3); scratch corpus removed,
  report kept at `work/plan-check/repeat-report.json`. Live tracker,
  builder, registry, cron, and shadow: **untouched**.
- Built `extract_graph.py` + `work/graph.json` (§4): the shadow corpus
  is graph-queryable today — 454 nodes, 279 target-bearing warrant
  edges, reverse citation indexes answering in one lookup.
- Wrote this plan. No cutover, no syntax designed, no live state changed.

---

## 9. Addendum — Will, 2026-11-11 morning commute (portal, arena, citizens, novelty)

Will's directions from the drive, after §1–§8 were written:

- **Wikipedia in a box.** Phextura's product shape: a self-contained corpus
  you can point into at a coordinate and check, not a service you petition.
- **Portal — ten papers per person.** On login, a user links up to 10 arXiv
  papers of their choosing. Which papers people choose to bring is itself
  the crowdsourced signal of what matters. Encoding happens only after
  deduplication against what the corpus already holds — a concept is
  written once, at one coordinate, and cited thereafter. That dedup-first
  rule is what buys the precision: today, reaching this level of accuracy
  across fields would take personal access to a room of specialists;
  Phextura's structure is meant to make it reachable by a generalist,
  because the corpus holds the cross-field connections explicitly.
- **Generalist over specialist.** The old model compartments information
  and advances by specialization. Phextura's model: the reader holds all
  fields at once, because nothing enters until it has been deduplicated
  against everything already there.
- **Arena (Mythic Arena adapted to research).** Each iteration starts from
  a sampling of papers (ten at first). A user's ten linked papers produce
  their automated researcher; researchers compete per round on whose
  encoding deduplicates the day's sampling most effectively. Winning is
  measured by the corpus's own checks, not by votes.
- **Citizen contribution, no gatekeeping.** People contribute by writing
  papers, aggregating results, or remixing papers. Because every phextura
  file is self-contained, a contributor always has everything needed to
  make progress; some work is harder than other work, but nothing is
  hidden and there is no committee to approve entry. Names note: "MOAT"
  may not be the right name for this — it is not only mathematics.
- **Keeping up with the influx (~1,300 new arXiv papers/day, Sept 2026
  rate).** The basis must be strong enough that no committee is needed:
  a person uploads a new paper, or opens the site, and is shown what to
  read today — selected by novelty computed against the corpus from
  today's submissions. Novelty here is the tracker's own measure (delta
  against existing concepts/claims), so the reading list is derived from
  the corpus, not curated by editors.

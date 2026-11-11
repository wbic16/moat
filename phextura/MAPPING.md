# MAPPING — research.phext → phextura

Phase 0 of the phextura re-run (task 26.7.9/9.7.11/6.6.10). Source:
`~/workspace/research-tracker/research.phext`, sha256
`28fd7017ae58dbb8f1bd746af20f1b18f808000d43a31b01438b57e9ab0025d1`,
429 scrolls, 785,083 chars, all at Z=1.1.1, Y=1.1.1. Target model:
phextura DESIGN.md (as amended) + PRINCIPLES P1–P14 + LAYER2.md v0.1
(px2: grammar, object table in Collection 6, keys on scrolls).
The live tracker is untouched; everything here happens in this directory.

## 0. The spine of the conversion

The tracker's layout and phextura's Body layout are the same shape:
source X = (chapter, section, scroll) under one Book-equivalent, and
phextura Body addressing is Y.Book = chapter, X = (section, subsection,
block) — with the tracker's own convention (Book = the X chapter
component) the mapping is **coordinate-identical**: every source scroll
`1.1.1/1.1.1/<X>` lands at `1.1.1/1.1.1/<X>` in Collection 1 (Body).
No scroll moves. Every short reference in the corpus (`1.2.124`) expands
to the full coordinate of the *same* scroll it always named. This is the
single luckiest fact of the conversion, and the converter exploits it:
content accounting is scroll-for-scroll at identical coordinates, and
the P012 replay (Phase 2) becomes a clean transaction of inserts and
replaces at known coordinates.

Each converted Body scroll gains a phextura header, in this order:
a role line (`@role +atoms`), a `key:` line when the scroll carries a
keyed object (several `key:` lines when it *contains* keyed objects —
see Questions), zero or more `warrant:` edges (from the MVO registry,
§3 below), and a `tracker-class:` line naming the source class. The
source text follows verbatim, except that short coordinate references
are expanded to full coordinates (each expansion adds exactly the
12-char prefix `1.1.1/1.1.1/`; the validator checks the char accounting
`stripped = source + 12 × rewrites` per scroll).

Declared in the Collection 6 manifest: the tracker extension roles
(`@charter @narrative @index @ledger @registry @area @delta @standoff
@question`) and extension L2 kinds (`foundation`, `word`, `question`).

## 1. Class-by-class mapping

| Source class | Count | Phextura home | Role | L2 kind | Notes |
|---|---|---|---|---|---|
| Charter 1.1.1 | 1 | Body 1.1.1 | `@charter` | `section:charter` | Rules 1–17 as one scroll; see corner C6 |
| Narrative 1.1.2 | 1 | Body 1.1.2 | `@narrative` | `section:narrative` | Rewritten per paper; corner C5 |
| Source index 1.1.3 | 1 | Body 1.1.3 | `@index` | `section:source-index` | Also the source for Coll. 2 generation |
| Oracle ledger 1.1.4 | 1 | Body 1.1.4 | `@ledger` | `section:oracle-ledger` | Time series kept whole; corner C4 |
| Concept map + restructuring log 1.1.5 | 1 | Body 1.1.5 | `@index` | `section:concept-map` | Clusters A–P + Passes #1–#6 in one scroll |
| Detection list 1.1.6 | 1 | Body 1.1.6 | `@ledger` | `section:detection-list` | Duplicates ledger series as watch-list (by design) |
| Concepts 1.2.1–1.2.130 | 130 | Body, same coords | `@definition` | `concept` | The cited surface; all keyed. Corner C1 |
| Foundations 1.3.x | 108 titled `Foundation:` + 1.3.1 layer header | Body, same coords | `@definition` (header `@index`) | `foundation` | Builds-on chains stay prose; corner C3 |
| Defined Words 1.3.x | 45 titled `Defined word:` + 1.3.46 register header | Body, same coords | `@definition` (header `@index`) | `word` | Singular-coined words; slug = the word |
| Registry §4 1.4.1–1.4.6 | 6 | Body, same coords | `@registry` | `section` | A *generated view*; corner C2 |
| Areas 1.5.1–1.5.8 | 8 | Body, same coords | `@area` (1.5.7–8 `@prose`) | `section` | Indexes over the corpus; claims stay in place |
| Chapter §1 records (x.1.*) | 76 | Body Books 2–19, same coords | `@delta` | `section` on x.1.1 | Eras differ (below) |
| Chapter synthesis (x.2.1) | 18 | Body, same coords | `@prose +synthesis` | — | Voice separation kept via the atom |
| Chapter questions (x.2.2, papers only) | 12 | Body, same coords | `@question` | contains `question` objects | Corner C7 |
| Standoff references (x.3.1) | 18 | Body, same coords | `@standoff` | — | Ordered reading curricula; corner C8 |
| Works (Papers 001–012, Studies S001–S006) | 18 | **Collection 2**, X=1.1.1–1.1.18 in arrival order | (entry scrolls) | `bibentry` | Generated from Ch. x.1.1 + source index; corner C9 |
| — (new) | 1 | Collection 4, 1.1.1 | style/policy scroll | — | Warrant display policy: MVO standing as a *view* (§3) |
| MVO registry (external `registry.json`) | 429 entries | **Collection 5**, 1.1.1 | supplement | — | Machine-readable standing record, verbatim JSON |
| Conversion record | — | Collection 5, 1.1.2 | supplement | — | Source sha, counts, converter id |
| — (new) | 3+2 | Collection 6 | metadata / abstract / manifest / object-table index / object-table ledger | — | Per DESIGN §2 + LAYER2 §4.1; manifest carries `corpus:research` declaration + corpus checksum (xxh3-128 over the corpus with the checksum line excluded, per LAYER2 §1.3) |

Chapter §1 eras (all `@delta`, distinguished by `tracker-class:`):
Paper 001 (Ch.2, 6 scrolls, pre-delta seed form, no author check);
Papers 002–005 (Ch.3–6, 3–4 scrolls, compressed delta); Studies
S001–S003 (Ch.7–9, 2 scrolls, no questions scroll, no author check);
Papers 006–012 (Ch.10, 11, 15–19, 6 scrolls incl. x.1.6 author check);
Studies S004–S006 (Ch.12–14, 3 scrolls incl. x.1.3 author check, still
no x.2.2 — their questions live in x.2.1; corner C7).

## 2. L2 addressing for the tracker

Work reference: `px2:corpus:research` (declared name, self-asserted,
labelled as such in the manifest per P10). Examples the scheme must
resolve inside this corpus:

- `px2:corpus:research#concept:onsager-correction` → Body 1.2.113
- `px2:corpus:research#bibentry:arxiv-2611-11959` → Coll. 2, 1.1.18 (slug form: the arXiv dot becomes a hyphen — L2 slugs are `[a-z0-9-]`, a fact the first converter run violated and the validator caught)
- `px2:corpus:research#question:q54` → Body 19.2.2 (the scroll that
  *defines* Q54; questions are contained objects, §C7)
- `px2:corpus:research#foundation:cone` → Body 1.3.127

Keys are minted deterministically by the converter from titles
(slugified, collisions suffixed in coordinate order) and recorded both
as `key:` lines on the scrolls and in the Collection 6 object table
(index = derived, ledger = the initial minting record). Cross-file
warrant range (LAYER2 §2) is exercised in-corpus: `attributed` claims
cite their source work as `px2:corpus:research#bibentry:arxiv-…`.

## 3. MVO standings → warrant edges (amended P11)

The registry assigns every scroll exactly one (status, basis):
True 212 (187 stipulation, 25 verified), Unknown 217 (184 attributed,
19 synthesis, 12 open, 2 estimate), False 0, Fiction 0. Per P11 there
is **no status field** in the conversion. Each scroll's basis becomes
warrant edge(s); the standing a reader sees is a *view* computed by
the Collection 4 policy scroll (stipulation/verified → True;
attributed/synthesis/open/estimate → Unknown; a future `refutation`
edge → False; `fiction-device` → Fiction). The full registry —
claim paraphrase, basis, evidence text — is preserved verbatim as
the Collection 5 supplement, so no MVO information exists *only* as
an edge kind.

| MVO basis (count) | Warrant edge in conversion | Fidelity |
|---|---|---|
| stipulation (187) | `warrant: stipulation asserted-by tracker basis mvo:stipulation` | Exact — P11 has the kind |
| verified (25) | `warrant: citation <evidence scrolls named in the registry evidence, else the source index> asserted-by emise basis mvo:verified` | **Approximate** — P11 has no "checks-run" kind; `formal-proof` would overclaim, `measurement` wants data+code targets. The receipt text survives in the supplement, not the edge. Corner C10 |
| attributed (184) | `warrant: citation px2:corpus:research#bibentry:arxiv-<id>` (or the chapter lead when the evidence names no arXiv id) `asserted-by emise basis mvo:attributed` | Near-exact — citation to the corpus's own bibliography entry is DESIGN §3's citation semantics |
| synthesis (19) | `warrant: citation <own chapter lead> asserted-by emise basis mvo:synthesis` | **Approximate** — synthesis is an inference over sources, not a citation of one; the edge understates the inferential step. Corner C10 |
| open (12) | *no edge* — the scrolls are the question registers (role `@question`); standing lives in the supplement + policy view | **No P11 kind exists** for "this is an open question". Corner C7/C10 |
| estimate (2) | `warrant: measurement <ledger scroll> <charter scroll> asserted-by emise basis mvo:estimate` | Approximate — the Oracle is a judgement over a computed series, not a measurement with a code scroll |
| refuted (0) | would be `warrant: refutation <target>` | Exact, unexercised — no instance exists to convert |
| construction (0) | would be `warrant: fiction-device` | Approximate, unexercised — MVO `construction` is broader than P11's narrative device |

## 4. Tooling inventory — what depends on the current form

| Tool | Assumption it makes | Phextura-world need |
|---|---|---|
| `build_research_phext.py` (SCROLLS list of (advance, text) pairs; writes + auto-commits) | The corpus *is* a Python literal; coordinates are implicit in delimiter advances; one editor (the builder) | A phextura builder that assembles scrolls *by coordinate* from per-class sources, emits headers/keys/edges mechanically, and never auto-commits a live file without the operator |
| `audit_singular.py` + `check_singular.py` | Runs over the built phext's prose; names/coined lists are side files | Must run over Body prose *excluding* header lines (role/key/warrant lines are not Singular prose); header vocabulary needs its own lint |
| `epistemic/extract_registry.py` (EXPECTED_SHA pin; kind defaults by coordinate class + OVERRIDES; emits registry.json + RegistryData.lean) | One entry per scroll, coordinate classes stable, §4 lists exclude §4's own scrolls | In phextura the registry should be *derived from the warrant edges + policy* (the supplement becomes an output, not an input); OVERRIDES become edge-editing at the scroll. The Lean instance proof survives unchanged in form — it proves the derived registry accurate — but its generator must read edges, not coordinate classes |
| `epistemic/regen_section4.py` | §4 scrolls are rendered from registry.json | §4 becomes a render of the derived registry (same job, new source); or §4 is retired as a view and readers use the supplement — a Will-level call, flagged |
| `~/workspace/phext/parse_phext.py` | None — generic phext | Reused as-is by converter + validator (it is the L1 reader) |
| Thirst cron + rd-tracker skill workflow | Ingestion = edit SCROLLS, rebuild, re-extract registry, redraw §4, rebuild Lean, update areas/detection | Ingestion = a *transaction* (inserts/replaces at coordinates + edge minting + derived-scroll regeneration), which is exactly what Phase 2 replays for Paper 012 |
| mastery.phext journal | Separate corpus, per-paper entries | Unchanged; a phextura tracker could cite mastery entries by L2 once mastery is L2-enabled (out of scope here) |

## 5. Named lossy corners (nothing below is silently absorbed)

- **C1 — Multi-claim scrolls.** 55/130 concept titles and most
  foundations bundle several terms/claims under one MVO standing.
  Conversion keeps one block per scroll (splitting would renumber
  concepts, break the NI denominator, and void the Lean registry's
  1-entry-per-scroll invariant) — so one warrant set covers several
  claims, re-creating at block level the granularity MVO accepted at
  scroll level. Named, not solved.
- **C2 — §4 is a generated view, converted as content.** The converted
  §4 scrolls duplicate the supplement's data and *will* drift unless
  §4 is regenerated from the derived registry at every ingestion
  (the regen job above). Converting them as authored prose would be
  a silent lie; they are converted as data with their generated
  nature stated in the conversion record.
- **C3 — Builds-on chains.** 106 foundation scrolls carry ordered
  "Builds on" dependency chains (the level-zero DAG). No warrant
  kind or role expresses prerequisite order; the chains survive as
  prose + short-ref expansions, not as a machine-walkable DAG.
- **C4 — Ledgers are time series in single scrolls.** Oracle ledger,
  detection list, and 1.5.3's per-drawing counts keep their history
  *inside* one scroll each. Phextura has no series type; splitting
  would destroy the single-series identity the charter relies on.
  Kept whole, as `@ledger` data.
- **C5 — The narrative is rewritten in place.** Rule 4 rewrites
  1.1.2 after every paper; prior versions exist only in git. P1/P10
  want edition mapping; the conversion records the *current* edition
  only. A phextura-native tracker should emit a mapping/edition
  record per ingestion — Phase 2's replay ledger is the first one.
- **C6 — The charter has no phextura genre.** Rules for keeping a
  corpus are not metadata in DESIGN's sense; `@charter` is an
  extension role, and the charter's own standing (stipulation) is
  carried by its warrant edge.
- **C7 — Questions have name-identity only.** Q1–Q56 are cited by
  number everywhere, defined inside cumulative registers (papers'
  x.2.2; studies' Q29–Q39 inside x.2.1 synthesis scrolls), and each
  register mixes new definitions with status notes on old questions
  ("Q16 — informed an eighth time"). Conversion keys each question
  to its *defining* scroll (contained object, multiple `key:` lines
  on one scroll) — resolution lands on the register, not on a
  question-shaped block. Splitting questions into blocks is the
  single largest structural change a v2 conversion could make.
- **C8 — Standoff scrolls are curricula.** Their content is an
  *ordered* reading list of foundations; order is the meaning.
  No edge kind expresses prerequisite-reading-order (`citation`
  would be wrong). They convert as `@standoff` data, order intact,
  machine semantics nil.
- **C9 — Bibliography is semi-structured here too.** The source
  index is prose; Coll. 2 entries are generated with field lines
  where extractable and a `text:` line always (DESIGN §4's rule,
  learned from demo friction F5). Author identity across entries
  is not resolved (DESIGN §4's stated non-goal).
- **C10 — Two MVO bases have no P11 kind, two more only approximate
  ones.** `verified` (receipts of checks run) and `open` have no
  warrant kind; `synthesis` and `estimate` map only approximately
  (table in §3). The design gap is in phextura, not the tracker:
  P11's kind list lacks a *receipt-of-check* kind. Flagged for the
  design as conversion friction F-conv-1.
- **C11 — Reference rewriting is heuristic.** The corpus's working
  style is short refs (858 parenthetical), ranges (`1.2.124-130`),
  name refs ("Paper 001, §§2.1-2.2" — the *external* paper's own
  sections, never rewritten), Q-numbers, cluster letters. The
  converter expands only triples that name an existing target
  scroll; name/section refs stay prose. A residue of triples that
  are *not* tracker refs but coincide with a scroll coordinate
  cannot be excluded mechanically — counted and reported, not
  pretended away.
- **C12 — False/Fiction scaffolding.** 1.4.3 and 1.4.5 are
  meaningful *because* they are empty and pre-built. As `@registry`
  scrolls they keep their text; the standing they scaffold is a
  policy-view fact, not anything the blocks themselves assert.

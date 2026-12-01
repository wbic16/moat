# R&D Tracker

Seeded 2026-11-05 in side chat 882e61bb-bc22-4eeb-9e7b-69defff15c8e.
Will posts random arXiv links; Emise weaves each into research.phext —
one de-duplicated scientific world-model.

- `research.phext` — the world-model (191 scrolls after Paper 005 + level-zero build + Singular rewrite +
  Studies S001-S003, 2026-11-06;
  sha256 d80330314d4185da934cbe341efa6c836ba4ef8ec984bdeb0499251cd1b73ccc)
- SINGULAR (charter rule 10, Will 2026-11-06): every word passes the
  Singular checker as (a) an archive word, (b) a declared name
  (singular-names.txt), or (c) a coined word with a Singular-written
  definition scroll in the Defined Words register (1.3.46–1.3.72;
  26 words, each verified pure). Audit: `python3 audit_singular.py`
  → residual must be 0. All other words are expanded / written around.
- COMMITS (charter rule 11, Will 2026-11-06): this directory is a git
  repo; the builder auto-commits every iteration of research.phext.
- LEVEL-ZERO (charter rule 9, Will 2026-11-06): all knowledge at idiot
  level — Foundations layer at 1.3.x (44 plain definitions, dependency-
  ordered, bottoming out at everyday language); definitions never
  inlined; each paper chapter carries a Section-3 standoff reference
  companion (coordinate hyperlinks, in reading order)
- Research Oracle progress (scroll 1.1.4): ~25% after Paper 005
  (Paper 005 Novelty Index 0.15 by count, axis-opening — new field)
- Restructure/compression (charter rule 8, Will 2026-11-06): PASS #1
  executed with Paper 005 — 39 concepts reviewed, 0 merges/splits,
  concept map added at 1.1.5; next pass due Paper 010 or 60 concepts
- `build_research_phext.py` — generator; edit SCROLLS there and re-run
  (coordinates verified with ~/workspace/phext/parse_phext.py)
- `research.index.json` — coordinate index (regenerated on parse)

Paper 001: arXiv:2611.05417 'Organizing Intelligence' (Imas, Koh, Legg).
Paper 002: arXiv:2611.00463 'Exo' (Krentsel et al.) — ingested as a DELTA
per charter rule 6 (Will, 2026-11-06): each new paper is compressed to
only what's new/revised/confirmed/contradicted vs the current model.
Paper 003: arXiv:2604.03136 'StoryScope' (Russell et al., COLM 2026) —
delta: 5 new concepts (1.2.24–1.2.28), 2 scrolls revised, NI 0.21.
Paper 004: arXiv:2410.19225 'Hierarchical Mixture of Experts' (Li et al.,
UCLA, AAAI 2025) — delta: 5 new concepts (1.2.29–1.2.33), 2 scrolls
revised, NI 0.18.
Paper 005: arXiv:2611.06949 'Braided Multisections and Akhmedov's Fake
Quadrics' (Akhmedov, math.GT) — delta: 6 new concepts (1.2.34–1.2.39,
topology annex), 0 scrolls revised, NI 0.15, axis-opening (new field).

- SOURCE STUDIES (charter rule 12): a book/site Will directs Emise to
  study is distilled as a study chapter (Ch.7 = S001, MiniLean4), not a
  paper: concepts join §2 (cluster F, 1.2.40–1.2.47), foundations and
  coinages extend §3 (1.3.73–1.3.80), and the Research Oracle does not
  move (no NI for studies).
- S002 = Aeneas (Ch.8; cluster G, 1.2.48–1.2.52: verification by
  translation, backward functions, LLBC, failure as a value, symbolic
  borrow-checking). S003 = h5i (Ch.9; cluster H, 1.2.53–1.2.56:
  framework kernel/shell, receipt-before-bytes, mutation-tested
  proofs, fail-closed boxes). Studies: ~/workspace/aeneas-study/STUDY.md,
  ~/workspace/h5i-repo-study/STUDY.md. 56 canonical concepts — the
  60-concept restructuring trigger (rule 8) is 4 away.

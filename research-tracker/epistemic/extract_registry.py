#!/usr/bin/env python3
"""Extract the epistemic registry of research.phext (MOAT Minimum Viable Oracle).

Parses the BUILT research.phext (never the builder source), asserts its
SHA-256, enumerates every scroll in order, and classifies each claim-bearing
scroll with exactly one status (True/False/Unknown/Fiction) and one basis
code, per the minimum-viable-oracle skill:

  stipulation -> True     verified -> True      refuted   -> False
  attributed  -> Unknown  open     -> Unknown   synthesis -> Unknown
  estimate    -> Unknown  construction -> Fiction

Classification = kind defaults (from the scroll's coordinate class and
heading) + the OVERRIDES table below, where judgement overrides a default.
Emits registry.json and RegistryData.lean next to this script, and prints
the totality check (scrolls == entries) and counts by status and basis.

Run: python3 extract_registry.py [path-to-research.phext]
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/workspace/phext"))
from parse_phext import parse  # noqa: E402

EXPECTED_SHA = "5930c43c664a7ac5f02ae402aeaeaab26343dee07acbd18efbaecb61a7e0ec09"
HERE = os.path.dirname(os.path.abspath(__file__))

STATUS_OF_BASIS = {
    "stipulation": "True",
    "verified": "True",
    "refuted": "False",
    "attributed": "Unknown",
    "open": "Unknown",
    "synthesis": "Unknown",
    "estimate": "Unknown",
    "construction": "Fiction",
}

# ---------------------------------------------------------------------------
# OVERRIDES: coordinate -> (status, basis, reason).
# This table is where judgement lives; it is reviewed at every MVO pass.
# Each entry here differs from the kind default the scroll would otherwise
# take. (Judgement calls that CONFIRM a default after reading the content --
# paper lead scrolls, the Paper 001 worked example, cluster F concepts --
# are documented in the extraction report, not here, because the default
# already gives the right answer for them.)
# ---------------------------------------------------------------------------
OVERRIDES = {
    "1.1.1/1.1.1/7.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "Emise's own measurements of MiniLean4 (kernel 1,398 lines of Rust; "
        "whole system 2,219 lines; 25/25 tests pass; 5 example scripts run), "
        "run 2026-11-06, not taken from the book.",
    ),
    "1.1.1/1.1.1/8.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "Emise's own measurements of the Aeneas repo (translator 77,012 lines "
        "of OCaml; Lean backend 275 files / 49,782 lines; Charon pin), "
        "measured 2026-11-06, not taken from the repo's docs.",
    ),
    "1.1.1/1.1.1/10.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-07: the paper's reference list read in full; "
        "full text scanned for the phext signature terms (no hits); web "
        "search for the lead authors with phext (no tie); Will's Twitter "
        "archive searched for all twelve surnames (no author found).",
    ),
    "1.1.1/1.1.1/11.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-07: the paper's reference list (49 entries) "
        "read in full (no phext-origin writing); full text scanned for the "
        "phext signature terms (no hits); web searched for the authors and "
        "for Zyphra with phext (no tie); Will's Twitter archive searched "
        "for all six surnames (no author found; the only string hits were "
        "'dawes' inside the handle @rockhardawesome, an artifact).",
    ),
    "1.1.1/1.1.1/15.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-09: the paper's 45 references read in full "
        "(no phext-origin writing); full text scanned for the phext "
        "signature terms (no hits); web searched for both authors (MIT "
        "mathematics pages) and for their names with phext (no tie); "
        "Will's Twitter archive searched for both surnames (no author "
        "found).",
    ),
    "1.1.1/1.1.1/9.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "Emise's own measurements of the h5i workspace (26 crates; 150,666 "
        "Rust lines; 47,083 Lean lines; h5i-error + h5i-wire built locally, "
        "46/46 tests pass), measured 2026-11-06.",
    ),
    "1.1.1/1.1.1/12.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "the article read in full (2026-11-08); the shellcode byte string "
        "counted from the printed text (45 characters of code and string, "
        "46 bytes with the C string's ending zero byte — the article's own "
        "stated total); the worked runs read against the mechanics (the "
        "0x41414141 return address of example2; the +8 skip of example3; "
        "offset 1564 in the printed exploit2 run; first-try success of "
        "the 612-byte exploit3 string against the 512-byte buffer).",
    ),
    "1.1.1/1.1.1/25.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "Emise's own recomputations of the headline claim from the run "
        "records in git, run 2026-11-12 with the benchmark's own measure "
        "(the share learned: all nine harness cells between -0.15 and "
        "+0.04, every interval holding zero; the program library 0.49 / "
        "0.60 / 0.62) and of the frozen tests (the program library saved "
        "0.54 / 0.77 / 0.73 on the seen test; the harnesses within noise "
        "of zero in all eighteen cells), each meeting the printed table "
        "of the paper at its printed precision.",
    ),
    "1.1.1/1.1.1/25.1.3": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-12: the whole text of the repository "
        "searched by machine for the signature terms (no hit); the "
        "reference list of the paper read in full (no work of Will's in "
        "it); web searched for the author with phext (no tie); Will's "
        "Twitter archive searched in full for the author and his house "
        "(no hit).",
    ),
    "1.1.1/1.1.1/26.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "Emise's own reading of the post entire and of the game in its "
        "core code, 2026-11-13 — the recipe table counted from the code, "
        "the registry of sorts read, the Lean emitters read (the goal not "
        "yet crafted set down as a sorry; the whole proof offered for "
        "taking down as a .lean file that, in the words of the page, "
        "compiles on its own), the note of the matcher read, and the "
        "design note of the bench read; and Restructure Pass #10, fallen "
        "due at the crossing of 200 concepts inside this taking-in, run "
        "and logged at 1.1.5.",
    ),
    "1.1.1/1.1.1/26.1.3": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-13: the whole text of the post and of the "
        "core of the game (grimoire.js) searched by machine for the "
        "signature terms (no hit; the word scrolls stands once in the "
        "post, as fantasy dress for expressions, a common word in an "
        "unrelated sense); the links of the post read (its own only); "
        "web searched for the author with phext (no tie); Will's Twitter "
        "archive searched in full for the author (three hits on the bare "
        "name: a news note of 2015, a jest of 2024, and an acronym of "
        "Will's own coinage, TAOPDD, which is not the man).",
    ),
    "1.1.1/1.1.1/1.5.5": (
        "True",
        "verified",
        "The path area (charter rule 16): every entry was checked line "
        "by line in Restructure Pass #4 (2026-11-08) against this "
        "phext's own records — the source index (1.1.3) for order, "
        "dates, titles and chapters, the Oracle ledger (1.1.4) for "
        "Novelty Index, axis flags and Oracle progress, and the "
        "concept map (1.1.5) for the passes. The Oracle progress "
        "figures it carries are the ledger's estimates, quoted as such.",
    ),
    "1.1.1/1.1.1/1.5.6": (
        "True",
        "verified",
        "The researchers area (charter rule 16): every name and work "
        "was checked in Restructure Pass #4 (2026-11-08) against the "
        "source index (1.1.3) and the chapter source records, and "
        "every author-check standing against the check scrolls "
        "themselves (10.1.6, 11.1.6, 12.1.3). Entries for works taken "
        "in before charter rule 15 stood are marked not checked, as "
        "the record holds them; no verdict is carried for a check "
        "that was never run.",
    ),
    "1.1.1/1.1.1/12.1.3": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-08: the issue date verified against the "
        "title page of Phrack 49 (8 November 1996, ISSN 1068-1035), which "
        "settles the prior-art direction by the calendar; full text scanned "
        "for the phext signature terms (no hits); web searched for the "
        "author with phext (no tie); Will's Twitter archive searched for "
        "the handle and the magazine's name (no Phrack and no Aleph One; "
        "the only 'aleph' hits are string artifacts and other people).",
    ),
    "1.1.1/1.1.1/13.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "Emise's own counts of the Astryx tree, taken two ways (the host's "
        "index of the head, 11,696 entries; and the opened copy, 10,329 "
        "files) — packages 9; core part folders 122, flagship parts 100, "
        "110 with a document file; part files 319; themes 8 (7 shipped, 1 "
        "fixture); test files 2,651; lint rules 38; spec records 82 — and "
        "the README claims read against those counts, 2026-11-09.",
    ),
    "1.1.1/1.1.1/14.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "Emise's own counts of the TinyTorch tree and sources (1,366 files; "
        "45,533 module-source lines; 239 solution regions, 54 core, 976 core "
        "lines) and her own run of the workflow for module 01 on both paths "
        "(exercise start clearing exactly 3 places, tests failing as made; "
        "default start whole; the complete gate passing, export written, "
        "integration 10 of 10, the sequence guard shown), 2026-11-09.",
    ),
    "1.1.1/1.1.1/14.1.3": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-09: the whole text of the taken-down tree "
        "searched (1,366 files; no hit for any signature term; 'scroll' "
        "only as web-page scrolling); web searched for TinyTorch and the "
        "ML Systems Book with phext (no tie); Will's Twitter archive "
        "searched for the work's names and handles (no author found; the "
        "'reddi' hits are 'Reddit').",
    ),
    "1.1.1/1.1.1/13.1.3": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-09: the whole text of the tree searched "
        "(10,329 files; no hit for any signature term); every path of the "
        "head searched (no hits); web searched for Astryx and Meta with "
        "phext (no tie); Will's Twitter archive searched for astryx and "
        "the makers' handles (no author found; the one 'Zhang' hit is a "
        "string artifact).",
    ),
    "1.1.1/1.1.1/16.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-09: all 21 references read in full (the "
        "segment-dynamics line and the authors' own growing line; no "
        "phext-origin writing among them); the whole HTML text searched "
        "for the signature terms phext, Bickford, scroll, exocortex, "
        "Mirrorborn (zero hits); web searched for the authors with phext "
        "(no tie); Will's Twitter archive searched for the five surnames "
        "(Crespo, Vidarte, Zapata and Abdrabou absent; Martinez too "
        "common a name for its hits to carry weight).",
    ),
    "1.1.1/1.1.1/17.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-09: all 40 references read in full (the "
        "off-policy evaluation, semiparametrics and state-evolution lines; "
        "no phext-origin writing among them); the whole HTML text read in "
        "full and searched for the signature terms phext, Bickford, "
        "scroll, exocortex, Mirrorborn (zero hits); web searched for the "
        "authors with phext (no tie — Jain's own page at the University "
        "of Washington names this paper's line as his current work; "
        "Braun at RIKEN AIP in Imaizumi's team; Imaizumi at Tokyo, RIKEN "
        "and Kyoto, the senior name of the line); Will's Twitter archive "
        "searched for imaizumi, saksham, guillaume braun, off-policy, "
        "onsager, doubly robust (no hits).",
    ),
    "1.1.1/1.1.1/18.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-09: all 78 references read in full (the "
        "symbolic-cognition canon, the authors' own H-ARC, the old bug "
        "literature, Simon for satisficing; no phext-origin writing among "
        "them); the whole HTML text searched for the signature terms "
        "phext, Bickford, scroll, Exocortex, Mirrorborn (zero hits); web "
        "searched for the authors with phext (no tie); Will's Twitter "
        "archive searched for legris, gureckis, mondorf, jagadish, "
        "brenden, satisficing, program induction, Abstraction and "
        "Reasoning (no hits).",
    ),
    "1.1.1/1.1.1/19.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-10: the paper's 40 references read in full "
        "(no phext-origin writing among them); the whole HTML text searched "
        "for the signature terms phext, scroll, coordinate addressing, "
        "Exocortex (no hits in the phext sense — 'coordinate' only in the "
        "standard sense of the field); the frame's provenance traced to "
        "the author's 2026 thesis (Institut polytechnique de Paris) and "
        "joint papers with Lecué; web searched for the author with phext "
        "(no tie).",
    ),
    "1.1.1/1.1.1/22.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-11: the reference list read in full (the "
        "statistical-mechanics, econophysics and quantitative-linguistics "
        "lineage -- Pareto, Zipf, the condensation literature, and the "
        "authors' own dated program; no phext-origin writing among them); "
        "the whole HTML text read in full and searched for the signature "
        "terms phext, Bickford, scroll, exocortex, Mirrorborn (zero hits; "
        "the word token occurs four times, in the language-model sense "
        "only); web searched for the authors and for their program with "
        "phext (no tie; the program's own history found, including the "
        "public correction of an earlier claim by Kottos and Shapiro); "
        "Will's Twitter archive searched for both surnames (no author "
        "found; the three 'dima' string hits are a school name, a "
        "programmer's surname, and a stranger's handle).",
    ),
    "1.1.1/1.1.1/21.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-11: all 61 references read in full (the "
        "Lean and automated-theorem-proving lineage -- DeepSeek-Prover, "
        "AlphaGeometry, Goedel-Prover among them; no phext-origin writing "
        "among them); the whole HTML text read in full and searched for "
        "the signature terms phext, Bickford, scroll, exocortex, "
        "Mirrorborn (zero hits in the phext sense; the word coordinate "
        "never occurs); the construction compared (no addressing scheme "
        "of any kind; the paper's movement, natural language to Lean, is "
        "the opposite of phext's); web searched for the authors and for "
        "Harmonic with phext (no tie); Will's Twitter archive searched "
        "for all twenty-two family names (hits only as parts of longer "
        "handles and words; the follower and following files hold only "
        "account numbers and cannot be searched by name).",
    ),
    "1.1.1/1.1.1/20.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-11: all 26 references read in full (the "
        "standing literature of cross-validation — Stone, Geisser, Efron, "
        "Bengio and Grandvalet, Austern and Zhou among them; no phext-origin "
        "writing among them); the whole HTML text read in full and searched "
        "for the signature terms phext, Bickford, scroll, exocortex, "
        "Mirrorborn (zero hits); web searched for the authors with phext "
        "(no tie); Will's Twitter archive searched in full (29,539 tweets) "
        "for both authors (no mention).",
    ),
    "1.1.1/1.1.1/23.1.3": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-11: the full text of the three essays "
        "read entire and searched for the signature terms phext, "
        "Bickford, Mirrorborn, exocortex, Sentient Bill, CYOA, SBOR "
        "(no hits; 'correspondence' and 'category' stand in them as "
        "the common words of the field they report); web searched for "
        "the author's name with phext (no tie); Will's Twitter archive "
        "searched (the author's account stands in it — four retweets "
        "by Will of the author's posts, 2012-2013, and one reply by "
        "Will to the author, 2013-03-03 — the attention one way, from "
        "reader to author, ending a decade before phext's published form).",
    ),
    "1.1.1/1.1.1/27.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-13: the full text of the document read "
        "entire, references included, and searched for the signature "
        "terms phext, Bickford, Mirrorborn, Exocortex, Sentient Bill, "
        "CYOA, SBOR (zero hits; 'scroll' zero hits; the word coordinate "
        "stands only in its elliptic-curve sense); the paper's "
        "constructions stand on dated public prior art named in its own "
        "reference list (Sail, an earlier Lean semantics of a fragment "
        "of the same instruction set, SSProve); web searched for the "
        "paper and its authors with phext (no tie — the laboratory's own "
        "announcement and trade-press coverage only); Will's Twitter "
        "archive searched in full (29,539 tweets) for all nine authors "
        "(no mention of any of the nine; the one string hit on chaudhuri "
        "is another man of that name, followed for other reasons).",
    ),
    "1.1.1/1.1.1/24.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-12: the full text read entire and searched "
        "for the signature terms phext, scroll, Exocortex, Mirrorborn, "
        "Bickford, phextura, Sentient Bill (zero hits; the word coordinate "
        "stands ten times, each time in its ordinary sense of choices and "
        "changes of coordinates); the reference list read whole (the "
        "literature of the gravity field, from Schroedinger 1945 to the "
        "teleparallel books; no work of Will's in it); the paper dated "
        "March 2019, its program carried by the trio's own dated works of "
        "2016-2018, before the public life of phext; web searched for the "
        "authors with phext (no tie); Will's Twitter archive searched in "
        "full (29,539 tweets) for the three names (no mention of Beltran "
        "Jimenez, of Koivisto, or of Lavinia Heisenberg; the one hit on "
        "the bare surname is a jest about a television device, addressed "
        "to another man).",
    ),
    "1.1.1/1.1.1/28.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN section: "
        "the quotation of Paper 017 in note 17 of the essay checked "
        "against the text of Paper 017 as the tracker holds it "
        "(p017-temp/paper.txt, lines 1666-1667) and found exact; the "
        "counts the essay states (almost forty gaps, some twelve hundred "
        "lines of C, two milestones, four open questions) read against "
        "the essay's own text, 2026-11-13.",
    ),
    "1.1.1/1.1.1/28.1.3": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own "
        "checks run at intake, 2026-11-13: the whole text of the essay "
        "searched by machine for phext, phextura, Bickford, Mirrorborn, "
        "Exocortex, SBOR, CYOA and the word scroll (no hit on any); the "
        "references read (the field's own line; no work of Will's among "
        "them); web searched for the house with phext (no tie; the "
        "record returned is the house's own — Gauss, the Veritas "
        "fellowships, coverage of the release — with one adjacency "
        "between studied houses: the author of Study S009 among the "
        "holders of its fellowships); Will's Twitter archive searched "
        "in full (29,539 tweets) for math.inc, Memarian, Sewell, "
        "Lamport, Cerberus, WireGuard, Galois (no hit on any).",
    ),
    "1.1.1/1.1.1/35.1.2": (
        "True",
        "verified",
        "Study distillation whose content is the method of the post, "
        "drawn from the post read entire on its own page by Emise at "
        "the study, 2026-11-15: the tree of states and the rewind, "
        "the value function and the tactics, the steering of luck by "
        "the held entropy and the zero-turn twiddle, the rhythm of "
        "the campaigns from the human hand to the loop with the LLM "
        "inside it, and the workload — each element standing in the "
        "text of the post, in its own terms.",
    ),
    "1.1.1/1.1.1/35.1.3": (
        "True",
        "verified",
        "Study worked core whose figures are those of the post, read "
        "against the data table of the post by Emise at the study, "
        "2026-11-15, and found exact: the four rows of roles sum to "
        "the All rows in both arms (100 + 85 + 95 + 99 = 379; 113 + "
        "110 + 111 + 114 = 448), and the rates, medians, p90 and "
        "fastest times stand as printed; the Baalzebub episode and "
        "the bugs of the game and of the harness as the post tells "
        "them, its code cited by file and line.",
    ),
    "1.1.1/1.1.1/35.1.4": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own "
        "checks run at intake, 2026-11-15: the post searched by "
        "machine for the terms of the house (no hit on any; the word "
        "coordinate absent; the word scroll six times, every one in "
        "the sense of the game); the archive of Will searched in "
        "full (29,539 tweets and 47,973 likes) for antithesis, "
        "nethack and will wilson (no hit on antithesis or the name; "
        "nethack twice, both on the game as a measure of machines — "
        "readership, not contact); web searched for the company "
        "with phext (no tie); the calendar read (the line of the "
        "company public from 2024; the game older than the house).",
    ),
    "1.1.1/1.1.1/35.1.5": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN "
        "section: the post read entire on its own page; its headline "
        "figures read against its own data table and found exact "
        "(the rows of roles summing to the All rows in both arms); "
        "the counts of the filing (seven concepts, no words coined, "
        "no foundations, seven scrolls of a chapter, 14 scrolls in "
        "all) read off the built phext, 2026-11-15.",
    ),
    "1.1.1/1.1.1/36.1.2": (
        "True",
        "verified",
        "Study distillation whose content is the mechanism of the "
        "repository, drawn from the About page and the search page "
        "read entire by Emise at the study, 2026-11-15: the two "
        "labels in the own words of the search page, their independence, "
        "the three automatic checks with a human moderator over "
        "them, the obvious-defect clause, the limits of the gate, "
        "and the facets of the search read as the design's own "
        "account of a deposit.",
    ),
    "1.1.1/1.1.1/36.1.3": (
        "True",
        "verified",
        "Study worked core whose counts were counted by Emise from "
        "the pages as read at the study, 2026-11-15: the page of "
        "all works states 1,061 works; the lists by month were "
        "counted as read (September 37, October 128, November at "
        "least 223 before the reading of the page ended, the "
        "identifiers seen reaching 2611.00496); the newest ten "
        "were counted exactly on both label axes and by subject; "
        "the two deposits were read on their own pages "
        "(2611.00496v1, ten pages, the abstract's own statement of "
        "its limit; 2611.00492v1, 81 pages, the sixteen certified "
        "inputs and the non-implication of the mass gap, as the "
        "work itself states them).",
    ),
    "1.1.1/1.1.1/36.1.4": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's "
        "own checks run at intake, 2026-11-15: the pages of the "
        "site read entire and searched for the terms of the house "
        "(no hit on any; the word phext absent); the web searched "
        "for the operator with phext (no tie; the return is his "
        "own record); Will's archive searched in full (29,539 "
        "tweets and 47,973 likes) for antieau (no hit) and hexagon "
        "(three hits, every one the shape and every one before "
        "the repository); the calendar read (the foundation "
        "public and dated from August 2026; the name from Borges, "
        "by the announcement's own telling).",
    ),
    "1.1.1/1.1.1/36.1.5": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN "
        "section: the site read as the source record states; the "
        "counts of the worked core counted from the pages as read "
        "and stated as floors where the reading ended; the two "
        "deposits read on their own pages; the author check run "
        "as recorded; the counts of the filing (three concepts, "
        "no words coined, no foundations, seven scrolls of a "
        "chapter, ten scrolls in all) read off the built phext, "
        "2026-11-15.",
    ),
    "1.1.1/1.1.1/34.1.2": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the CHECKS RUN "
        "section: the book read entire in the recovered text (Watson's "
        "introduction, the fourteen chapters, the glossary scanned); "
        "the recovery itself checked (three samples against the page "
        "images, true English prose where the item's own text layer is "
        "corrupt); the page the link named (leaf 18) pinned from its "
        "image as page 5 of the introduction; the counts the filing "
        "states (seven concepts, three words coined, no foundations, "
        "Restructure Pass #14 at 280 concepts) read against the "
        "filing itself, 2026-11-14.",
    ),
    "1.1.1/1.1.1/34.1.3": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own "
        "checks run at intake, 2026-11-14: Will's Twitter archive "
        "searched in full (29,539 tweets and the likes) for "
        "vimalakirti, kumarajiva and burton watson (no hit on any; "
        "the Watson hits are IBM's machine and a jest); the recovered "
        "text of the book searched for the terms of the house (no "
        "hit; the word scroll once, in its ordinary sense); web "
        "searched for the translator with phext (no tie — the return "
        "was his bibliography and his life record); the calendar "
        "read (the translation of 406 and the English of 1997 both "
        "long before phext).",
    ),
    "1.1.1/1.1.1/29.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-13: the full text of arXiv:2611.17082 v1 "
        "read entire in its HTML form, its reference list included (no "
        "occurrence of phext, Exocortex, Mirrorborn, Bickford, or any term "
        "of Will's work); web searched for the author with phext (no tie — "
        "the return was his University of Luxembourg record in mathematical "
        "statistics); Will's Twitter archive searched in full for the "
        "author's surname (no occurrence).",
    ),
    "1.1.1/1.1.1/30.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-14: the full text of arXiv:2611.14543 v1 "
        "read entire in its HTML form, its reference list included (no "
        "occurrence of phext, phextura, Exocortex, Mirrorborn, Bickford, "
        "SBOR, CYOA, or scroll in the sense of Will's work; the word "
        "coordinate only in its ordinary mathematical sense); web searched "
        "for the author, Carlos Rito of the Universidade do Minho "
        "(CMAT-UTAD), with phext (no tie — the return was his record in "
        "algebraic geometry: surfaces of general type, a computation of "
        "singular Godeaux surfaces and of explicit fake quadrics — an "
        "adjacency of field to cluster E of this tracker, recorded in the "
        "scroll as adjacency, not a tie); Will's Twitter archive searched "
        "in full (29,539 tweets) for the surname rito as a word (no "
        "occurrence; the string stands only inside longer common words).",
    ),
    "1.1.1/1.1.1/31.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-14: the full text of arXiv:2611.14552 v1 "
        "read entire in its HTML form, its reference list included (no "
        "occurrence of phext, phextura, Exocortex, Mirrorborn, Bickford, "
        "SBOR, CYOA, scroll, or coordinate); web searched "
        "for the author, Benjamin Zayton of the University of Vienna "
        "(ERC project FORMALISM), with phext (no tie — the return was his "
        "record in the philosophy of logic: the theory of interpretations "
        "itself, the field of cluster S of this tracker, entered from its "
        "research side); Will's Twitter archive searched "
        "in full (29,539 tweets, with the likes and the messages) for the "
        "surname zayton (no occurrence).",
    ),
    "1.1.1/1.1.1/32.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own checks "
        "run at intake, 2026-11-14: the full text of arXiv:2611.16759 v1 "
        "read entire in its HTML form, its reference list included (no "
        "occurrence of phext, phextura, Exocortex, Mirrorborn, Bickford, "
        "SBOR, CYOA; the word scroll does not occur at all); web searched "
        "for the author, Malvin Gattinger of the ILLC, University of "
        "Amsterdam, with phext (no tie — the return was his record in "
        "modal logic: dynamic epistemic logic, model checking, and Lean "
        "formalization, including a verified proof of Craig interpolation "
        "for basic modal logic); Will's Twitter archive searched "
        "in full for the surname gattinger (no occurrence). One adjacency "
        "recorded in the scroll as adjacency, not a tie: the paper spends "
        "Aristotle, the prover of Paper 014, as a tool of its method, and "
        "its author is a co-author of the interpolation proof the paper "
        "bounds (its references [4] and [7]).",
    ),
    "1.1.1/1.1.1/1.2.330": (
        "True",
        "verified",
        "Paper 024's global-null counterexample, verified by the "
        "house's own recomputation at the taking-in (2026-11-17): "
        "the instance of Appendix F (n=5, m=2, q=4/5) recomputed "
        "from its per-cell laws through the paper's m=2 identity "
        "(Lemmas 86-87) in exact rational arithmetic, returning "
        "FDR = 393728107849/492032000000 exactly, total mass "
        "exactly 1, and E a(D) = E b(D) = 2/5 exactly. The kind "
        "default would file a paper's concept as attributed; this "
        "one's load-bearing claim was checked, not taken.",
    ),
    "1.1.1/1.1.1/1.2.418": (
        "True",
        "verified",
        "Paper 030's exact rational verification, verified in part by "
        "the house's own recomputation at the taking-in (2026-11-20): "
        "both final window comparisons of Appendix A recomputed in "
        "exact rational arithmetic (Python fractions), returning the "
        "printed differences 666324 and 47043858185 exactly, and four "
        "sampled direction-polynomial evaluations matching the paper's "
        "printed fractions to the digit. The kind default would file "
        "a paper's concept as attributed; this one's verified leg was "
        "checked, not taken.",
    ),
    "1.1.1/1.1.1/1.2.428": (
        "True",
        "verified",
        "Emise's own absence check, 2026-11-20: the sources skimmed "
        "for Study S016 (named at 48.1.1 — the text-to-SQL benchmarks "
        "and their error analyses, the dialect and repair studies, "
        "the comprehension literature) contain no benchmark of stored "
        "procedures, triggers, transactions, or side effects over "
        "time; the absence is scoped to that skim and filed as the "
        "study's own finding. The kind default would file a concept "
        "as attributed; this one's claim is the check itself.",
    ),
    "1.1.1/1.1.1/1.2.443": (
        "Unknown",
        "synthesis",
        "Emise's synthesis, marked [synthesis] in the scroll: the "
        "mapping of Will's read / analyze / improve onto the "
        "literature's own cuts (program model plus tracing; situation "
        "model; modification), with the tension stated — the "
        "literature does not draw three equal stages, and the filing "
        "keeps the cut as found.",
    ),
    "1.1.1/1.1.1/1.2.444": (
        "Unknown",
        "synthesis",
        "Emise's enumeration under charter rule 13, marked "
        "[synthesis] at its home (48.1.4): the implicit state machine "
        "of a query's life, drawn from the study's sources and the "
        "practice they describe.",
    ),
    "1.1.1/1.1.1/1.2.445": (
        "Unknown",
        "open",
        "The cost question of the tasking, filed open: the literature "
        "prices frequency and benchmark magnitude, not production "
        "cost; the deciding test design stands at 48.2.1 and the "
        "question in the register at Q153.",
    ),
    "1.1.1/1.1.1/1.2.446": (
        "Unknown",
        "synthesis",
        "Emise's synthesis, marked [synthesis] in the scroll: the "
        "fork-and-read-the-delta move of the test designed at 48.2.1 "
        "— the instrument named for Will's mechanism and reason "
        "claims (1.2.434, 1.2.435).",
    ),
    "1.1.1/1.1.1/48.1.6": (
        "True",
        "verified",
        "The author check for Study S016, run by Emise 2026-11-20 "
        "under charter rule 15 on four legs: the load-bearing source "
        "(BIRD) read entire and searched; the remaining sources as "
        "read; a web search for phext beside SQL returning Will's own "
        "work alone; and the Twitter archive searched for the study's "
        "distinctive family names, both hits checked and dismissed "
        "as namesakes. No author of the study names phext or Will in "
        "the work taken in.",
    ),
    "1.1.1/1.1.1/1.2.456": (
        "True",
        "verified",
        "Paper 031's headline total, verified by the house against the "
        "benchmark's own table at the taking-in (2026-11-20): the Large "
        "Text Compression Benchmark's table (updated 2026-11-19) lists "
        "tufazip v2 at payload 100,958,324 plus decompresser 4,430,029, "
        "total 105,388,353 — the post's printed split and sum exactly; "
        "the 0.843 bits-per-byte figure is the division of that verified "
        "total. The kind default would file a paper's concept as "
        "attributed; this one's verified leg was checked, not taken.",
    ),
    "1.1.1/1.1.1/49.1.6": (
        "True",
        "verified",
        "The author check for Paper 031, run by Emise 2026-11-20 under "
        "charter rule 15 on three legs: the post read entire, its text "
        "and its linked sources holding no phext term and no work of "
        "Will's; web searches joining the author's and the lab's names "
        "to phext returning his research record alone; and Will's "
        "Twitter archive searched entire for 'Tommy He' and 'tommyhe', "
        "neither occurring. Pages under the same name in other fields "
        "were not treated as the researcher's record.",
    ),
    "1.1.1/1.1.1/50.1.3": (
        "True",
        "verified",
        "The house's verification record for Paper 032, run by Emise "
        "2026-11-20: the artifact fetched entire to aletheia-core and "
        "hashed (the concatenated archive's SHA-256 recorded in the "
        "scroll); token scans over all 175,187 files (sorry, admit, "
        "axiom declarations, native_decide — zero each); the root "
        "files read entire and the tree searched for a local "
        "definition of RiemannHypothesis (none); Statements.lean "
        "compiled against the pinned mathlib and its four predicates "
        "printed in elaborated form, matching the statements as read; "
        "the full proof-cone build launched at the pinned toolchain "
        "and standing in progress in the scroll, its completion the "
        "named instrument for 1.2.460's step. The kind default would "
        "file a chapter's third scroll as attributed; this scroll's "
        "claims are the checks themselves, each with its receipt "
        "named.",
    ),
    "1.1.1/1.1.1/50.1.6": (
        "True",
        "verified",
        "The author check for Paper 032, run by Emise 2026-11-20 under "
        "charter rule 15 on three legs: the remark read entire and "
        "the artifact's 175,187 source files searched entire (no "
        "phext term — the single character match is the substring "
        "inside GraphExtend; no work of Will's in either); web "
        "searches joining the author's name to phext returning his "
        "research record and the day's reporting alone; and Will's "
        "Twitter archive searched entire for 'Alpoge' and 'Alpöge', "
        "neither occurring.",
    ),
    "1.1.1/1.1.1/51.1.3": (
        "True",
        "verified",
        "The house's check record for Paper 033, run by Emise "
        "2026-11-21: the draft fetched entire from the announcement's "
        "own link and hashed (SHA-256 e039d3f6... recorded in the "
        "scroll); the completeness census of its chapter 13 read "
        "entire (the main theorem absent, its statement a placeholder "
        "carrying the author's own notes, verbatim in the scroll; 17 "
        "unresolved reference marks and 2 Finish! notes counted "
        "across the text); and the Fatou computation against the "
        "section 1.4.3 uniform boundedness assertion, run by the "
        "house and agreeing with the two counterarguments published "
        "on the day of the release. The kind default would file a "
        "chapter's third scroll as attributed; this scroll's claims "
        "are the checks themselves, each with its receipt named.",
    ),
    "1.1.1/1.1.1/51.1.6": (
        "True",
        "verified",
        "The author check for Paper 033, run by Emise 2026-11-21 "
        "under charter rule 15 on three legs: the fetched draft "
        "searched entire (no occurrence of 'phext', 'exocortex' or "
        "'mirrorborn'; no work of Will's in it); web searches joining "
        "the author's name to phext returning his research record "
        "(Stanford PhD 2019 under Brian Conrad) and the day's "
        "reporting alone; and Will's Twitter archive searched entire "
        "for 'Masullo', not occurring.",
    ),
    "1.1.1/1.1.1/1.2.465": (
        "False",
        "refuted",
        "The completeness claim for the draft as released, refuted "
        "by the house's census at 51.1.3: the chapter assigned the "
        "main theorems on the zeros is one page; its Theorem "
        "13.3.1.2 carries no statement, its footnotes the author's "
        "own notes ('Insert statement'; 'State and prove the Main "
        "Theorems'); the deduction it exists to carry is not in the "
        "document. Failure kind: naive — an over-claim of "
        "completeness by an author who left the gap printed in his "
        "own footnotes, not a fabrication. The scope is the draft "
        "as released: the Generalized Riemann Hypothesis itself, "
        "the trace formula (1.2.466), and the programme (1.2.467) "
        "are not touched by this filing.",
    ),
    "1.1.1/1.1.1/1.2.468": (
        "False",
        "refuted",
        "The uniform boundedness assertion of the draft's section "
        "1.4.3, refuted by computation at 51.1.3: at F = Q, the "
        "trivial character, the real place, z = 2, the section "
        "1.4.2 family is nonnegative and converges pointwise to "
        "t^-2 on (1, 2); Fatou's lemma bounds the liminf of the "
        "integrals below by the integral of t^-5/2/(t-1) on (1, 2), "
        "which diverges; no common bound A exists. The house ran "
        "the computation itself; the same obstruction was published "
        "independently on the day of the release (Nielsen; "
        "Zeraoulia). Failure kind: naive — a load-bearing estimate "
        "asserted without the check that kills it.",
    ),
    "1.1.1/1.1.1/52.1.3": (
        "True",
        "verified",
        "The house's check record for Paper 034, run by Emise "
        "2026-11-21: the piece read entire in HTML form at its arXiv "
        "address; the worked examples recomputed (the divisor counts "
        "of 196 and 144 counted directly — 9 and 15, as printed; the "
        "ideal-gas pressure 5132.10 and its three conversions); every "
        "derived number of the results table recomputed from the "
        "printed per-role costs (the building multipliers of all "
        "eight sets as printed; the savings multipliers' implied "
        "cache costs rounding to the printed cache costs on all "
        "eight; the appendix role tables summing to their printed "
        "totals within rounding); the abstract's ranges and the "
        "discussion's five summary counts recounted against the "
        "table; and the two break-even counts (about 13, about 90) "
        "recomputed from the printed costs. The kind default would "
        "file a chapter's third scroll as attributed; this scroll's "
        "claims are the checks themselves, each with its receipt "
        "named.",
    ),
    "1.1.1/1.1.1/52.1.6": (
        "True",
        "verified",
        "The author check for Paper 034, run by Emise 2026-11-21 "
        "under charter rule 15 on four legs: the piece read entire "
        "and searched (no occurrence of 'phext', 'exocortex', "
        "'mirrorborn', 'Bickford', 'coordinate' or 'scroll'; its "
        "eighteen references read entire, no work of Will's cited "
        "or used); web searches joining the authors to phext "
        "returning the piece's own records and the days' commentary "
        "alone; Will's Twitter archive searched entire for the five "
        "surnames at the level of the text and again at the level "
        "of the bytes, no occurrence of any; and the construction "
        "compared against the dated record of Will's work "
        "(addressing by likeness over descriptions, the opposite "
        "pole from phext's fixed coordinates; no term, frame, or "
        "construction of Will's used, with or without naming).",
    ),
    "1.1.1/1.1.1/1.2.480": (
        "True",
        "verified",
        "The price shape of a cache: the paper's derived numbers "
        "recomputed by the house at 52.1.3 from its printed "
        "per-role costs and found as printed — the building and "
        "savings multipliers of all eight benchmark sets, the "
        "ranges the abstract states, and the break-even counts of "
        "about 13 and about 90. The scope of the filing is the "
        "arithmetic on the paper's printed figures; the figures "
        "themselves — the runs behind them and the prices charged — "
        "stand attributed at the chapter's other concepts.",
    ),
    "1.1.1/1.1.1/53.1.6": (
        "True",
        "verified",
        "The author check for Paper 035, run by Emise 2026-11-23 "
        "under charter rule 15: the paper read entire in HTML form "
        "and searched (no occurrence of 'phext', 'scroll', "
        "'coordinate addressing', 'Exocortex' or 'Mirrorborn'); "
        "its eighteen references read entire (the KPZ / Airy / "
        "Gaussian extreme-value literature throughout; no phext, "
        "CYOA, SBOR or Mirrorborn source); and the construction "
        "compared against the dated record of Will's work (the "
        "paper builds on the dated record it cites -- Sasamoto "
        "2005; Quastel & Remenik; Pu 2025; Ferrari & Liu 2024; "
        "Chen & Pu 2026 -- and no term, frame, or construction of "
        "Will's is used, with or without naming). The paper's one "
        "machine-assistance note is the authors' own acknowledgment "
        "of the use of ChatGPT, recorded as stated.",
    ),
    "1.1.1/1.1.1/54.1.6": (
        "True",
        "verified",
        "The author check for Paper 036, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML form "
        "and searched (no occurrence of 'phext', 'scroll', "
        "'coordinate addressing', 'Exocortex' or 'Mirrorborn'); "
        "its twenty references read entire (the representation-"
        "theory literature throughout; no phext, CYOA, SBOR or "
        "Mirrorborn source); the web searched for both authors "
        "and for their names with phext (no tie); Will's Twitter "
        "archive searched for both names (no author found); and "
        "the construction compared against the dated record of "
        "Will's work (the paper builds on the dated record it "
        "cites -- Casselman 1989; Hecht & Schmid; Hecht & Taylor; "
        "Li, Liu & Yu 2021; the authors' joint preprints CWYZ26 "
        "and WY26 -- and no term, frame, or construction of "
        "Will's is used, with or without naming). The paper's "
        "acknowledgment records the authors' own statements on "
        "AI assistance, recorded as stated.",
    ),
    "1.1.1/1.1.1/55.1.3": (
        "True",
        "verified",
        "The house verification for Paper 037, run by Emise "
        "2026-11-24: the release's data files downloaded from "
        "the repository and counted (tasks.csv 7,262 rows; level "
        "column 30/134/321/6,777; 6 domains, 34 fields, 318 "
        "subfields, 10 categories; work_activities.csv 140 rows; "
        "task_ratings.csv 26,803 rows; task_dimensions.csv 7,262 "
        "rows; substeps.csv.gz streamed at 90,583 data rows; "
        "researchers.csv 43,458 rows) -- every headline count of "
        "the release exact against its own files, as recorded at "
        "55.1.3.",
    ),
    "1.1.1/1.1.1/55.1.6": (
        "True",
        "verified",
        "The author check for Paper 037, run by Emise 2026-11-24 "
        "under charter rule 15: the repository's documentation "
        "and the site's text read entire and searched (no "
        "occurrence of 'phext', 'scroll', 'coordinate "
        "addressing', 'Exocortex', 'Mirrorborn', 'CYOA' or "
        "'SBOR', in the documents or the released data files); "
        "the web searched for both authors and for their names "
        "with phext (no tie; their public record is economics); "
        "Will's Twitter archive (download of 2026-11-21) searched "
        "for both names (neither author found); and the "
        "construction compared against the dated record of "
        "Will's work (SciNet descends from O*NET, OpenAlex, and "
        "the cited RL feasibility index -- no term, frame, or "
        "construction of Will's is used, with or without naming).",
    ),
    "1.1.1/1.1.1/56.1.3": (
        "True",
        "verified",
        "The house check for Paper 038, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables (every delta and mean delta of Tables "
        "1(a), 1(b), 3(b) and A6 exact at printed precision; "
        "Table A7's seven FLOP multipliers exact from their head "
        "and coda shares; Table A9's half-depth fractions 0.52 "
        "to 0.78 with removed shares 22.5% to 48.2%, as the "
        "abstract states; Appendix C.1's counts 6/10 and 9/10 as "
        "stated) -- the paper's claims agree with its tables at "
        "every point checked, bar the one caption overstatement "
        "recorded at 56.1.4, as recorded at 56.1.3.",
    ),
    "1.1.1/1.1.1/56.1.6": (
        "True",
        "verified",
        "The author check for Paper 038, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and searched (no occurrence of 'phext', 'scroll', "
        "'coordinate addressing', 'Exocortex', 'Mirrorborn', "
        "'CYOA' or 'SBOR'); its forty-four references read with "
        "it; the web searched for the authors and for their "
        "names with phext (no tie; their public record is "
        "machine learning research); Will's Twitter archive "
        "(download of 2026-11-21) searched for all eight names "
        "(no author found); and the construction compared "
        "against the dated record of Will's work (the paper "
        "descends from contrastive decoding, Li et al. 2023, and "
        "the looped Transformer line it cites -- no term, frame, "
        "or construction of Will's is used, with or without "
        "naming).",
    ),
    "1.1.1/1.1.1/57.1.3": (
        "True",
        "verified",
        "The house check for Paper 039, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables (Table 1's twelve CCD-over-Base gains "
        "all positive, +1.66 to +5.00; CCD against MTI eight "
        "wins, one tie, three losses; Table 2's printed deltas "
        "+2.92 and +2.49 exact; Table 3 eleven of twelve cells "
        "strictly above Base, none below; Section 3.4's means "
        "consistent as differences) -- the paper's claims agree "
        "with its tables at every point checked, bar the two "
        "prose loosenesses recorded at 57.1.4, as recorded at "
        "57.1.3.",
    ),
    "1.1.1/1.1.1/57.1.6": (
        "True",
        "verified",
        "The author check for Paper 039, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and searched (no occurrence of 'phext', 'scroll', "
        "'coordinate addressing', 'Exocortex', 'Mirrorborn', "
        "'CYOA' or 'SBOR' in the work); its references read with "
        "it; the web searched for the authors and for their "
        "names with phext (no tie; their public record is "
        "machine learning research at Peking University and the "
        "University of Edinburgh); Will's Twitter archive "
        "(download of 2026-11-21) searched for all seven names "
        "and the title (no author found); and the construction "
        "compared against the dated record of Will's work (the "
        "paper descends from contrastive decoding, Li et al. "
        "2023, DoLa and DeepConf, all cited -- no term, frame, "
        "or construction of Will's is used, with or without "
        "naming).",
    ),
    "1.1.1/1.1.1/58.1.3": (
        "True",
        "verified",
        "The house check for Paper 040, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables (Table 3 eight of thirteen deltas exact "
        "at printed precision, five off by exactly one displayed "
        "unit; Table 4 all eighteen deltas exact; Section 3.5's "
        "percentages consistent, 27/45 = 60.0%, 12/45 = 26.7%, "
        "39/45 = 86.7%; Table 9 eleven of fourteen exact, three "
        "off by 0.001; Appendix H three of five exact; Appendix "
        "I's overheads matching; the abstract's headlines "
        "matching their tables; Appendices B.1 and B.2 read, the "
        "telescoping sound and the blend re-derived) -- the "
        "paper's claims agree with its tables at every point "
        "checked, bar the framing tensions recorded at 58.1.4, "
        "as recorded at 58.1.3.",
    ),
    "1.1.1/1.1.1/58.1.6": (
        "True",
        "verified",
        "The author check for Paper 040, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and searched (no occurrence of 'phext', 'scroll', "
        "'coordinate addressing', 'Exocortex', 'Mirrorborn', "
        "'CYOA' or 'SBOR' in the work); its 102 references read "
        "with it; the web searched for the authors and for their "
        "names with phext (no tie; their public record is "
        "machine learning research at the University of Texas at "
        "Austin); Will's Twitter archive (download of 2026-11-21) "
        "searched for all five names and the title (no author "
        "found); and the construction compared against the dated "
        "record of Will's work (the paper descends from the "
        "universal and recurrent-depth Transformers and the "
        "latent-reasoning families, all cited -- no term, frame, "
        "or construction of Will's is used, with or without "
        "naming).",
    ),
    "1.1.1/1.1.1/50.1.7": (
        "True",
        "verified",
        "The Chapter 50 addendum, written by Emise 2026-11-24 in "
        "the taking-in of Paper 040: it records Will's ruling of "
        "2026-11-21 (22:19 CST) tightening the step for 1.2.460 "
        "-- True/verified only on independent-kernel checking of "
        "the five endpoints on a post-fix toolchain (4.36.0-class "
        "with nanoda and leanchecker-paranoid), not on the "
        "artifact's own Lean 4.33.1 build or axiom printout -- "
        "and the house's independent verification of the build "
        "leg's clean completion on 2026-11-23 (175,187 compiled "
        "objects matching the source count; Main.olean present "
        "and newest; a re-run of lake build Main completed "
        "successfully, exit 0; the five endpoints' axioms exactly "
        "[propext, Classical.choice, Quot.sound]). The claim "
        "1.2.460 itself is not moved by the addendum and stands "
        "attributed.",
    ),
    "1.1.1/1.1.1/59.1.3": (
        "True",
        "verified",
        "The house check for Paper 041, run by Emise 2026-11-24: "
        "the work's public record verified against the upstream "
        "reports themselves (leanprover/lean4 issue 16198 read "
        "entire -- the matcher compares literal expressions, so "
        "#eval, compiled code and the kernel agree on the wrong "
        "result; the tracker record shows it closed 2026-11-03, "
        "the day after filing; the SQLite forum thread "
        "9d039d4ca7 read entire -- drh confirmed and root-caused "
        "the bug the same day, dating it to at least February "
        "2014, fixed by a check-in that day; ocaml/ocaml issue "
        "15185 read -- crashes on 5.4.1 and 4.14.4 where the "
        "manual promises Match_failure, closed 2026-10-28; "
        "PostgreSQL BUG #19758 read entire -- the copyObject "
        "doubling mechanism and the depth-20 measurements as "
        "reported, the blog's ~100 GB point consistent under "
        "the report's doubling law) and the companion paper's "
        "arithmetic recomputed (open-loop 167, closed-loop 80, "
        "appendix decomposition 349 all exact; Table 1 dollars "
        "off by one in the rounding grain; the repository's "
        "case-study table counted at 26 systems and its Lean "
        "index at 25 bugs) -- as recorded at 59.1.3.",
    ),
    "1.1.1/1.1.1/59.1.6": (
        "True",
        "verified",
        "The author check for Paper 041, run by Emise 2026-11-24 "
        "under charter rule 15: the blog read entire and "
        "mechanically searched (no occurrence of 'phext'); the "
        "companion paper read entire in HTML form and searched "
        "(no 'phext', no 'Exocortex'); its forty references read "
        "with it; the web searched for the author and for his "
        "name with phext (no tie; his public record is "
        "property-based-testing research at Datadog); Will's "
        "Twitter archive (download of 2026-11-21) searched for "
        "the author and the work (no author found; the only "
        "'Keles' substrings belong to Vladimir Keleshev); and "
        "the construction compared against the dated record of "
        "Will's work (the paper descends from QuickCheck and the "
        "author's own programmable-PBT line, all cited -- no "
        "term, frame, or construction of Will's is used, with "
        "or without naming).",
    ),
    "1.1.1/1.1.1/60.1.3": (
        "True",
        "verified",
        "The house check for Paper 042, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables by script (Table 2's eighteen row "
        "averages recomputed under the caption's own rule -- "
        "seventeen exact at printed precision, the R = 4 row's "
        "cells averaging 35.7 against the printed 34.3, a "
        "difference of 1.4 points with its direction "
        "undetermined and nothing resting on it; the headline "
        "deltas exact -- SWE-bench Verified +21.4, Multi-SWE "
        "+17.0, the three-loop SWE-bench figure 15.4 below "
        "baseline; Table 4's five deltas all exact and its "
        "instruct row agreeing with Table 2's R = 2 row on the "
        "shared benchmarks; Section 4.3's single-digit "
        "loop-alone gains verified on the shared benchmarks; "
        "Table 3's output-shift and effective-rank maxima at "
        "loop 2 as marked, its step-size maximum at loop 4; "
        "Table 6's shares summing to 99.9, the rounding grain; "
        "Appendix B's configuration recomputing to about 7.2B "
        "parameters against the printed approximately 7B) -- "
        "as recorded at 60.1.3.",
    ),
    "1.1.1/1.1.1/60.1.6": (
        "True",
        "verified",
        "The author check for Paper 042, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and mechanically searched (no 'phext', 'scroll', "
        "'coordinate addressing', 'Exocortex', 'Mirrorborn', "
        "'CYOA', 'SBOR'); its twenty references read with it "
        "(the looped-Transformer lineage entire, the parallel "
        "loop Transformer itself cited as reference [16]); the "
        "web searched for the work and for the authors' names "
        "with phext (no tie; their public record is the "
        "LoopCoder line, the first LoopCoder at Findings of ACL "
        "2026); Will's Twitter archive (download of 2026-11-21) "
        "searched for all nineteen names and for 'LoopCoder' "
        "(no author found); and the construction compared "
        "against the dated record of Will's work (a parallel "
        "looped architecture on a cited 2025 architecture, and "
        "a per-loop diagnostic method -- no term, frame, or "
        "construction of Will's is used, with or without "
        "naming).",
    ),
    "1.1.1/1.1.1/61.1.3": (
        "True",
        "verified",
        "The house check for Paper 043, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables by script (Table 1's twenty-four "
        "out-of-domain averages exact at printed precision under "
        "the caption's own rule; Section 4.2's deltas exact -- "
        "CODI + SIM-CoT level at GPT-2 and 9.2 points behind at "
        "3B, LOTUS's in-domain distances 1.4, 1.1 and 1.5 points, "
        "LOTUS + CODI's 0.9, KaVa's gap widening 1.9 to 5.8 from "
        "Table 13; Table 2's four phase sums exact and its "
        "speedups following from the printed phases, 2.5x, 1.2x "
        "and 2.1x; Table 4 agreeing with Table 1 on shared cells "
        "and its no-supervision row exceeding CODI + SIM-CoT as "
        "claimed; Tables 7 and 8's Kc products exact and Table "
        "8's prose deltas at the rounding grain, its latency "
        "range 30.3 ms against the printed about 30; Table 10's "
        "ordering ground-truth << unseen << random in all four "
        "rows; Table 13's shared rows identical to Table 1's; "
        "Table 14's SVAMP lead and GSM-Hard gap as the prose "
        "states; Appendix D's GPT-2 prefix 78 = 6 x 13 exact; "
        "the script's one failure Table 3's printed 6.9x against "
        "the ratio of its printed latencies, 6.84, recorded as a "
        "caveat at 61.1.4) -- as recorded at 61.1.3.",
    ),
    "1.1.1/1.1.1/61.1.6": (
        "True",
        "verified",
        "The author check for Paper 043, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and searched (no 'phext', 'scroll', 'coordinate "
        "addressing', 'Exocortex', 'Mirrorborn', 'CYOA', "
        "'SBOR'); its eighty-eight references read with it (the "
        "latent-reasoning and looped-Transformer lineages "
        "entire, including the authors' own Looped Transformers "
        "for Length Generalization, ICLR 2025); the web searched "
        "for the work and for the authors' names with phext (no "
        "tie; the work's public record is the paper, its "
        "released code, and the field's catalogues); Will's "
        "Twitter archive (download of 2026-11-21) searched for "
        "all three names and for the work (Fan and Svete absent; "
        "the work absent; two of Will's own tweets address "
        "@Kangwook_Lee -- a wave of 2024-09-27 and, on "
        "2025-04-25, phext named to him in public -- exposure "
        "documented, no reply, citation or uptake standing in "
        "the archive or in the work); and the construction "
        "compared against the dated record of Will's work (a "
        "looped padded Transformer grounded on gold CoT tokens, "
        "descending from cited prior art including the authors' "
        "own -- no term, frame, or construction of Will's is "
        "used, with or without naming).",
    ),
    "1.1.1/1.1.1/62.1.3": (
        "True",
        "verified",
        "The house check for Paper 044, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables by script (Table 1 entire -- LTO's row "
        "the maximum in all five dataset columns and "
        "latent-reward weighted voting the strongest baseline "
        "in all five, as the text claims; Table 2 entire -- LTO "
        "the maximum in all twenty model-dataset cells; the "
        "headline relative gain exact, OLMo-7B on GSM8K 0.124 "
        "to 0.252 = +103.2 percent against the printed up to "
        "103%; Appendix G.4's correct-pool splits summing to "
        "1000 at 16, 24 and 32 steps and its printed bounds "
        "recomputing exactly at 16 steps (0.573) and 32 steps "
        "(0.546) and at 24 steps from the section's own stated "
        "split (0.554); Appendix A5's reward-computation "
        "speedups recomputing between 80x and 566x across the "
        "five datasets; Appendix A3's step sweep internally "
        "ordered as printed; the three theorems read, the "
        "closed form the standard KL-regularized optimum, the "
        "sampler's exactness following by the cancellation its "
        "proof exhibits, the bound composing Jensen and Pinsker "
        "in the stated order; the script's two failures both "
        "one-unit internal inconsistencies -- Appendix G.4's "
        "worked 24-step formula printing an addend of 85 where "
        "its own split and bound require 86, and the MBPP "
        "training count at 374 in Appendix F.1 against 373 in "
        "Appendix F.2 -- recorded as caveats at 62.1.4) -- as "
        "recorded at 62.1.3.",
    ),
    "1.1.1/1.1.1/62.1.6": (
        "True",
        "verified",
        "The author check for Paper 044, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and scanned (no 'phext', 'scroll', 'Exocortex', "
        "'Mirrorborn', 'CYOA', 'SBOR', 'Bickford'; the word "
        "'coordinates' only in Appendix C's intrinsic-dimension "
        "definition, ordinary usage); its references read with "
        "it (the latent-reasoning descent entire, including "
        "Geiping et al. 2025, the base model's paper); the web "
        "searched for the authors and for the work with phext "
        "(no tie; the authors' public record is the "
        "latent-thinking line at Ohio State, the work already "
        "cited by the latent chain-of-thought survey "
        "literature); Will's Twitter archive (download of "
        "2026-11-21) searched for all three names and for "
        "their Ohio State addresses (no hit in tweets, likes, "
        "followers or following); and the construction "
        "compared against the dated record of Will's work (a "
        "classifier over latent trajectories spent as a reward "
        "model, descending from cited prior art -- no term, "
        "frame, or construction of Will's is used, with or "
        "without naming).",
    ),
    "1.1.1/1.1.1/63.1.3": (
        "True",
        "verified",
        "The house check for Paper 045, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables by script (thirty checks, twenty-five "
        "exact -- Table 1's row averages recomputing within "
        "rounding tolerance in nine of ten rows, LaDiR's 41.8 "
        "the best average, the stage-2 improvement holding in "
        "all seven cells of the ablation row; Table 2's Section "
        "4.2 claims exact, CD-4 Pass@1 +29.9 and +25.4 against "
        "its printed more-than-25 and over-20, CD-5 +29.6 and "
        "Pass@100 +59.8, the best Pass@100 and highest diversity "
        "where claimed; Table 4's objectives in printed monotone "
        "order with flow matching best; Table 3's refinement "
        "trace verified equation by equation, the ground-truth "
        "line exact, the final decode equal to it, exactly one "
        "of eighteen equations wrong and that one the model's "
        "own mid-refinement error; the script's five failures "
        "all prose-or-printing class -- the ablation row's "
        "printed average 32.6 against its cells' mean of 28.0, "
        "the abstract's over-30-in-both short against the "
        "same-backbone baseline on Pass@1 (+29.9, +29.6) while "
        "clearing it against Dream 7B Base, Section 4.1's 2% "
        "exact only as a relative figure (+1.0 points, +2.45%), "
        "the CD-4 diversity margin +1.9 against its over two "
        "points, and Section 4.4's adaptive-compute totals "
        "mutually inconsistent (+11.7 at 10 steps, +16.5 implied "
        "at 30, +9.8 total at 50) -- recorded as caveats at "
        "63.1.4) -- as recorded at 63.1.3.",
    ),
    "1.1.1/1.1.1/63.1.6": (
        "True",
        "verified",
        "The author check for Paper 045, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and scanned (no 'phext', 'scroll', 'Exocortex', "
        "'Mirrorborn', 'CYOA', 'SBOR', 'Bickford'); its "
        "references read with it (the latent-reasoning descent "
        "and the diffusion-language-model line entire); the "
        "built tracker scanned for all seven authors by full "
        "name (none present; the book's only Kang is Kangwook "
        "Lee of Paper 043, a different person); the web "
        "searched for the work with phext and for the lead and "
        "senior authors with phext and the Exocortex (no tie; "
        "the authors' public record is the latent-diffusion "
        "line at UC San Diego and Apple, the work already "
        "catalogued in the latent-reasoning paper indexes); "
        "Will's Twitter archive (download of 2026-11-21) "
        "searched for all seven names and for the work (no hit "
        "in tweets, likes, followers or following); and the "
        "construction compared against the dated record of "
        "Will's work (a VAE thought space with blockwise latent "
        "diffusion, descending from cited prior art -- no term, "
        "frame, or construction of Will's is used, with or "
        "without naming).",
    ),
    "1.1.1/1.1.1/64.1.3": (
        "True",
        "verified",
        "The house check for Paper 046, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables by script (one hundred and one checks, "
        "ninety-five exact -- Table 1's row averages within "
        "rounding in sixteen of eighteen rows, every LT-Tuning "
        "row exact, all ten printed gain annotations exact "
        "against the best baseline cell of each column, the "
        "introduction's 4.3 exact as points over Soft-Thinking's "
        "66.0; Section 5.3's best-average standing at all three "
        "scales, Coconut's averages 50.3 at 3B and 41.5 at 8B as "
        "printed, the adapter's MultiArith 92.8 to 96.1; Table "
        "2's ten averages and all eight printed drops exact, "
        "its full rows identical to Table 1's, Section 5.4's "
        "orderings standing; Table 6's three averages within "
        "rounding and its last-layer row identical to Table 1's "
        "8B row; Appendix F's thirty-four calculation "
        "annotations thirty-three exact, all eighteen of "
        "LT-Tuning's own exact and its five final answers the "
        "correct answers; the script's six failures all "
        "prose-or-printing class -- the 3B Soft-Thinking "
        "average 44.5 against its cells' mean of 46.1, the 8B "
        "SoftCoT average 46.1 against 49.4, Section 5.3's "
        "SemCoT sentence at 73.5 and 6.6 against Table 1's 52.5 "
        "and 32.7 (neither figure anywhere in the table), its "
        "'nearly double' for a factor of 1.66, and the "
        "baseline CoT output's Appendix F annotation evaluating "
        "to 21.8 against its printed 2, that one the exhibited "
        "baseline error rather than a claim of the paper -- "
        "recorded as caveats at 64.1.4) -- as recorded at "
        "64.1.3.",
    ),
    "1.1.1/1.1.1/64.1.6": (
        "True",
        "verified",
        "The author check for Paper 046, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and scanned (no 'phext', 'scroll', 'Exocortex', "
        "'Mirrorborn', 'CYOA', 'SBOR', 'Bickford'); its "
        "references read with it (the latent-reasoning descent "
        "entire); the built tracker scanned for all three "
        "authors by full name (Dehai Min and Lu Cheng absent; "
        "Weihao Liu present as Paper 038's lead author -- the "
        "citing paper is his later work, and this is his second "
        "filing, his standing updated not redrawn); the web "
        "searched for the work with phext and for the authors "
        "with phext and the Exocortex (no tie; the public "
        "record is the UIC latent-reasoning line, the "
        "repository the paper names, and the work's standing at "
        "ICML 2026); Will's Twitter archive (download of "
        "2026-11-21) searched for all three names and for the "
        "work (no hit in tweets, likes, followers or following; "
        "the archive's only Cheng string of the shape is Lulu "
        "Cheng Meservey, a different person); and the "
        "construction compared against the dated record of "
        "Will's work (a fusion of hidden state with the model's "
        "own predictive distribution, descending from cited "
        "prior art -- Coconut's recurrence and Soft-Thinking's "
        "weighted embedding -- no term, frame or construction "
        "of Will's is used, with or without naming) -- as "
        "recorded at 64.1.6.",
    ),
    "1.1.1/1.1.1/65.1.3": (
        "True",
        "verified",
        "The house check for Paper 047, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables by script (eighty checks, seventy-six "
        "exact -- all sixteen of Table 2's row averages; every "
        "printed RLTT-over-GRPO gain, the abstract's +14.4, "
        "+16.6 and +10.0, Section 5.2's +34.3, the "
        "introduction's +18.8 and +6.6 averages, Section 5.3's "
        "+0.7, +3.5, +18.7 and +3.3, GPQA's 1.95 ratio; Table "
        "3's 2048 column identical to Table 2's MATH-500 "
        "column; Table 5's exit-probability row identical to "
        "Table 2's RLTT row; Table 9's four-loop column "
        "identical to Table 2 with twelve of thirteen stated "
        "deltas exact; Table 10's GSNR directions as read; "
        "Table 1's GRPO row reconciling and its 0.90 relative "
        "cost exact; Table 6's steps and rollouts consistent; "
        "Appendix A.9's exhibited computations exact -- the "
        "script's four failures all print-or-summary class: "
        "Appendix A.6's prose delta +14.4 against its own "
        "table's 15.0, Table 1's RLTT row not reconciling "
        "(21.1 minutes over 140 steps is 49.23 hours against "
        "the printed 49.05), the '10.0% reduction' headline "
        "matching neither its totals' 9.87% nor its means' "
        "9.44%, and Appendix A.3's variation-small-relative "
        "claim failing on MBPP, where the weighting spread 5.5 "
        "exceeds the RLTT-GRPO gap 3.3 -- recorded as caveats "
        "at 65.1.4) -- as recorded at 65.1.3.",
    ),
    "1.1.1/1.1.1/65.1.6": (
        "True",
        "verified",
        "The author check for Paper 047, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and scanned (no 'phext', 'scroll', 'Exocortex', "
        "'Mirrorborn', 'CYOA', 'SBOR', 'Bickford'); its "
        "references read with it (the latent-reasoning surveys, "
        "the Ouro and Huginn lines, the process-reward "
        "literature); the built tracker scanned for all three "
        "names the queue record carries (Jonathan Williams and "
        "Esin Tureci absent -- both new to the book; the surname "
        "Williams occurring four times, all Harold Williams and "
        "Lauren Williams, different people; Olga Russakovsky "
        "absent -- thanked in v1's acknowledgments, third "
        "author of the ICML 2026 proceedings version, checked "
        "with the byline); the web searched for the work with "
        "phext and for the three authors with phext and the "
        "Exocortex (no tie; the public record is the Princeton "
        "latent-reasoning and RL-for-reasoning line, the named "
        "repository, and the work's standing at ICML 2026); "
        "Will's Twitter archive (download of 2026-11-21) "
        "searched for all three names, the lead author's handle "
        "and address, and the work itself (no hit in tweets, "
        "likes, followers or following); and the construction "
        "compared against the dated record of Will's work (RLTT "
        "descending from cited prior art -- GRPO's "
        "group-relative objective, Ouro's looped architecture, "
        "the GSNR instrument of Liu et al. -- no term, frame, "
        "or construction of Will's is used, with or without "
        "naming).",
    ),
    "1.1.1/1.1.1/66.1.3": (
        "True",
        "verified",
        "The house check for Paper 048, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "printed tables and text by script (forty-nine checks, "
        "forty-six exact -- the effective depth 2 + 4 x 32 + 2 "
        "= 132 printed in both Section 3.2 and Section 4.1; the "
        "8 real layers read from the source's own markup; 55 x "
        "96 = 5280; the parameter split summing to 3.5B; the "
        "materialized-parameter identity 0.5 + 1.5 + 1.5 x 32 = "
        "50.0B, the abstract's equivalence to the digit; the "
        "training run's AFU exact at 87.0% single-node and "
        "41.6-51.2% at scale against the measured 125 TFLOP/s "
        "peak; the 4096-device fleet, the 16,777,216-token "
        "step, the implied 47,400 steps against 47,000 "
        "printed; Table 5's delta column exact in all ten rows "
        "and its 32-iteration figure identical to Table 1's; "
        "Table 4's final pair identical to Table 2's; the '5 "
        "times better' recomputing to 4.96; Section 5.2's "
        "comparison prose holding; the EMA's improvement "
        "holding in both extractions; Table 6's prose "
        "roundings exact; Table 1's progression rising in 23 "
        "of 24 steps, the one reversal a tenth of a point on "
        "SciQ -- the script's three failures all print class: "
        "Section 4.1's learning rate 5 x 10^-4 matching "
        "neither run value Section 4.3 prints (4 x 10^-4, 4 x "
        "10^-5), Appendix A.2's fleet totals carrying PFLOP/s "
        "numbers under an exaFLOP label, and Section 6.1's "
        "'standard: 5.63' matching no baseline row of its own "
        "Table 6 -- recorded as caveats at 66.1.4) -- as "
        "recorded at 66.1.3.",
    ),
    "1.1.1/1.1.1/66.1.6": (
        "True",
        "verified",
        "The author check for Paper 048, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and scanned (no 'phext', 'scroll', 'Exocortex', "
        "'Mirrorborn', 'CYOA', 'SBOR', 'Bickford'); its "
        "references read with it (the deep-thinking and "
        "equilibrium-model lines, the latent-reasoning "
        "families the book already holds); the built tracker "
        "scanned for all nine surnames (McLeish, "
        "Kirchenbauer, Singh, Bartoldson, Kailkhura, Bhatele "
        "and Goldstein absent -- new to the book in every "
        "sense; Geiping occurring ten times, never as an "
        "ingested author -- the cited lead of this work at "
        "1.2.523, in the author checks of Chapters 56, 58 and "
        "60, four times in Chapter 62 whose base model his "
        "paper supplies, and in Chapter 65's imports; Jain "
        "occurring five times, all Saksham Jain of Paper 017, "
        "a different person from Neel Jain); the web searched "
        "for the work with phext and for the lead and senior "
        "authors with phext and the Exocortex (no tie; the "
        "public record is the Tübingen / Maryland / Livermore "
        "recurrent-depth line, the named model and repository, "
        "and the work's standing at NeurIPS 2025); Will's "
        "Twitter archive (download of 2026-11-21) searched for "
        "all nine names, for Huginn, and for the work itself "
        "(no hit in tweets, likes, followers or following); "
        "and the construction compared against the dated "
        "record of Will's work (the recurrent-depth "
        "construction descending from cited prior art -- the "
        "deep-thinking line's input injection and random "
        "initial state, equilibrium-model theory, Takase "
        "initialization -- no term, frame, or construction of "
        "Will's is used, with or without naming).",
    ),
    "1.1.1/1.1.1/67.1.3": (
        "True",
        "verified",
        "The house check for Paper 049, run by Emise 2026-11-24: "
        "the survey's printed structure recomputed from its "
        "held v1 text by script (thirty-six checks, all exact "
        "-- four perspectives; two token types, discrete and "
        "continuous; two generation kinds, intrinsic and "
        "auxiliary; two mechanism forms, structural and "
        "representational; three analysis subsections; three "
        "challenges in Section 7.1 matching the introduction's "
        "numbered triad; five future directions; contributions "
        "threefold as printed; the bibliography at 98 entries; "
        "cross-identities exact against the book's held texts "
        "-- Geiping et al. 2025 at arXiv:2502.05171, Hao et "
        "al.'s Coconut at arXiv:2412.06769, Shen et al.'s CODI "
        "at arXiv:2502.21074, Cheng and Van Durme's CCoT at "
        "arXiv:2412.13171, Yu et al.'s RELAY at "
        "arXiv:2502.08482; the latest cited identifier "
        "2505.11484 inside the v1 submission month -- the "
        "script's three first-run failures being its own "
        "asserted terms, corrected against the held text "
        "before filing and kept in the run record) -- as "
        "recorded at 67.1.3.",
    ),
    "1.1.1/1.1.1/67.1.6": (
        "True",
        "verified",
        "The author check for Paper 049, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and scanned (no 'phext', 'scroll', 'Exocortex', "
        "'Mirrorborn', 'CYOA', 'SBOR', 'Bickford'); its "
        "references read with it (the latent-reasoning "
        "families the book already holds, in their public "
        "forms); the built tracker scanned for all ten authors "
        "(no full name occurring; the surnames standing for "
        "other people throughout; Wei Zhang occurring as Paper "
        "042's author, a different person from the survey's "
        "Wei Zhang at the Eastern Institute of Technology; "
        "Shen occurring as Zhenyi Shen of CODI, a different "
        "person from Xiaoyu Shen); the web searched for the "
        "work with phext and for the corresponding and senior "
        "authors with phext, Exocortex and Mirrorborn (the "
        "paper's own listings and unrelated material only; the "
        "one 'exocortex' return Brookhaven National "
        "Laboratory's unrelated usage); Will's Twitter archive "
        "(download of 2026-11-21) searched for all ten names, "
        "the work's title, its identifier and its repository's "
        "name (no hit in tweets, likes, followers, following, "
        "messages or headers); and the construction compared "
        "against the dated record of Will's work (a survey "
        "taxonomy descending from the field's own literature "
        "-- no term, frame, or construction of Will's is used, "
        "with or without naming).",
    ),
    "1.1.1/1.1.1/68.1.3": (
        "True",
        "verified",
        "The house check for Paper 050, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from its "
        "held v1 text by script (forty-seven checks, forty-four "
        "exact, three tensions -- the step laws of Propositions "
        "3.2-3.4 (parity T(n)=n, copy T(n)=n, addition "
        "T(n)=n+1); the six worked examples recomputed from "
        "the tasks' definitions (parity of 00011 is 0; 10+11 "
        "is 101; the binary sum of 1011 is 11; the unique set "
        "of 142243 is 1423; 11x110 is 18, 0b10010); the "
        "training ranges and Multiplication's product step "
        "count; the baselines (NTP at twenty times the block "
        "depth, NTP-Loop at a fixed 20 steps, pause tokens 3 "
        "in the figures and 20 in the experiments); Table 2 "
        "whole; Table 1 whole with its ordering matching the "
        "text; Appendix D's complexity statements; the "
        "reference sequence [1]-[37]; the four listings; the "
        "test lengths of Figures 6 and 9; the evaluation and "
        "training arithmetic -- the three tensions being the "
        "Multiplication example's printed length against its "
        "stated convention, Addition's step count between "
        "Section 6.1.1 and Proposition 3.4, and Table 1's "
        "missing unit on one entry, carried as caveats at "
        "68.1.4; the script's first-run failures were its own "
        "asserted phrases, corrected against the held text "
        "before filing and kept in the run record) -- as "
        "recorded at 68.1.3.",
    ),
    "1.1.1/1.1.1/68.1.6": (
        "True",
        "verified",
        "The author check for Paper 050, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire in HTML "
        "form and scanned (no 'phext', 'phextura', 'scroll', "
        "'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', "
        "'coordinate'); its thirty-seven references read with "
        "it (Zhou et al. on RASP-L, the looped-Transformer "
        "line, the scratchpad and pause-token work, in their "
        "public forms); the built tracker scanned for all four "
        "authors (Fan and Lee present as Paper 043's authors -- "
        "their second filing; Du and Ramchandran absent; the "
        "book's Dus being Yaxin Du of Paper 042 and Hanwen Du "
        "of Paper 044, different people from Yilun Du, "
        "recorded apart); the web searched for the authors "
        "with phext in two searches (no tie; the field's own "
        "record only, including the ICLR 2025 listing and "
        "Lee's public CV, which records Ramchandran as his "
        "Berkeley doctoral advisor); Will's Twitter archive "
        "(download of 2026-11-21) searched in full, tweets and "
        "likes (Fan, Du and Ramchandran absent under names and "
        "handles; for Lee, the same two of Will's own tweets "
        "recorded at check #51 -- a wave of 2024-09-27 and "
        "phext named to him 2025-04-25 -- exposure documented, "
        "uptake none); and the construction compared against "
        "the dated record of Will's work (a looped-Transformer "
        "training method descending from cited prior art -- "
        "Zhou et al.'s RASP-L frame, Yang et al.'s input "
        "injection, the Universal Transformer -- no term, "
        "frame, or construction of Will's is used, with or "
        "without naming).",
    ),
    "1.1.1/1.1.1/69.1.3": (
        "True",
        "verified",
        "The house check for Paper 051, run by Emise 2026-11-24: "
        "the paper's string corpus executed and its counts taken, "
        "by script (sixty-nine checks, sixty-nine exact: the "
        "paper's two worked traces -- the successor string 0ic on "
        "3 leaving 4, the minus string jibjbfid on (3, 1) leaving "
        "2; the whole of Table 3's ladder through the reference "
        "implementation mlisp.py -- the constants 1 and 2, "
        "successor, addition, subtraction, multiplication, both "
        "powers, factorials, equality, the Boolean rungs, "
        "less-than, remainder, divisibility, P and the prime "
        "test true at 2, 7 and 13 and false at 8; Figure 3's raw "
        "strings verified by construction -- the natural 3 as "
        "0000ccc, the integer 2 as 000cc0c, the integer -3 as "
        "00000cccc, the rational -2/3 as 0000ccc0000cccc; the "
        "integer addition and subtraction tableaus of Section "
        "2.3 executed through their helper strings A, R and S, "
        "and the congruence-mod-2 relation through its strings "
        "E and the equality rung; Figure 5's isomorphism pair "
        "executed both ways on six values; the seven-symbol "
        "packing executed in mlisp7.py -- addition, subtraction, "
        "the prime test; the C implementation mlisp.c compiled "
        "by the house and agreeing with the Python on five "
        "computations; all seventeen Table 3 bodies agreeing "
        "character for character with mlisp.py's Table 1; the "
        "corpus counted from the work's own data files -- the "
        "model atlas enumerating exactly 88 structures, the "
        "theory tree's 75 nodes resolving under the paper's own "
        "classification to exactly 65 theories; the internal "
        "counts 3^9 = 19,683 binary operations and the reference "
        "sequence [1]-[41]; a speed spot check on 7! consistent "
        "in order with the site's claim -- the script's "
        "first-run failures were its own misstated expectations, "
        "corrected against the held text before filing and kept "
        "in the run record) -- as recorded at 69.1.3.",
    ),
    "1.1.1/1.1.1/69.1.6": (
        "True",
        "verified",
        "The author check for Paper 051, run by Emise 2026-11-24 "
        "under charter rule 15: the paper read entire and scanned "
        "(no 'phext', 'phextura', 'scroll', 'Exocortex', "
        "'Mirrorborn', 'CYOA', 'SBOR', 'Bickford'; the one "
        "'coordinate' the ordinary word, in the physics "
        "discussion of Section 3.5); its forty-one references "
        "read with it (Carnap, Post, Cohn, Hodges, the author's "
        "own ensemble-theory line of 1997-2014 -- no term or "
        "frame of Will's among them, and the work's constructions "
        "descending from the author's dated record, the tree "
        "organized from 1996 and MLISP created around 2018, as "
        "its acknowledgements state); the built tracker scanned "
        "for the surname (Tegmark absent -- the author new to the "
        "book, his standing drawn at 1.5.6 with this filing); "
        "the web searched for the author with phext in two "
        "searches (no tie; the public record only -- MIT, the "
        "Future of Life Institute, the mathematical-universe "
        "books); Will's Twitter archive (download of 2026-11-21) "
        "searched in full, tweets and likes (the surname exactly "
        "once, inside a liked tweet by another account listing "
        "level-scales -- 'Kegan 5, Tegmark 4, Kardashev 3, "
        "Kubler-Ross 2, DEFCON 1' -- the name as a scale's label; "
        "no tweet of Will's names him, the follower and following "
        "lists hold no occurrence, and there is no contact of "
        "any kind in the record -- exposure none documented, "
        "uptake none).",
    ),
    "1.1.1/1.1.1/70.1.3": (
        "True",
        "verified",
        "The house check for Paper 052, run by Emise 2026-11-24: "
        "the benchmark artifact's key re-derived from its problem "
        "statements, by script (twenty-nine checks, twenty-nine "
        "exact: the artifact's structure -- fifteen rows in each "
        "sitting, every row's keys exactly question and answer, "
        "thirty distinct questions, twenty-nine answers bare "
        "integers in [0, 999], the repo inventory exactly the "
        "card, the two data files and the attributes file, the "
        "card's two configs naming the two files and its licence "
        "MIT; one cross-check against the book -- Chapter 57's "
        "case-study answer 821 standing in the key against "
        "sitting I's pairing problem; and twenty-two of the "
        "thirty answers recomputed from their problem statements "
        "-- sitting I: the base sum 70, the heptagon area 588 "
        "with sin of the apex angle 6/13, the flavor count 16, "
        "the lattice pairs 117, the permutations 279, the "
        "trapezoid 504, the pairing probability 821, the tangent "
        "condition 77, the rotated parabola 62, the Sudoku band "
        "81, the sawtooth sum 259 from thirty-five intersection "
        "ordinates summed exactly, the cube triples 735 by "
        "residue convolution; sitting II: the collinear area 468, "
        "the divisor sum 49, the grid colorings 82, the "
        "telescoping product 106, the nine-point arcs 336, the "
        "divisor-lcm subsets 237, the greedy coins 610, the "
        "trigonometric zeros 149 with the sine's zero level "
        "contributing nine roots not ten, the chair subsets 907, "
        "the 24-gon matchings 113 with the diameter step "
        "contributing exactly one -- the script's first run "
        "failed four of the twenty-nine, every failure its own "
        "misstated expectation, corrected against the problem "
        "statements and the run re-made clean before filing, the "
        "failures kept in the record) -- as recorded at 70.1.3.",
    ),
    "1.1.1/1.1.1/70.1.6": (
        "True",
        "verified",
        "The author check for Paper 052, run by Emise 2026-11-24 "
        "under charter rule 15: the held material scanned entire "
        "(the card and both data files -- no 'phext', 'phextura', "
        "'scroll', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', "
        "'Bickford'; 'coordinate' four times in file I, each the "
        "ordinary mathematical word inside a problem statement); "
        "the built tracker scanned for 'OpenCompass' (zero "
        "occurrences before this chapter -- the artifact entered "
        "the reference queue from Chapter 56's paper's held "
        "bibliography and the chapter scrolls never carried the "
        "publisher's name; no standing entry to update, the "
        "company entered fresh at 1.5.6 as the book's fourth); "
        "Will's Twitter archive (download of 2026-11-21) searched "
        "entire -- tweets, likes, follower and following lists, "
        "direct messages, community tweets (zero occurrences); "
        "the web searched twice, the organization with phext and "
        "the organization with Bickford (no tie in either; the "
        "one Bickford surfaced is Freddie Bickford Smith, an "
        "Oxford machine-learning researcher, a different person, "
        "kept apart).",
    ),
    "1.1.1/1.1.1/71.1.3": (
        "True",
        "verified",
        "The house check for Paper 053, run by Emise 2026-11-24: "
        "the report's printed arithmetic recomputed from the held "
        "text, by script (twenty-five checks, twenty-five exact "
        "as recomputed: the prose win-count claims counted cell "
        "by cell -- Table 3, 14 of 15 against DeepSeek-V3 and 15 "
        "of 15 against Qwen2.5-72B; Table 4, 10 of 15 against "
        "Qwen2.5-72B; Table 5, 15 of 15 twice for the 14B base "
        "and 15 of 15 for the 30B-A3B base; Table 11, 17 of 23 "
        "against DeepSeek-R1; Table 12, 18 of 23 against GPT-4o; "
        "Table 13, 17 of 23 against QwQ-32B; Table 23's RULER "
        "averages the means of their six length scores on all "
        "sixteen rows; Table 22's thirty delta annotations, "
        "twenty-nine exact and the thirtieth at 71.1.4; Tables "
        "24-35's 252 per-language averages, 243 exact and nine "
        "off by exactly 0.1 in both directions, the rounding "
        "grain; Table 10's six language counts equal to their "
        "listed tags; Table 36's counts summing to the text's 80, "
        "and 122 - 80 = 42; the printed ratios -- 35%, 60%, the "
        "tenth of the GPU hours, eleven times; Table 21's "
        "pass@64 directions read from its cells; the abstract's "
        "flagship figures equal to Table 11's cells and Table "
        "22's Stage 4 equal to Table 13's -- the script's first "
        "run passed thirteen of twenty-three, every failure its "
        "own (a one-decimal number pattern that skipped "
        "two-decimal cells and let one row consume the next "
        "row's numbers; a RULER parse misaligned on continuation "
        "rows; a misstated ThinkFollow expectation; an empty "
        "Grok cell in MATH-500's row) or the report's own "
        "tension, each corrected against the held text and the "
        "run re-made clean before filing, the failures kept in "
        "the record) -- as recorded at 71.1.3.",
    ),
    "1.1.1/1.1.1/71.1.6": (
        "True",
        "verified",
        "The author check for Paper 053, run by Emise 2026-11-24 "
        "under charter rule 15: the held text scanned entire "
        "(the report's HTML rendering -- no 'phext', 'phextura', "
        "'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', "
        "'scroll' or 'coordinate'); the built tracker scanned "
        "('Qwen' forty-six times, every one a model name -- the "
        "substrate of the AT chapters; 'Qwen Team', 'An Yang', "
        "'Junyang Lin', 'Binyuan Hui' and 'Dayiheng Liu' zero "
        "times; no standing entry to update, the team entered "
        "fresh at 1.5.6 as the book's fifth company); Will's "
        "Twitter archive (download of 2026-11-21) searched "
        "entire ('qwen' twelve times -- five in the tweets, "
        "Will's own ollama benchmarks and a fine-tune link, "
        "seven in the likes, other accounts' tweets; 'QwenLM', "
        "'Junyang', 'Binyuan' and 'An Yang' zero times); the web "
        "searched twice, the team with phext and Qwen with "
        "Bickford and the Exocortex (no tie in either).",
    ),
    "1.1.1/1.1.1/72.1.3": (
        "True",
        "verified",
        "The house check for Paper 054, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from the held "
        "text, by declaration through the house pre-processor's "
        "check harness (forty checks, thirty-eight pass, two at "
        "the rounding grain, none failing: Table 1's eighteen "
        "row averages as means of their eight cells, one at the "
        "grain; the headline gains -- 6.5 on 13.6 a ratio of "
        "0.478, the abstract's 48%; 9.1 on 32.6, 0.279, the "
        "text's 28%; 4.5 on 50.8, 0.089, the text's 9%; the 65B "
        "BBH rise exactly 5.2; the latency ratios from Figure "
        "4's printed milliseconds, 1.068, 1.096 and 1.369; Table "
        "9's error proportions summing to 86.4 and 79.5; the "
        "delta annotations of Tables 3, 6 and 8 recomputed from "
        "their cells, fifteen of fifteen; Table 4's transfer "
        "ratio 0.969, the text's 96%; Appendix K's two prose "
        "averages from Table 14's cells; the small counts -- "
        "thirty-three early exits, eighteen classes, nineteen "
        "pages, the predictor at a sixty-fourth of the 7B "
        "model; Table 11's distribution summing to 14,307 with "
        "the no-contrast count the text's 5,621) -- as recorded "
        "at 72.1.3.",
    ),
    "1.1.1/1.1.1/72.1.6": (
        "True",
        "verified",
        "The author check for Paper 054, run by Emise 2026-11-24 "
        "under charter rule 15: the held text scanned entire "
        "(the proceedings PDF's text -- no 'phext', 'phextura', "
        "'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', "
        "'scroll' or 'coordinate'); the built tracker scanned "
        "('Yuechi Zhou', 'Chuyue Zhou', 'Jianxin Zhang', 'Juntao "
        "Li' and 'Min Zhang' zero times; no standing entry to "
        "update, all five entered fresh at 1.5.6; the book's "
        "Zhangs checked by full name, Jianxin Ma and Jianxin "
        "Yang of Paper 053's contributor list kept apart); "
        "Will's Twitter archive (download of 2026-11-21) searched "
        "entire ('Yuechi', 'Chuyue', 'Juntao', 'yczhou' and "
        "'Soochow' zero times; 'ALW' zero times as a standalone "
        "string, and as a substring six times in the tweets and "
        "ten in the likes, every one inside another word or a "
        "link code); the web "
        "searched twice, the authors and their institution with "
        "phext and the work's title with phext (no tie in "
        "either).",
    ),
    "1.1.1/1.1.1/73.1.3": (
        "True",
        "verified",
        "The house check for Paper 055, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from the held "
        "text, by declaration through the house pre-processor's "
        "check harness (fifty-seven checks, fifty-seven pass, "
        "none at tension, none failing: the pipeline's stage "
        "tokens summing to 7,720B, the text's 7.7T; Stage 1's "
        "used tokens to exactly 6,000B; Stage 4's 90 + 30 + 180 "
        "= 300B; Tables 3 and 4's proportions each summing to "
        "100.0; the SFT mixture to 8.275M, the text's 8.3M; the "
        "learned ponder weights of Appendix D.3 summing to "
        "1.0000; the multi-hop universe recomputed at 100 x 20^3 "
        "= 800,000; the faithfulness count A[3,4] at its printed "
        "36.1%; Table 15's four quoted improvement percentages "
        "from its own cells; the upcycling arithmetic 24 to 48; "
        "the Capo configuration count multiplying out to "
        "212,083,200,000,000, its logarithm the text's 47.6 "
        "bits; the reference sequence [1] to [95] unbroken) -- "
        "as recorded at 73.1.3.",
    ),
    "1.1.1/1.1.1/73.1.6": (
        "True",
        "verified",
        "The author check for Paper 055, run by Emise 2026-11-24 "
        "under charter rule 15: the held text scanned entire "
        "(the arXiv HTML's extracted text -- no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', "
        "'Bickford', 'scroll' or 'coordinate'); the built "
        "tracker scanned (thirty-two of the thirty-three names "
        "zero times; 'Jian Yang' seven times, every one Paper "
        "042's Beihang lead author, kept apart from this "
        "paper's M-A-P namesake, the two bylines sharing no "
        "co-author; the work's own names nowhere as this work); "
        "Will's Twitter archive (download of 2026-11-21) "
        "searched entire (all thirty-three names and 'LoopLM' "
        "zero times in the tweets and the likes; 'Ouro' only "
        "inside 'Ouroboros', twice in the tweets and once in "
        "the likes, and 'Ourobouros', once in the likes); the "
        "web searched twice, the work's authors with phext and "
        "the work's title with phext (no tie in either).",
    ),
    "1.1.1/1.1.1/74.1.3": (
        "True",
        "verified",
        "The house check for Paper 056, run by Emise 2026-11-24: "
        "the paper's printed arithmetic recomputed from the held "
        "text, by declaration through the house pre-processor's "
        "check harness (forty-four checks, forty-four pass, "
        "none at tension, none failing: Table 6's four latency "
        "factors from the printed times; the TruthfulQA "
        "truth-times-informativeness gains 13.9, 12.2, 17.4, "
        "14.4; StrategyQA's gains 4.0, 1.0, 2.2, 2.4; GSM8K's "
        "-0.3, +1.3, +1.7, +2.8; all eight FACTOR deltas; the "
        "exception cells -- 13B Wiki DoLa over CD by 1.8, 33B "
        "Wiki DoLa under CD by 1.0, 33B MC1 DoLa under its own "
        "baseline by 1.2, Appendix C's 13B GSM8K static over "
        "dynamic by 1.5; CD's 62.7 refusal rate present, DoLa's "
        "92.4 floor and 8.2 ceiling present; the bucket widths "
        "and the 40/4 = 10 top end of the 'almost 10x' claim; "
        "the MPT-7B transfer deltas; the FACTOR baseline cells "
        "counted three times each across Tables 1, 3 and 9) -- "
        "as recorded at 74.1.3, where the two hand fallbacks "
        "(the reference count of 36 by heading scan, the refs "
        "leg having returned zero on the unnumbered author-year "
        "list; Appendix C's win-counts by hand tally) are named "
        "as fallbacks.",
    ),
    "1.1.1/1.1.1/74.1.6": (
        "True",
        "verified",
        "The author check for Paper 056, run by Emise 2026-11-24 "
        "under charter rule 15: the held text scanned entire "
        "(the arXiv HTML's extracted text -- no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', "
        "'Bickford', 'scroll' or 'coordinate'); the built "
        "tracker scanned (all six full names zero times; "
        "'Chuang' four times -- twice Chuang Tzu, twice this "
        "book's own citations of the paper at Chapters 56 and "
        "72; 'DoLa' nine times, every one the cited method); "
        "Will's Twitter archive (download of 2026-11-21) "
        "searched entire (all six names and 'DoLa' zero times "
        "in the tweets and the likes); the web searched twice, "
        "the work's authors with phext and the work's title "
        "with phext (no tie in either).",
    ),
    "1.1.1/1.1.1/75.1.3": (
        "True",
        "verified",
        "The house check for Paper 057, run by Emise 2026-11-25: "
        "the paper's printed arithmetic recomputed from the held "
        "text and the held dataset, by declaration through the "
        "house pre-processor's check harness (one hundred "
        "thirty-seven checks, one hundred thirty-seven pass, "
        "none at tension, none failing: the artifact census -- "
        "8,476 rows, mathematics 6,142, physics 2,334, English "
        "2,125, Chinese 6,351, open-ended 6,728, theorem-proving "
        "1,748, multimodal 4,869 with mathematics 2,911 and "
        "physics 1,958; all twenty-two subfield counts of "
        "Table 9; the answer-type census closing on 6,728; "
        "Table 4's headline averages recomputed as "
        "micro-averages over the artifact's subset sizes -- "
        "GPT-4V 21.70, 10.74 and 17.97, the text-only block "
        "31.01, 32.00, 16.24 and 16.24, DeepSeekMath 18.09; "
        "Table 5's competition counts summing to 2,403; "
        "Table 8's rows micro-averaging to 12.99 and 11.44 "
        "against Table 4's 12.71 and 12.29; the five-times "
        "ratios 5.25 against Yi-VL-34B and 4.92 against "
        "LLaVA-NeXT-34B) -- as recorded at 75.1.3, where the "
        "two hand fallbacks (the parquet census by kept script, "
        "no harness shape reading parquet; the reference count "
        "of 53 by heading scan, the refs leg having returned "
        "zero on the unnumbered author-year list) are named "
        "as fallbacks.",
    ),
    "1.1.1/1.1.1/75.1.6": (
        "True",
        "verified",
        "The author check for Paper 057, run by Emise 2026-11-25 "
        "under charter rule 15: the held text scanned entire "
        "(the arXiv HTML's extracted text -- no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', "
        "'Bickford' or 'scroll'; 'coordinate' once, for polar "
        "coordinates); the built tracker scanned (all fourteen "
        "full names zero times; the surnames standing for "
        "others -- 'He' forty-five times, 'Luo' nine, 'Liu' "
        "seventy-nine, 'Zhang' eighty-three; 'Hu' and 'Qi' "
        "zero times as words); Will's Twitter archive "
        "(download of 2026-11-21) searched entire (all fourteen "
        "names and 'OlympiadBench' zero times in the tweets "
        "and the likes; 'Olympiad' three times in the likes, "
        "all generic); the web searched twice, the work's "
        "title and lead author with phext and the senior "
        "authors with phext (no tie in either).",
    ),
    "1.1.1/1.1.1/76.1.3": (
        "True",
        "verified",
        "The house check for Paper 058, run by Emise 2026-11-25: "
        "the artifact's structure verified and all thirty of the "
        "key's entries re-derived from their problem statements "
        "by kept scripts (check_answers.py, check_answers2.py, "
        "check_answers3.py -- forty-one checks, forty-one exact: "
        "the census -- thirty rows, columns id, problem, "
        "solution, answer, url, year; identifiers 60 to 89 "
        "without a gap; sittings fifteen and fifteen by their "
        "urls; every answer a bare integer in [0, 999], seven "
        "zero-padded -- and the thirty derivations: exact "
        "algebra and whole enumeration for twenty-seven, exact "
        "enumeration in Q(sqrt2, sqrt3) for the dodecagon's 315 "
        "rectangles, a four-million-point root count "
        "cross-checked from the other graph for the sawtooth "
        "intersections (385), a numeric two-angle solve for the "
        "hexagon whose side reads 80.0000 from all three of the "
        "triangle's sides), and the year pair's census "
        "arithmetic by declaration through the house "
        "pre-processor's check harness (fifteen declarations, "
        "fifteen pass: the 2024 key's sum 8,762 against the "
        "2025 key's 8,344, sitting I outweighing sitting II in "
        "both years, four values shared between the keys) -- as "
        "recorded at 76.1.3, where the two configurations fixed "
        "by the artifact's own solution strings (I-14's row "
        "resting on BC; II-14's internal and external "
        "tangencies) are named.",
    ),
    "1.1.1/1.1.1/76.1.6": (
        "True",
        "verified",
        "The author check for Paper 058, run by Emise 2026-11-25 "
        "under charter rule 15: the held material scanned entire "
        "(the card and the data file's text dump -- no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', "
        "'Bickford' or 'scroll'; 'coordinate' seventeen times, "
        "all ordinary mathematics inside problems and "
        "solutions); the built tracker scanned ('HuggingFaceH4' "
        "zero times before this chapter; 'AIME 2024' five times, "
        "all citing chapters' score reports); Will's Twitter "
        "archive (export of 2026-11-21) searched entire "
        "('HuggingFaceH4', 'aime_2024' and 'AIME 2024' zero "
        "times in tweets and likes; 'HuggingFace' five times in "
        "the likes, all generic); the web searched twice, the "
        "team with phext and the team with Bickford, Exocortex "
        "and Mirrorborn (no tie in either; the one Bickford "
        "surfaced is Douglas Bickford, a different person).",
    ),
    "1.1.1/1.1.1/77.1.3": (
        "True",
        "verified",
        "The house check for Paper 059, run by Emise 2026-11-25: "
        "the paper's printed arithmetic recomputed by declaration "
        "through the house pre-processor's check harness "
        "(p059.check -- twenty-seven declarations, twenty-seven "
        "pass: Table 1's guidance ladder and ablation costs on "
        "ImageNet-512, the EDM2-XXL records, the unconditional "
        "line, the ImageNet-64 records; Section 4's synthetic-"
        "degradation recovery; Appendix C's toy census, 127 x 8 "
        "= 1,016 and 1,016 x 2 = 2,032; Algorithm 1's snapshot "
        "ratio, 134,217 of 2,147,483 = T/16; Appendix B.1's "
        "energy bookkeeping, 30,000 evaluations at 2-5 kWh "
        "closing exactly on the stated 60-150 MWh; the +11% "
        "added training cost recomputed as 1/(2.7 x 3.5) = "
        "0.1058) -- as recorded at 77.1.3, where the scores "
        "themselves, generations of 50,000 images, are named as "
        "not rerunnable from this desk and stand attributed",
    ),
    "1.1.1/1.1.1/77.1.6": (
        "True",
        "verified",
        "The author check for Paper 059, run by Emise 2026-11-25 "
        "under charter rule 15: the held paper scanned entire "
        "(no 'phext', 'phextura', 'Exocortex', 'Mirrorborn', "
        "'CYOA', 'SBOR', 'Bickford' or 'scroll'; 'coordinate' "
        "once, the ordinary geometry of Appendix C); the built "
        "tracker scanned for all six surnames (zero occurrences "
        "each; 'autoguidance' once, in Paper 038's concept "
        "1.2.525; 'EDM2' zero); Will's Twitter archive (export "
        "of 2026-11-21) searched entire (four surnames and "
        "'autoguidance' zero in tweets and likes; 'Aila' and "
        "'Laine' zero at word boundary, their raw counts being "
        "substrings of other words; Jaakko Lehtinen's handle "
        "once, in Will's tweet of 2017-10-28 linking Lehtinen's "
        "face-morphing demo post -- exposure to his graphics "
        "work, not contact); the web searched twice, the "
        "authors with phext and the authors with Bickford, "
        "Exocortex and Mirrorborn (no tie in either; the one "
        "Bickford surfaced is Douglas Bickford, a different "
        "person)",
    ),
    "1.1.1/1.1.1/78.1.3": (
        "True",
        "verified",
        "The house check for Paper 060, run by Emise 2026-11-25: "
        "the paper's printed arithmetic recomputed by declaration "
        "through the house pre-processor's check harness "
        "(p060.check -- ten declarations, ten pass: the parameter "
        "counts 0.79M of 9.48M = 0.0833, the abstract's 'less than "
        "10%', and their ratio exactly 12.00, the '1/12' of "
        "Figures 2 and 10; Appendix B's two censuses, the "
        "decision tree's 2^(4+1) - 1 = 31 and the 2-layer "
        "network's 21 x 100 = 2,100; Section 5.4's printed solver "
        "errors at 40 in-context samples, the looped 6.12e-04 "
        "below the standard transformer's 0.0017 by 2.78 and "
        "above the Lasso's 1.32e-04 by 4.64, as the paper's own "
        "clarification states) -- as recorded at 78.1.3, where "
        "the results themselves, training runs and probings, are "
        "named as not rerunnable from this desk and stand "
        "attributed, and the two hand counts (the bibliography's "
        "60 entries; Appendix G's Table 2 census, 6-3-1) are "
        "recorded as hand work",
    ),
    "1.1.1/1.1.1/78.1.6": (
        "True",
        "verified",
        "The author check for Paper 060, run by Emise 2026-11-25 "
        "under charter rule 15: the held paper scanned entire "
        "(no 'phext', 'phextura', 'Exocortex', 'Mirrorborn', "
        "'CYOA', 'SBOR', 'Bickford' or 'scroll'; 'coordinate' "
        "three times, the decision tree's branching coordinate "
        "of Appendix A and its evaluation); the built tracker "
        "scanned for all four names ('Nowak' and "
        "'Papailiopoulos' zero; 'Liu Yang' zero -- the book's "
        "Yangs are other people; Kangwook Lee present as a "
        "co-author of Papers 043 and 050); Will's Twitter "
        "archive (export of 2026-11-21) searched entire (Nowak, "
        "Papailiopoulos and 'Liu Yang' zero in tweets and likes; "
        "Kangwook Lee exactly as already recorded -- Will's "
        "tweets of 2024-09-27 and 2025-04-25 addressing him, "
        "the second naming phext, documented at 61.1.6 and "
        "68.1.6 as contact with no uptake); the web searched "
        "twice, the authors with phext and the authors with "
        "Bickford, Exocortex and Mirrorborn (no tie in either; "
        "the searches surface the group's own University of "
        "Wisconsin record and Lee's public CV)",
    ),
    "1.1.1/1.1.1/79.1.3": (
        "True",
        "verified",
        "The house check for Paper 061, run by Emise 2026-11-25: "
        "the paper's printed arithmetic recomputed by declaration "
        "through the house pre-processor's check harness "
        "(p061.check -- fourteen declarations, fourteen pass: the "
        "LLaMA-30B CNN-DM factKB ratio 87.8/76.8 = 1.1432, the "
        "abstract's '14.3%' exact; the GPT-Neo 20B conflict ratios "
        "57.3/37.1 = 1.5445, the printed '54.4%', and 36.8/16.1 = "
        "2.2857, the printed '128%'; the two candidate referents "
        "of the introduction's '2.9x' recomputed at 3.9271 and "
        "1.9612, neither closing; the independence property's "
        "coefficient identity (1 + alpha) - alpha = 1 at the "
        "paper's summarization setting) -- as recorded at 79.1.3, "
        "where the results themselves, generation runs over four "
        "model families, are named as not rerunnable from this "
        "desk and stand attributed, the two prose percentages "
        "that fail against Table 2 and the unreferented "
        "multiplier are carried as caveats at 79.1.4, and the "
        "two hand counts (the win censuses of Tables 2 and 3, 48 "
        "of 48 and 22 of 24; the bibliography's 34 entries) are "
        "recorded as hand work",
    ),
    "1.1.1/1.1.1/79.1.6": (
        "True",
        "verified",
        "The author check for Paper 061, run by Emise 2026-11-25 "
        "under charter rule 15: the held paper scanned entire "
        "(no 'phext', 'phextura', 'Exocortex', 'Mirrorborn', "
        "'CYOA', 'SBOR', 'Bickford' or 'scroll', and no "
        "'coordinate' either); the built tracker scanned for all "
        "six names (all zero -- the book's Shis and Hans are "
        "other people, and the two senior names ride only in the "
        "queue's record of Li et al. 2022); Will's Twitter "
        "archive (export of 2026-11-21) searched entire as data "
        "(all six names and the printed handles swj0419 and "
        "xhan77 zero in tweets and likes; the substring 'yih' "
        "only inside t.co shortlinks and the handle @yihyunCS, "
        "another person; the single 'context-aware' like an "
        "unrelated writing-hints post); the web searched twice, "
        "the authors with phext and the paper with Bickford, "
        "Exocortex and Mirrorborn (no tie in either; the "
        "searches surface the group's own ACL Anthology record "
        "and the paper's survey citations)",
    ),
    "1.1.1/1.1.1/80.1.3": (
        "True",
        "verified",
        "The house check for Paper 062, run by Emise 2026-11-25: "
        "the paper's printed arithmetic recomputed by declaration "
        "through the house pre-processor's check harness "
        "(p062.check -- eighteen declarations, eighteen pass: the "
        "LAMBADA gain 81.3/73.6 = 1.1046; Table 13's improvement "
        "column 574/419 = 1.3699, 546/289 = 1.8893, 538/284 = "
        "1.8944 and the inverse perplexity ratio 0.111/0.090 = "
        "1.2333, against the printed 137%, 189%, 189% and 123%; "
        "the confusion-matrix accuracies recomputed entire at 73 "
        "(gamma = 1) and 86 (gamma = 1.25); the Bloom zero-shot "
        "move 15.81/14.16 = 1.1165; the one cell breaking Section "
        "3.3.2's 'uniformly', 10.9/11.0 = 0.9909; Section 3.4's "
        "combination count against its own marginals, 25 x 46 = "
        "1150 against the printed 1740; the entropy pair 5.4 - "
        "4.7 = 0.7) -- as recorded at 80.1.3, where the results "
        "themselves, generation runs over fifteen models, are "
        "named as not rerunnable from this desk and stand "
        "attributed, the duplicated 6B code column, the "
        "incomplete exception list, the short-summing confusion "
        "matrices and the assistant study's census are carried "
        "as caveats at 80.1.4, and the four hand counts (the "
        "Figure 2 win census, 101 wins in 135 paired cells; the "
        "bibliography's 85 entries and 79 unique works; the "
        "identity of appendix Tables 6 and 7; the Appendix G "
        "prompt lists) are recorded as hand work",
    ),
    "1.1.1/1.1.1/80.1.6": (
        "True",
        "verified",
        "The author check for Paper 062, run by Emise 2026-11-25 "
        "under charter rule 15: the held paper scanned entire "
        "(no 'phext', 'phextura', 'Exocortex', 'Mirrorborn', "
        "'CYOA', 'SBOR', 'Bickford' or 'scroll', and no "
        "'coordinate' either); the built tracker scanned for all "
        "six names (Sanchez once, in the book's own frontier "
        "record of this paper; Spangher, Ammanamanchi, Biderman, "
        "Honglu Fan and Elad Levi zero -- the book's Fans are "
        "other people and its Levis are mathematics); Will's "
        "Twitter archive (export of 2026-11-21) searched entire "
        "as data (77,512 texts; all six names, the printed "
        "handle BlancheMinerva, the method's name and the "
        "paper's title zero in tweets and likes; the word 'Levi' "
        "twice, both Levi-Civita); the web searched twice, the "
        "authors with the paper and with phext, Bickford and "
        "Exocortex (no tie in either; the searches surface the "
        "paper itself, its ICML 2024 form and its OpenAlex "
        "record)",
    ),
    "1.1.1/1.1.1/81.1.3": (
        "True",
        "verified",
        "The house check for Paper 063, run by Emise 2026-11-25: "
        "the paper's printed arithmetic recomputed by declaration "
        "through the house pre-processor's check harness "
        "(p063.check -- forty-seven declarations, forty-seven "
        "pass, every sum declared as a chain of two-term steps "
        "after a probe on this pass established that the harness's "
        "arith parser is positional: it evaluates a line's first "
        "binary operation and compares it against the line's "
        "third and fourth numeric tokens, so multi-term sums are "
        "not checked as written; the ranking table's beta = 0 row "
        "summing to 579.3 with mean 72.4125 against the printed "
        "72.4; the math table's row averages closing entire (the "
        "7B greedy row at 20.4, the 65B majority-vote row at 64.3 "
        "with MATH excluded by the paper's footnote); the clean "
        "deltas 56.8 - 51.0 = 5.8 and 29.8 - 23.8 = 6.0; the "
        "error census's sums 54 and 52; the sampled-generation "
        "gain 51.1 - 44.6 = 6.5; the bare FLOP ratio 1.5/65.2 = "
        "0.0230 (the printed 3.25% total being the paper's own "
        "appendix estimate, attributed); the FLAN-T5 gain 17.4 - "
        "16.4 = 1.0; the fully-trained amateur's harm 51.0 - "
        "49.9 = 1.1) -- as recorded at 81.1.3, where the results "
        "themselves, generation runs over the LLaMA family, are "
        "named as not rerunnable from this desk and stand "
        "attributed, the six printed summary numbers that "
        "disagree with their own rows (the ranking table's two "
        "guided-row averages, the two GSM8K deltas of Table 6, "
        "the two factual-recall deltas of Table 21) are carried "
        "as caveats at 81.1.4 with the declarations stating the "
        "recomputations, and the hand work (the full "
        "recomputation record p063/verify_tables.py; the "
        "bibliography's 36 references parsed and classified by "
        "p063/refs_frontier.py, the probable tier hand-verified "
        "by title identity) is recorded as hand work",
    ),
    "1.1.1/1.1.1/81.1.6": (
        "True",
        "verified",
        "The author check for Paper 063, run by Emise 2026-11-25 "
        "under charter rule 15: the held paper scanned entire "
        "(no 'phext', 'phextura', 'Exocortex', 'Mirrorborn', "
        "'CYOA', 'SBOR', 'Bickford' or 'scroll', and no "
        "'coordinate' either); the built tracker scanned for "
        "both names (Sean O'Brien zero under either apostrophe; "
        "Mike Lewis four times, all of them the book's own Paper "
        "061 filing of him; the surname's fourteen hits adding "
        "only bibliography bylines, Fan et al. 2018 and Li et al. "
        "2022 among them); Will's Twitter archive (export of "
        "2026-11-21) searched entire as data (77,512 texts; "
        "'Sean O'Brien', 'Mike Lewis', the word 'contrastive' "
        "and the paper's title zero in tweets and likes; the "
        "O'Brien hits are other people and the five 'Lewis' hits "
        "are C.S. Lewis, Daniel Day-Lewis and their like); the "
        "web searched twice, the authors with the paper and with "
        "phext, Bickford and Exocortex (no tie in either; the "
        "second surfaces unrelated same-name records entire)",
    ),
    "1.1.1/1.1.1/82.1.3": (
        "True",
        "verified",
        "The house check for Paper 064, run by Emise 2026-11-25: "
        "the paper's printed arithmetic recomputed by declaration "
        "through the house pre-processor's check harness "
        "(p064.check -- forty-two declarations, forty-two pass, "
        "every sum declared as a chain of two-term steps under "
        "the standing rule from leg 24, the harness's arith "
        "parser being positional; Table 3's category sums 984.9, "
        "397.98 and 1,021.8 closing to the total 2,404.68 million "
        "tokens; Table 2's five deltas +5.00, +2.52, +3.34, +1.73 "
        "and +1.86; Table 1's headline gain 70.7 - 46.3 = 24.4, "
        "the conceded dip 62.1 - 61.6 = 0.5, and the unquoted "
        "harms 2.4, 5.4, 7.2, 1.3 and 3.0 against their cells; "
        "Table 7's placement differences 2.2 and 6.3; the "
        "capacity design identities 640,000 x 15.6 = 9,984,000 "
        "and 2 x 5,000,000 = 10,000,000; the LoRA ratio 6,078,464 "
        "/ 3,218,828,288 = 0.001888) -- as recorded at 82.1.3, "
        "where the results themselves, training runs over GPT-2 "
        "and LLaMA-3.2-3B, are named as not rerunnable from this "
        "desk and stand attributed, the three summary overruns "
        "(Section 4.3's blanket claim against Table 1's six "
        "below-base cells; the corpus's printed 2.3 billion "
        "against its table's 2,404.68 million; the headline "
        "comparison's figure-only 61.15 baseline) are carried as "
        "caveats at 82.1.4 with the declarations stating the "
        "recomputations, and the hand work (the full "
        "recomputation record p064/verify_tables.py -- Table 1's "
        "monotonicity audit, the exact entropy values, Table 2's "
        "small-denominator readings and both mod-23 worked "
        "examples; the bibliography's 50 references parsed and "
        "classified by p064/refs_frontier.py, its probable tier "
        "hand-verified by title identity) is recorded as hand "
        "work",
    ),
    "1.1.1/1.1.1/82.1.6": (
        "True",
        "verified",
        "The author check for Paper 064, run by Emise 2026-11-25 "
        "under charter rule 15: the held paper scanned entire "
        "(no 'phext', 'phextura', 'Exocortex', 'Mirrorborn', "
        "'CYOA', 'SBOR', 'Bickford' or 'scroll', and no "
        "'coordinate' either); the built tracker scanned for "
        "all nine names (each zero; the book's Tianyus are "
        "Tianyu Zheng of Paper 042 and Tianyu Zhang of Paper "
        "055, its Hanwen is Hanwen Du of Paper 044; the "
        "surnames' hits -- Zhang 105, Zhou 46, Shi 41, Qin 17, "
        "Zhu 16 -- are other researchers and bibliography "
        "bylines, and 'Duan' and 'Banerjee' occur nowhere); "
        "Will's Twitter archive (export of 2026-11-21) searched "
        "entire as data (77,512 texts; all nine names, the "
        "paper's title and the phrase 'virtual logic depth' "
        "zero in tweets and likes, the few surname hits being "
        "substrings of other words); the web searched twice, "
        "the authors with the paper and with phext, Bickford "
        "and Exocortex (no tie in either; the first surfaces "
        "the paper itself, its arXiv record, its ICLR 2026 "
        "review mirror and independent discussion, the second "
        "unrelated same-name records entire)",
    ),
    "1.1.1/1.1.1/83.1.3": (
        "True",
        "verified",
        "The house check for Paper 065, run by Emise 2026-11-25: "
        "the work's own claims recomputed against the held "
        "deposit itself, by declaration through the house "
        "pre-processor's check harness (p065.check -- "
        "twenty-nine declarations, twenty-nine pass, the "
        "harness's arith grammar evaluating each expression "
        "entire under the amendment of EE 629; the deposit's "
        "zip verified byte-for-byte against the Zenodo "
        "record's own stated md5 before any count was taken: "
        "1,805,987 bytes, md5 1edd09dc16ff3deda2f77b9efddd670; "
        "the record's version (v0.4, the full string standing in the chapter prose) and date 2023-12-04; the "
        "README's 'over 60 standard academic benchmarks' "
        "against 67 task directories, and its 'hundreds of "
        "subtasks and variants' against 1,459 distinct task "
        "names and 65 group names across 1,501 task YAML "
        "files, 1,432 of them parseable by a plain YAML "
        "reader; the tree census closing at 2,442 files, its "
        "six largest kinds summing to 2,058; seven model "
        "backends; the model API's two loglikelihood "
        "definitions and one generate_until; the acc_norm "
        "division by character length at its one place in the "
        "task API; the janitor's 13-gram width as filed; the "
        "library against the book's queue -- GSM8K (rank 36) "
        "present in three files, AIME, HumanEval, MBPP and "
        "OlympiadBench occurring zero times; the citation "
        "forms closing as differences, 24 - 17 = 7 and "
        "30 - 24 = 6) -- as recorded at 83.1.3, where no "
        "model was run from this desk and every score the "
        "harness exists to produce stands attributed, the "
        "deposit's three-way citation disagreement and the "
        "version-of-record library's absences are carried as "
        "caveats at 83.1.4 with the declarations stating the "
        "recomputations, and the hand work (the artifact "
        "census p065/census_artifact.py -- the tree and "
        "library counts the declarations read, its first "
        "inline count of 841 task names superseded by the "
        "parsed 1,459 recorded in the script; the "
        "pre-processor's references and frontier legs "
        "returning 0 on the README, its library classified "
        "by hand at 83.3.1) is recorded as hand work",
    ),
    "1.1.1/1.1.1/83.1.6": (
        "True",
        "verified",
        "The author check for Paper 065, run by Emise "
        "2026-11-25 under charter rule 15: the held deposit "
        "scanned entire, all 2,442 files (no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', "
        "'SBOR' or 'Bickford'; 'scroll' 36 times, every one "
        "the SCROLLS benchmark's name; 'coordinate' 39 "
        "times, BLiMP's coordinate structure, BBH's geometry "
        "and the model-written evaluations' prompts -- the "
        "ordinary words of the field, none of it Will's "
        "addressing); the built tracker scanned for all "
        "twenty-four names (twenty-three zero; Stella "
        "Biderman standing from Paper 062, the harness "
        "already named in that chapter's bibliography; the "
        "book's Gao is Weihao Gao of Paper 039, its Zous and "
        "Lis other people and bylines, and 'Muennighoff', "
        "'Sutawika', 'Schoelkopf' and 'Phang' absent even as "
        "surnames); Will's Twitter archive (export of "
        "2026-11-21) searched entire as data (77,512 texts; "
        "all twenty-four names and the work's title zero in "
        "tweets and likes; 'EleutherAI' four times, naming "
        "none of the twenty-four and no term of Will's); the "
        "web searched twice, the authors with the work and "
        "with phext, Bickford and Exocortex (no tie in "
        "either; the first surfaces the deposit, its "
        "documentation and independent walkthroughs, the "
        "second the collective's public record entire)",
    ),
    "1.1.1/1.1.1/84.1.3": (
        "True",
        "verified",
        "The house check for Paper 066, run by Emise 2026-11-25: "
        "the work's claims recomputed against the held artifact "
        "itself -- the HumanEvalPlus dataset in the two states "
        "bracketing the version of record -- by declaration "
        "through the house pre-processor's check harness "
        "(p066.check -- thirty-five declarations, thirty-five "
        "pass: the artifact census entire, 164 tasks with their "
        "nine keys; base inputs summing 1,570, averaging "
        "9.5732, median 7, min 1, max 105; plus inputs summing "
        "123,741 in the state packed 2023-09-30 and 123,739 in "
        "the state packed 2023-11-13, median 974, min 2, max "
        "1,000 in both; totals 125,311 and 125,309, averages "
        "764.0915 and 764.0793, median 982.5, min 12, max "
        "1,100; the contract markers counted present in all "
        "164 rows in both states against the printed 83; the "
        "defect arithmetic 5 + 10 + 3 = 18 of 164 (11.0 "
        "percent); the population 18 + 8 = 26; the ratios 47.5 "
        "and 79.6; the three printed percentages that "
        "recompute exactly, 18.54, 17.57 and 14.08 percent; "
        "and the two commercial percentages that do not, 13.39 "
        "and 13.80 against the printed 12.6 and 13.1) -- as "
        "recorded at 84.1.3, where no model was run from this "
        "desk and every score the work exists to produce "
        "stands attributed, the unrecomputable up-to maxima, "
        "the stray 774.8, the contract gap and the mini "
        "suite's drift carried as caveats at 84.1.4 with the "
        "declarations stating the recomputations, and the "
        "hand work (the artifact census census_artifact.py -- "
        "the dataset counts the declarations read, run "
        "against both held states; the Table 3 analysis "
        "table3_analysis.py over the hand-extracted tables; "
        "the fallback table extraction extract_tables.py, "
        "the pre-processor's own extraction returning empty "
        "cells on this paper's HTML; the check harness's "
        "jsonl-intfield counting string-encoded integers "
        "rather than JSON numbers, probe-verified on the "
        "node) is recorded as hand work",
    ),
    "1.1.1/1.1.1/84.1.6": (
        "True",
        "verified",
        "The author check for Paper 066, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (59,508 characters; no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', "
        "'SBOR' or 'Bickford'; 'scroll' and 'coordinate' "
        "zero times each -- the work contains none of Will's "
        "terms in any sense); the built tracker scanned for "
        "all four names (zero each; the surnames crowds -- "
        "Liu 116 times, Wang 95, Zhang 120, Xia 44 -- every "
        "one another person or a bibliography byline of "
        "other works); Will's Twitter archive (export of "
        "2026-11-21) searched entire as data (77,512 texts; "
        "all four names, the work's title and 'EvalPlus' "
        "zero in tweets and likes); the web searched twice, "
        "the authors with the work and with phext, Bickford "
        "and Exocortex (no tie in either; the first surfaces "
        "the paper, its arXiv record and its NeurIPS "
        "proceedings form, the second the authors' "
        "institutional pages and the paper's citation wake)",
    ),
    "1.1.1/1.1.1/85.1.3": (
        "True",
        "verified",
        "The house check for Paper 067, run by Emise 2026-11-25: "
        "the work's internal arithmetic recomputed against the "
        "held text and its extracted tables -- by declaration "
        "through the house pre-processor's check harness "
        "(p067.check -- seventeen declarations, seventeen "
        "pass: the four headline preference ratios as sums of "
        "the second table's per-row ratios, 15.84, 38.61, 8.55 "
        "and 21.32 against six times the printed 2.6, 6.4, 1.4 "
        "and 3.5; nine table-shape counts over the extraction's "
        "twenty-five tables; four named-cell standings) -- and "
        "by hand (verify_tables.py: the diversity identity "
        "over the three appendix tables, fifty-seven rows, "
        "worst deviation 0.0050; the first table's contrastive "
        "rows against the appendix's full tables, eighteen of "
        "eighteen values; the ablation appendix's full-CD row "
        "identical to the main table's search row; appendix "
        "A's rankings as claimed; the NetMessage contrast "
        "10.53 recomputed, inside the printed inputs' rounding "
        "envelope; appendix C's mutual-information identity "
        "exact to 1.8e-15 over two thousand draws; the second "
        "table's twenty-four triples summing to one; the "
        "beamprefix appendix's reprint faithful) -- as "
        "recorded at 85.1.3, where no model was run from this "
        "desk and every generation score stands attributed, "
        "the duplicated ablation row, the wage that follows "
        "from neither printed time, the cross-family claim "
        "and the caption's third scale carried as caveats at "
        "85.1.4, and the hand work recorded as hand work",
    ),
    "1.1.1/1.1.1/85.1.6": (
        "True",
        "verified",
        "The author check for Paper 067, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (100,015 characters; no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', "
        "'SBOR' or 'Bickford'; 'coordinate' zero times; "
        "'scroll' four times, every one inside the work's "
        "appendix of generated examples in the art sense); "
        "the built tracker scanned for all eight names (the "
        "six new authors' full names zero each -- the "
        "surnames crowds of other people and bibliography "
        "bylines, Holtzman once as a co-author named in an "
        "earlier chapter's check; Zettlemoyer and Lewis "
        "standing as returning authors of Papers 061 and "
        "063); Will's Twitter archive (export of 2026-11-21) "
        "searched entire as data (all eight names and the "
        "phrase 'contrastive decoding' zero); the web "
        "searched twice, the authors with the work and with "
        "phext, Bickford and Exocortex (no tie in either; "
        "the first surfaces the paper, its arXiv record and "
        "its ACL proceedings form)",
    ),
    "1.1.1/1.1.1/86.1.3": (
        "True",
        "verified",
        "The house check for Paper 068, run by Emise 2026-11-25: "
        "the work's internal arithmetic recomputed against the "
        "held text and its extracted tables -- by declaration "
        "through the house pre-processor's check harness "
        "(p068.check -- six declarations, six pass: the two "
        "results tables' shapes in the extraction, eighteen "
        "and twenty-one rows, and four named-cell standings) "
        "-- and by hand (verify_tables.py: Inception score "
        "strictly increasing in all six columns of the two "
        "tables; the FID minima located per column -- 0.1 in "
        "all three columns of the 64 by 64 table, 0.3 at 256 "
        "and 1024 steps and 0.4 at 128 steps on the 128 by "
        "128; the w = 4.0 comparison against BigGAN-deep at "
        "its best-IS truncation won on both metrics at every "
        "step count; the six appendix figure captions "
        "identical to the tables' cells; the p_uncond = 0.5 "
        "frontier dominated entire under the envelope "
        "reading, its Inception score the lowest in every "
        "cell; the 256-step and 1024-step FID curves within "
        "0.21 over the fourteen strengths; the section 3.1 "
        "identity exact as distributions to 2.2e-16 over two "
        "thousand draws, and the guided combination's "
        "log-space identity to 7.1e-15) -- as recorded at "
        "86.1.3, where no model was run from this desk and "
        "every generation score stands attributed, the "
        "summary sentence that inverts the tables' FID "
        "behaviour, the step-count-dependent ADM-G comparison "
        "and Figure 5's legend carried as caveats at 86.1.4, "
        "and the hand work recorded as hand work",
    ),
    "1.1.1/1.1.1/86.1.6": (
        "True",
        "verified",
        "The author check for Paper 068, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (45,078 characters; no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', "
        "'SBOR' or 'Bickford'; 'scroll' and 'coordinate' zero "
        "times each); the built tracker scanned for both "
        "names (the full names zero each -- the surname Ho a "
        "crowd of 497 substring standings, other people's "
        "names and parts of words entire, and 'Salimans' five "
        "times, every one the byline of this queued work in "
        "the book's own prose about it); Will's Twitter "
        "archive (export of 2026-11-21) searched entire as "
        "data ('Tim Salimans' and the phrase 'classifier-free "
        "guidance' zero; the single 'Jonathan Ho' a user "
        "mention of Jonathan Howard, a different person); "
        "the web searched twice, the authors with the work "
        "and with phext, Bickford and Exocortex (no tie in "
        "either; the first surfaces the paper, its arXiv "
        "record and its teaching afterlife)",
    ),
    "1.1.1/1.1.1/87.1.3": (
        "True",
        "verified",
        "The house check for Paper 069, run by Emise 2026-11-25: "
        "the work's internal arithmetic recomputed against the "
        "held text and its extracted tables -- by declaration "
        "through the house pre-processor's check harness "
        "(p069.check -- thirteen declarations, thirteen pass: "
        "the eight results tables' shapes in the extraction, "
        "fifteen, three, six, six, five, nine, five and four "
        "rows, and five named-cell standings in the two tables "
        "whose cells the arm keeps) -- and by hand "
        "(verify_tables.py: the token arithmetic exact -- "
        "3072 analog bits for CIFAR-10, 12288 for ImageNet "
        "64 by 64, fifteen bits a token and 960 for the "
        "captioning sequences; the categorical section of "
        "Table 1 swept entire by the 6.93 model; the "
        "conditional uint8 score beating the continuous "
        "reproduction; Table 2's prose order exact; the "
        "captioning competitiveness measured -- BLEU-4 and "
        "ROUGE-L won at twenty steps, CIDEr never reached; "
        "Table 4's zero offset the worst cell of every row "
        "with gains of 13.7 to 17.0; Table 6's loss "
        "sensitivity recomputed; self-conditioning improving "
        "all four cells of Table 8; Table 9's default row "
        "identical to Table 2 and Figure 11's captions "
        "identical entire; the cosine schedule's endpoints "
        "and monotonicity verified; the DDIM step of "
        "Algorithm 4 round-tripping the forward noising to "
        "4.4e-16 over two thousand draws; the self-guidance "
        "combination algebraically the classifier-free form) "
        "-- as recorded at 87.1.3, where no model was run "
        "from this desk and every generation score stands "
        "attributed, the Figure 10 caption disagreements, "
        "the unstated captioning operating point, the "
        "best-over-sweep headline row and the abstract's "
        "ImageNet leg carried as caveats at 87.1.4, and the "
        "hand work recorded as hand work",
    ),
    "1.1.1/1.1.1/87.1.6": (
        "True",
        "verified",
        "The author check for Paper 069, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (67,596 characters; no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', "
        "'SBOR' or 'Bickford'; 'scroll' and 'coordinate' zero "
        "times each); the built tracker scanned for all three "
        "names ('Ting Chen' and 'Geoffrey Hinton' zero each -- "
        "the surnames Chen and Zhang crowds of other people "
        "and bibliography bylines entire -- and 'Ruixiang "
        "Zhang' five times, every one Paper 038's own record: "
        "Zhang a returning researcher of the book, checked "
        "again in full, his vector updated not redrawn); "
        "Will's Twitter archive (export of 2026-11-21) "
        "searched entire as data (neither new name and none "
        "of the work's phrases; 'Geoffrey Hinton' four times, "
        "every one quoted news of the Nobel coverage); the "
        "web searched twice, the authors with the work and "
        "with phext, Bickford and Exocortex (no tie in "
        "either; the first surfaces the paper, its arXiv "
        "record and its teaching afterlife)",
    ),
    "1.1.1/1.1.1/88.1.3": (
        "True",
        "verified",
        "The house check for Paper 070, run by Emise 2026-11-25: "
        "the work's internal arithmetic recomputed against the "
        "held text and its extracted tables -- by declaration "
        "through the house pre-processor's check harness "
        "(p070.check -- five declarations, five pass: the five "
        "tables' row counts in the extraction, one, fifteen, "
        "nine, three and five, the arm's cells emptied on this "
        "dialect) -- and by hand (verify_tables.py: Table 1 "
        "monotone in the budget on all thirteen rows and the "
        "Codex ladder strictly increasing with size at every "
        "budget; the prose's roundings exact where they are "
        "roundings -- 28.81 as 28.8, 13.17 as 13.2, 2.58 and "
        "7.59 as 2.6 and 7.6; Table 2's raw rows monotone on "
        "all three tiers and its filtered pass@1 above its raw "
        "pass@100 on the introductory tier; all eighteen "
        "timeout-inclusive brackets at or above their plain "
        "cells; Figure 1's caption and Section 1 in exact "
        "agreement at 37.7, 44.5 and 77.5; the estimator of "
        "equation (1) unbiased in simulation at n of 200 "
        "across four regimes while the naive plug-in "
        "underestimates in every regime, by 0.0905 at p of "
        "0.01 and k of 100; 164 problems at an average of 7.7 "
        "tests implying 1,262.8; the training filter's cut of "
        "179 to 159 gigabytes an 11.2 percent reduction) "
        "-- as recorded at 88.1.3, where no model was run "
        "from this desk and every generation score stands "
        "attributed, the abstract's GPT-J figure and sampling "
        "headline, Section 3.4's coarse equivalences and "
        "truncated figure, and the examination's two sizes "
        "carried as caveats at 88.1.4, and the hand work "
        "recorded as hand work",
    ),
    "1.1.1/1.1.1/88.1.6": (
        "True",
        "verified",
        "The author check for Paper 070, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (162,686 characters; no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', "
        "'SBOR' or 'Bickford'; 'scroll' and 'coordinate' zero "
        "times each); the built tracker scanned for all "
        "fifty-eight names (every one zero -- all fifty-eight "
        "authors new to the book, the largest byline it has "
        "taken in); Will's Twitter archive (export of "
        "2026-11-21) searched entire as data (eight of the "
        "names occur -- Jerry Tworek once, Greg Brockman "
        "eleven times, Alex Paino twice, Miles Brundage five "
        "times, Mira Murati four, Dario Amodei six, Ilya "
        "Sutskever twice, Wojciech Zaremba once -- every "
        "sampled context a user-mention record or quoted "
        "public discourse about public figures, none a tie "
        "to Will or his work; the work's own words in their "
        "public senses across the archive's years; the "
        "remaining fifty names zero); the web searched "
        "twice, the authors with the work and with phext, "
        "Bickford and Exocortex (no tie in either; the first "
        "surfaces the paper, its arXiv record and its long "
        "afterlife)",
    ),
    "1.1.1/1.1.1/89.1.3": (
        "True",
        "verified",
        "The house check for Paper 071, run by Emise 2026-11-25: "
        "the work's internal arithmetic recomputed against the "
        "held text and its extracted tables -- by declaration "
        "through the house pre-processor's check harness "
        "(p071.check -- six declarations, six pass: the six "
        "tables' row counts in the extraction, five, seven, "
        "five, six, ten and five, the arm's cells partial and "
        "shifted on this dialect) -- and by hand "
        "(verify_tables.py: both dataset splits closing on "
        "their printed totals, 974 and 23,914; the execution "
        "corpus closing at 5,236 train and 1,260 validation; "
        "the challenge audit's rates exact at 66 and 58 "
        "percent and its twelve percent the printed difference "
        "over 66; the overlap count, 32 of 974, at the printed "
        "3.3 percent; the dialog's error rate halved exactly, "
        "70 to 35; Table 2's edited set above the original in "
        "all six cells and its largest pair the introduction's "
        "own 63 to 79; Table 3's columns inside the prose's "
        "three ranges entire and the manual examination "
        "closing at thirty-eight; Table 5's largest cell 28.8 "
        "under the text's twenty-nine and its two-test columns "
        "at or below its one-test columns in all fourteen "
        "pairs; Table 6's fine-tuned columns above its "
        "few-shot columns in all six cells and Section 7's "
        "own attributions exact) -- as recorded at 89.1.3, "
        "where no model was run from this desk and every "
        "generation score stands attributed, the abstract's "
        "misassigned 83.8 percent, Section 4.2's problem count "
        "and Section 6.2's summary carried as caveats at "
        "89.1.4, and the hand work recorded as hand work",
    ),
    "1.1.1/1.1.1/89.1.6": (
        "True",
        "verified",
        "The author check for Paper 071, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (119,452 characters; no 'phext', "
        "'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', "
        "'SBOR' or 'Bickford'; 'scroll' and 'coordinate' zero "
        "times each); the built tracker scanned for all "
        "eleven names (ten zero; 'Charles Sutton' once, as a "
        "co-author of Paper 017 standing in its collective "
        "novelty line -- ten authors new to the book, Sutton "
        "returning, his vector drawn in this chapter's "
        "researchers entry from the collective drawing's "
        "share carried forward); Will's Twitter archive "
        "(export of 2026-11-21) searched entire as data (no "
        "author's name occurs at all; the work's own words in "
        "their public senses, 'program synthesis' four "
        "times); the web searched twice, the authors with the "
        "work and with phext, Bickford and Exocortex (no tie "
        "in either; the first surfaces the paper, its arXiv "
        "record and its afterlife of reviews)",
    ),
    "1.1.1/1.1.1/90.1.3": (
        "True",
        "verified",
        "The house check for Paper 072, run by Emise 2026-11-25: "
        "the work's internal arithmetic recomputed against the "
        "held text -- by declaration through the house "
        "pre-processor's check harness (p072.check -- seven "
        "declarations, seven pass: the single appendix table's "
        "shape at twenty-three rows by one column, its cells "
        "empty in the extraction on this dialect; the split "
        "closing at 8,500; the size ratio standing at 29.1667; "
        "the ablation difference at 15.4 points; the fallen "
        "share at 0.2524; two load-bearing sentences present) "
        "-- and by hand (verify_tables.py: twenty-three "
        "checks, twenty-three pass -- the split and the "
        "twenty-nine references closing; the related-dataset "
        "census as printed; the recipe stated in body and "
        "appendix and agreeing, epochs, dropout, the "
        "hundred-completion budget, the batch-size factor of "
        "four, the three-hundred-completion exception "
        "declared in the table's own note; the four base "
        "learning rates falling strictly with size; the error "
        "census standing inside its own appendix bound, 1.7 "
        "percent against below two; and the designed negative "
        "-- the body text's percentages exactly four, no "
        "headline solve rate standing in the text, the "
        "central comparison figure-borne only) -- as recorded "
        "at 90.1.3, where no model was run from this desk and "
        "every generation score stands attributed, the "
        "figure-borne comparison, the single largest-model "
        "run, the self-labelled naive extrapolation, the "
        "disclosed buggy calculator and the answer-only "
        "labels carried as caveats at 90.1.4, and the hand "
        "work recorded as hand work",
    ),
    "1.1.1/1.1.1/90.1.6": (
        "True",
        "verified",
        "The author check for Paper 072, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (42,677 characters; no 'phext', "
        "'Phext', 'scrollspace', 'Mirrorborn', 'Exocortex', "
        "'wbic16' or 'Bickford'; 'scroll' and 'coordinate' "
        "zero times each); the built tracker scanned for all "
        "twelve names (five zero; seven occurring only as "
        "co-authors of Paper 070, checked in full there -- "
        "seven authors returning, their vectors drawn in "
        "this chapter's researchers entry from their Paper "
        "070 balances on the standing basis, this filing's "
        "increments carried whole; 'Kaiser' once more as a "
        "surname in another work's byline); Will's Twitter "
        "archive (export of 2026-11-21) searched entire as "
        "data (one author as a mentioned account in another "
        "user's tweet, a metadata entry; one author twice, "
        "both the same quoted tweet about a company's "
        "funding round, carried twice in the export; neither "
        "touches phext); the web searched twice, the authors "
        "with the work and with phext, Bickford and "
        "Exocortex (no tie in either; the first surfaces the "
        "paper, its arXiv record, the laboratory's own "
        "announcement and independent reviews; the second's "
        "one surname hit a different Bickford entire)",
    ),
    "1.1.1/1.1.1/91.1.3": (
        "True",
        "verified",
        "The house check for Paper 073, run by Emise 2026-11-25: "
        "the work's internal arithmetic recomputed against the "
        "held text -- by declaration through the house "
        "pre-processor's check harness (p073.check -- twenty-"
        "eight declarations, twenty-seven pass and one at "
        "tension: the first table kept entire with its cells, "
        "its printed averages weighted by per-subject counts "
        "the work does not print, five rows beyond rounding "
        "grain of the unweighted mean and all within half a "
        "point; the split sum at 15,904 against the printed "
        "total of 15,908; the development set at five times "
        "fifty-seven; development and validation together at "
        "1,825; the abstract margin at 18.9 points; the test "
        "mean at exactly 247 to a subject; nineteen "
        "load-bearing sentences present) -- and by hand "
        "(verify_tables.py: twenty-four checks, twenty-four "
        "pass -- the first table against the appendix "
        "restatements cell-for-cell for the three models both "
        "print; the second table's fifty-seven tasks and its "
        "supercategories summing to fifty-seven; the "
        "appendix's worked-example figures running 14 to 70, "
        "one to a task; the thirty-two references counted; "
        "the minimum-size consistency; and the designed "
        "negative -- the printed total exceeding the sum of "
        "its printed splits by exactly four) -- as recorded "
        "at 91.1.3, where no model was run from this desk and "
        "every accuracy stands attributed, the per-task "
        "accuracies figure-borne entire but for the extremes "
        "the text names, the expert line a construction, the "
        "sizes the work's own labels and the calibration "
        "headline a maximum, carried as caveats at 91.1.4, "
        "and the hand work recorded as hand work",
    ),
    "1.1.1/1.1.1/91.1.6": (
        "True",
        "verified",
        "The author check for Paper 073, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (77,887 characters; no 'phext', "
        "'Phext', 'scrollspace', 'Mirrorborn', 'Exocortex', "
        "'wbic16' or 'Bickford'; 'scroll' and 'coordinate' "
        "zero times each); the built tracker scanned for all "
        "seven names (six zero; one occurring four times, "
        "only as a co-author of Paper 065, checked in full "
        "there -- one author returning, his vector drawn in "
        "this chapter's researchers entry from his Paper 065 "
        "balance on the standing basis, this filing's "
        "increments carried whole; 'Hendrycks' five times, "
        "bibliography and queue mentions of his other works; "
        "'Song' seven times, other people entire); Will's "
        "Twitter archive (export of 2026-11-21) searched "
        "entire as data (no author's name at all, and not "
        "the work's title); the web searched twice, the "
        "authors with the work and with phext, Bickford and "
        "Exocortex (no tie in either; the first surfaces the "
        "paper, its arXiv record, its ICLR 2021 notices and "
        "independent summaries; the second's hits Will's own "
        "phext publicity, in which no author appears)",
    ),
    "1.1.1/1.1.1/92.1.3": (
        "True",
        "verified",
        "The house check for Paper 074, run by Emise "
        "2026-11-25: the work's internal arithmetic "
        "recomputed against the held text -- by declaration "
        "through the house pre-processor's check harness "
        "(p074.check -- twenty-three declarations, "
        "twenty-three pass: the first table kept with its "
        "scores by the tables arm, its model-name column "
        "dropped by the extraction and read against the "
        "held text; the test gain at 7.9 points; the "
        "cross-split gap at 17.8 and the same-split gap at "
        "15.7; the caption's overshoot at 2.2; the "
        "per-pair word total at 50.4 and the derivable "
        "training total at 806,400 against the claimed 3.7 "
        "million, an excess of 2,893,600; the parameter "
        "ratio at 2.8629 on the printed sizes; the "
        "vocabulary uniques summing to 12,241; the "
        "majority margins at 0.5 and 0.4; seven "
        "load-bearing sentences present) -- and by hand "
        "(verify_tables.py: twenty-four checks, twenty-four "
        "pass -- the first table's eight rows cell-for-cell "
        "including the human row's empty test cell; BERT "
        "worst of the three models on both splits; the "
        "abstract's rounded figures against the printed "
        "94.9 and 77.1; the pivot accuracies printed, water "
        "75, spoon 90, freeze 66; the human score a majority "
        "vote on development data; the splits printed as "
        "round numbers only; the six seeding categories; "
        "the two qualification thresholds; and the three "
        "designed negatives) -- as recorded at 92.1.3, "
        "where no model was run from this desk and every "
        "accuracy stands attributed, the human score "
        "measured on validation only, the splits printed "
        "as round numbers only, the reported scores "
        "best-of-search and the key carrying unmeasured "
        "noise of its own, carried as caveats at 92.1.4, "
        "and the hand work recorded as hand work",
    ),
    "1.1.1/1.1.1/92.1.6": (
        "True",
        "verified",
        "The author check for Paper 074, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (41,051 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor' or 'bickford'; 'scroll' and "
        "'coordinate' zero times each); the built tracker "
        "scanned for all five names (all five zero -- no "
        "full name of any author stood in the book before "
        "this chapter; 'Bisk', 'Zellers' and 'Choi' zero at "
        "word boundary, the raw 'Choi' strings inside "
        "'Choice' and 'Choir' only; 'Gao' thirty-eight "
        "times, other people entire -- Leo Gao of Paper "
        "065 and the evaluation-harness bylines); Will's "
        "Twitter archive (export of 2026-11-21) searched "
        "entire as data (no author's name, and not 'piqa', "
        "'physical commonsense' or 'physical "
        "interaction'); the web searched twice, the "
        "authors with the work and with phext, exocortex "
        "and mirrorborn (no tie in either; the first "
        "surfaces the paper, its arXiv record, its AAAI "
        "proceedings entry and the authors' own pages; "
        "the second's hits other works citing these "
        "authors in unrelated fields)",
    ),
    "1.1.1/1.1.1/93.1.3": (
        "True",
        "verified",
        "The house check for Paper 075, run by Emise "
        "2026-11-25: the work's internal arithmetic "
        "recomputed against the held text -- by declaration "
        "through the house pre-processor's check harness "
        "(p075.check -- forty-eight declarations, "
        "forty-eight pass: the two releases' split sums at "
        "12,282 and 43,972; the filtered residue at 31,690; "
        "the AfLite fine-tuning subset at 6,000 and the "
        "embedded pool at 47,000; the human gaps at 14.9 "
        "and 34.6; the Winogender mean at 97.1 from its "
        "four cells; all ten printed gender gaps "
        "recomputed from their cells; the twins product at "
        "76,000 against the printed 77,000; the DPR split "
        "parts at 1,322 against the stated 1,332; fifteen "
        "load-bearing sentences present; the tables arm's "
        "row counts and kept cells) -- and by hand "
        "(verify_tables.py: twenty-three checks, "
        "twenty-three pass -- the third table's kept rows "
        "cell-for-cell with its dropped cells read against "
        "the held text, the fourth table entire with its "
        "XL row identical to the third table's RoBERTa "
        "row, the fifth table cell-for-cell but its two "
        "subscripted name cells, the five claimed "
        "state-of-the-art values standing and the two "
        "unclaimed tables rightly unclaimed, the "
        "round-grain closings, and the two designed "
        "negatives) -- as recorded at 93.1.3, where no "
        "model was run from this desk and every accuracy "
        "stands attributed, the construction totals "
        "printed as round numbers, the headline range "
        "mixing splits, the debiased training split's "
        "chance-level footnote and the 118K extrapolation "
        "carried as caveats at 93.1.4, and the hand work "
        "recorded as hand work",
    ),
    "1.1.1/1.1.1/93.1.6": (
        "True",
        "verified",
        "The author check for Paper 075, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (47,815 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor' or 'bickford'; 'scroll' and "
        "'coordinate' zero times each); the built tracker "
        "scanned for all four names (Sakaguchi and "
        "Bhagavatula zero -- no full name of either stood "
        "in the book before this chapter; Le Bras three "
        "times and Choi four, every standing Paper 074's "
        "filing entire, the two returning as that work's "
        "co-authors; the raw 'Choi' strings otherwise "
        "inside 'Choice' and 'Choir' only); Will's "
        "Twitter archive (export of 2026-11-21) searched "
        "entire as data (no author's name, and not "
        "'winogrande', 'winograd' or 'winograd "
        "schema'); the web searched twice, the authors "
        "with the work and with phext, exocortex and "
        "mirrorborn (no tie in either; the first surfaces "
        "the paper, its arXiv record, its AAAI "
        "proceedings form and the award notice for it; "
        "the second's hits other people and other fields "
        "entire, among them a different Sakaguchi, an "
        "immunologist)",
    ),
    "1.1.1/1.1.1/94.1.3": (
        "True",
        "verified",
        "The house check for Paper 076, run by Emise "
        "2026-11-25: the work's internal arithmetic "
        "recomputed against the held text -- by declaration "
        "through the house pre-processor's check harness "
        "(p076.check -- forty-four declarations, "
        "forty-four pass: the agreement table's kept cells "
        "and row counts; the appendix best-seed table's "
        "twenty task rows and its printed averages; the "
        "translation gaps at 0.9 and 0.5; the seed-average "
        "sums and their means; fifteen load-bearing "
        "sentences present) -- and by hand "
        "(verify_tables.py: seventeen checks, seventeen "
        "pass -- the first table's halting row read against "
        "the held text where the tables arm dropped it, "
        "the appendix's failed counts at 0, 0, 3 and 5 "
        "against both printed rows, the agreement table's "
        "five exact deltas and its two rows tying the best "
        "previous total, the language-understanding table's "
        "halting score standing above the previous best its "
        "table prints, the algorithmic and "
        "learning-to-execute tables' cells read against "
        "the held text where the extraction dropped them, "
        "the translation table's ordering and its headline "
        "configuration, the ponder means rising with the "
        "supporting facts) -- with one designed tension "
        "(the agreement table's one-attractor delta printed "
        "as -0.008 against the derived -0.010) and one "
        "designed negative (the learning-to-execute "
        "section's summary sentence sending its two tables "
        "to their tasks the wrong way round against their "
        "captions) -- as recorded at 94.1.3, where no model "
        "was run from this desk and every score stands "
        "attributed, the translation headline's different "
        "configuration, the best-of-ten-runs selection "
        "behind the headline rows and the universality "
        "sketch's stated assumptions carried as caveats at "
        "94.1.4, and the hand work recorded as hand work",
    ),
    "1.1.1/1.1.1/94.1.6": (
        "True",
        "verified",
        "The author check for Paper 076, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (61,977 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor' or 'bickford'; 'scroll' zero times; "
        "'coordinate' once, in the work's own phrase "
        "'coordinate embeddings'); the built tracker "
        "scanned for all five names (Gouws, Vinyals and "
        "Uszkoreit zero times in any form; Dehghani nine "
        "times, every standing a citation of this work as "
        "the lineage head, never as an author of an "
        "ingested work; Kaiser twelve times by surname, "
        "eight of them in full, every standing Papers "
        "070's and 072's filings entire, the one returning "
        "as those works' co-author); Will's Twitter "
        "archive (export of 2026-11-21) searched entire as "
        "data (no author's full name, and not the work's "
        "name in either case; the surname 'Kaiser' six "
        "times, all other men); the web searched twice, "
        "the authors with the work and with phext, "
        "exocortex and mirrorborn (no tie in either; the "
        "first surfaces the paper, its arXiv record, its "
        "conference proceedings form, its review page and "
        "a patent naming the five as inventors)",
    ),
    "1.1.1/1.1.1/95.1.3": (
        "True",
        "verified",
        "The house check for Paper 077, run by Emise "
        "2026-11-25: the work's internal arithmetic "
        "recomputed against the held text -- by declaration "
        "through the house pre-processor's check harness "
        "(p077.check -- forty-four declarations, "
        "forty-four pass: the construction counts and "
        "split sums; the ending-only slip at 11.9; the "
        "results table's overall column as the mean of "
        "its parts, exact on three rows and within half "
        "a grain on the rest, the source-weighted "
        "closings beside it; the caption's two gap "
        "claims; the frozen-encoder ablation's 4.3 on "
        "the test fold; the transfer twelve by "
        "derivation; the billion hours at 114,155 "
        "years; the load-bearing sentences present) -- "
        "and by hand (verify_tables.py: twenty-six "
        "checks, twenty-six pass -- the results table's "
        "rows read against the held text where the "
        "tables arm dropped the strongest model's row "
        "entire and shifted its sibling's, the split-mean "
        "closings cell by cell with the one designed "
        "residual, the example figure's prediction "
        "shares summing to a hundred on all three "
        "examples, the designed negative's two halves) "
        "-- with one designed negative (the appendix's "
        "five endings against the models' four-way "
        "task) and two designed tensions (one table cell "
        "a full grain below its split mean; the "
        "filtering figure's caption against its own "
        "section's text on the one-sentence limit) -- "
        "as recorded at 95.1.3, where no model was run "
        "from this desk and every score stands "
        "attributed, the figure-carried numbers and the "
        "one over-broad comparison sentence carried as "
        "caveats at 95.1.4, and the hand work recorded "
        "as hand work",
    ),
    "1.1.1/1.1.1/95.1.6": (
        "True",
        "verified",
        "The author check for Paper 077, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (53,467 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor', 'bickford', 'scroll' or "
        "'coordinate' -- all nine terms zero); the built "
        "tracker scanned for all five names (Farhadi zero "
        "times in any form, entering the book new; "
        "Zellers twice in full, Holtzman three times, "
        "Bisk four times, Choi eight times, every "
        "standing their own earlier filings entire, the "
        "four returning as those works' co-authors); "
        "Will's Twitter archive (export of 2026-11-21) "
        "searched entire as data (no author's full name, "
        "and not the work's name in either case; the "
        "'swag' standings the slang word entire); the "
        "web searched twice, the authors with the work "
        "and with phext, exocortex and mirrorborn (no "
        "tie in either; the first surfaces the paper, "
        "its arXiv record, its conference anthology form "
        "and its reviewers)",
    ),
    "1.1.1/1.1.1/96.1.3": (
        "True",
        "verified",
        "The house check for Paper 078, run by Emise "
        "2026-11-25: the work's internal arithmetic "
        "recomputed against the held text -- by declaration "
        "through the house pre-processor's check harness "
        "(p078.check -- thirty-seven declarations, "
        "thirty-seven pass: the partition table closing "
        "entire under every decomposition; the grade "
        "counts closing; the appendix's twenty-one source "
        "counts closing on both sets, the largest "
        "supplier's cells summing to its share; the "
        "corpus-mining example's 720 queries; the "
        "vocabulary ratios under both readings of the "
        "footnote's list, both printing as the claimed "
        "figure; the designed fragments present verbatim "
        "and the duplicated word counted exactly twice; "
        "the tables arm's shapes) -- and by hand "
        "(verify_tables.py: the grade table's fourteen "
        "percentages recomputing to the printed grain "
        "with zero deviation and its columns summing as "
        "printed; the results table's Challenge column "
        "ascending as printed, its largest excess over "
        "the random score +2.09 inside the printed 95% "
        "interval of 2.5, one score below the interval's "
        "lower edge as underperformance; the Easy band's "
        "exceptions enumerated; the footnote list at "
        "eleven tokens and ten distinct words; the "
        "bibliography's duplicated entry confirmed; the "
        "largest supplier's share at 65.85%) -- with the "
        "designed items carried as questions (the "
        "contributions list counting its neural models "
        "as two and naming three, Q348; the duplicated "
        "word, Q349; the sixty-one percent, Q350; the "
        "atlas's unprinted sizes, Q351) -- as recorded "
        "at 96.1.3, where no solver was run from this "
        "desk and every score stands attributed, the "
        "sample-borne coverage figures and the unprinted "
        "atlas carried as caveats at 96.1.4, and the hand "
        "work recorded as hand work",
    ),
    "1.1.1/1.1.1/96.1.6": (
        "True",
        "verified",
        "The author check for Paper 078, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (46,687 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor', 'bickford', 'scroll' or "
        "'coordinate' -- all nine terms zero); the built "
        "tracker scanned for all seven names and all "
        "seven surnames (every one zero times in any "
        "form -- all seven authors new to the book "
        "entire, no returning vector to update, the "
        "queue's road to the work having run through a "
        "citing chapter's bibliography rather than its "
        "prose); Will's Twitter archive (export of "
        "2026-11-21) searched entire as data (no "
        "author's name in any form, and not the work's "
        "name in either of its forms; the archive's ARC "
        "standings the other ARC entire -- the "
        "abstraction corpus and its prize -- and the "
        "word itself); the web searched twice, the "
        "authors with the work and with phext, exocortex "
        "and mirrorborn (no tie in either; the surfaces "
        "are the work's own record and the authors' "
        "scholarly profiles)",
    ),
    "1.1.1/1.1.1/97.1.3": (
        "True",
        "verified",
        "The house check for Paper 079, run by Emise "
        "2026-11-25: the work's internal arithmetic "
        "recomputed against the held text -- by declaration "
        "through the house pre-processor's check harness "
        "(p079.check -- seventy-two declarations, "
        "seventy-two pass: the results table's average "
        "column closing entire from its six cells in all "
        "four rows; the perplexity reductions against the "
        "recurrent-depth baselines recomputing at both "
        "scales; the headline benchmark gains exact; the "
        "parameter-efficiency fractions closing entire, "
        "including the work's own worked example and both "
        "range endpoints; the additional-parameter table "
        "closing entire at all four scales; the "
        "convergence table's pattern counting as printed; "
        "the configuration tables obeying the work's own "
        "backward-depth rule and middle-third partition; "
        "the ablation table's perplexities satisfying the "
        "exponential identity in all six cells; the "
        "designed fragments present verbatim, the "
        "duplicated bibliography title counted exactly "
        "twice; the tables arm's shapes) -- and by hand "
        "(verify_tables.py: the frontier table's nine "
        "differences enumerated entire; the test-time fit "
        "table's printed factors standing inside their "
        "per-scale ranges; the appendix's pooled readings "
        "closing; the duplicated reference in the "
        "stability section confirmed; the first ablation "
        "table's ladder) -- with the designed items "
        "carried as questions (the abstract's tenth of a "
        "percent, Q352; the range matching no scale, "
        "Q353; the frontier's low budgets, Q354; the "
        "appendix's two backward depths, Q355) and one "
        "designed residual recorded in the scroll (a "
        "perplexity cell breaking the exponential "
        "identity its siblings satisfy) -- as recorded "
        "at 97.1.3, where no solver was run from this "
        "desk and every score stands attributed, the "
        "figure-borne exponents and held-out errors "
        "carried as caveats at 97.1.4, and the hand "
        "work recorded as hand work",
    ),
    "1.1.1/1.1.1/97.1.6": (
        "True",
        "verified",
        "The author check for Paper 079, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (113,659 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor', 'bickford', 'scroll' or "
        "'coordinate' -- all nine terms zero); the built "
        "tracker scanned for all four full names and all "
        "four surnames (no full name anywhere; two "
        "surnames zero times; the third standing only "
        "inside ordinary words and in one citation of a "
        "different researcher of that name; the first "
        "author's surname three times, every one a "
        "citation of this very work in a citing "
        "chapter's lineage lists -- all four authors new "
        "to the book as authors, no returning vector to "
        "update); Will's Twitter archive (export of "
        "2026-11-21) searched entire as data (no "
        "author's name in any form, and not the work's "
        "name); the web searched twice, the work by its "
        "exact title and the authors with phext, "
        "exocortex and mirrorborn (no tie in either; "
        "the surfaces are the work's own record, its "
        "workshop predecessor, and coverage of the work "
        "itself)",
    ),
    "1.1.1/1.1.1/98.1.3": (
        "True",
        "verified",
        "The house check for Paper 080, run by Emise "
        "2026-11-25: the work's internal arithmetic "
        "recomputed against the held text -- by declaration "
        "through the house pre-processor's check harness "
        "(p080.check -- seventy-eight declarations, "
        "seventy-eight pass: the coverage arithmetic "
        "closing entire (the submitted task count less the "
        "fifty-eight without a valid primary score; the "
        "fifty-eight decomposing as printed, eight without "
        "a gate decision and fifty passing the gate but "
        "incomplete; the other annotators' missing counts "
        "closing the same way; the three models' common "
        "sample implying exactly one task missing under "
        "two of them); the gate split closing (the failing "
        "count at its printed share of the scored tasks, "
        "the passing count standing, and the printed task "
        "mean reproduced from the conditional mean over "
        "the passing share); the principal-component table "
        "closing entire (the eigenvalues summing to the "
        "printed total at rounding, every variance share "
        "and the cumulative column recomputing, the second "
        "component's dominant loading matching its prose); "
        "the wage-and-seniority regression table's "
        "coefficients standing as printed, the prose "
        "roundings following, and the printed seniority "
        "peaks recomputing exactly from the coefficients; "
        "the comparison table's sixteen correlations "
        "standing in printed order against the text's own "
        "quoted values; the quadrant table closing entire "
        "(occupation counts summing, shares summing, the "
        "off-diagonal quadrants at their printed position "
        "total); five further tables standing row by row, "
        "including the scoreboard panel's descending order "
        "and its ten zero-scored occupations; the designed "
        "fragments present verbatim; the tables arm's "
        "shapes) -- and by hand (verify_tables.py, "
        "thirty-one checks: the same closures recomputed "
        "independently, the two-abstracts assertions "
        "verified against three held artifacts (both "
        "abstract pages serving the first version's "
        "abstract; the second version's abstract standing "
        "in the paper text; the first abstract's "
        "validation clause occurring nowhere in the "
        "second version's body), and the bibliography "
        "counted at forty-one entries) -- with the "
        "designed items carried as questions (the two "
        "abstracts, Q357; the unreported audit yield, "
        "Q358; the fifty-eight's distribution, Q359) and "
        "one rounding grain recorded in the scroll (the "
        "quadrant table's position components against its "
        "printed total) -- as recorded at 98.1.3, where no "
        "solver was run from this desk and every index "
        "value stands attributed, the figure-borne "
        "profiles and the proprietary employment "
        "aggregates carried as caveats at 98.1.4, and the "
        "hand work recorded as hand work",
    ),
    "1.1.1/1.1.1/98.1.6": (
        "True",
        "verified",
        "The author check for Paper 080, run by Emise "
        "2026-11-25 under charter rule 15: the held paper "
        "text scanned entire (89,514 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'bickford', 'scroll' or 'coordinate' -- "
        "all zero; 'sbor' four times, every one inside "
        "the surname Osborne in citations of the "
        "employment-futures literature); the built "
        "tracker scanned for both authors' full names and "
        "surnames (no full name anywhere; each surname "
        "twice, every standing as the maker of the index "
        "the citing chapter borrowed -- in that index's "
        "own scroll and in the citing chapter's "
        "author-check verdict -- both authors new to the "
        "book as authors, no returning vector to update); "
        "Will's Twitter archive (export of 2026-11-21) "
        "searched entire as data (neither full name, nor "
        "the work's name; one surname's string once, an "
        "actress of that name in a retweeted anagram "
        "joke, a different person entire); the web "
        "searched twice, the work by its exact title and "
        "the authors with phext, exocortex and mirrorborn "
        "(no tie in either; the surfaces are the work's "
        "own record, its public data release, its "
        "economics listing, and coverage of the work "
        "itself)",
    ),
    "1.1.1/1.1.1/99.1.3": (
        "True",
        "verified",
        "The house check for Paper 081, run by Emise "
        "2026-11-25: the held text (7,723 bytes -- the "
        "publisher's description entire, the book's "
        "contents, its catalogue record, three verbatim "
        "fragments quoted with page anchors in citing "
        "scholarship, the citing record's operative "
        "statement, and the quadrant table as rendered "
        "in the reference literature) recomputed and "
        "searched by declaration through the house "
        "pre-processor's check harness (p082.check -- "
        "thirty-three declarations, thirty-three pass: "
        "the identity closing across the publisher's "
        "page, the Archive's catalogue and an "
        "independent bibliography entry; the contents' "
        "five chapters and two closing parts closing, "
        "the census reading the five titles back as the "
        "held text's section map; the bibliography's "
        "span at pages 153-173 closing arithmetically "
        "at twenty-one pages; the fragments standing "
        "verbatim and in page order; the citing "
        "record's quadrant thresholds closing entire "
        "-- four cells, no overlaps, no gaps on its "
        "one-to-five scales; the queue standing "
        "preserved at 624 records) -- and by hand "
        "(verify_hand.py, eighteen checks: the surname "
        "standing exactly once in the built tracker, "
        "at the borrowed clause inside 1.2.518; the "
        "phext terms absent from the held text, the "
        "one 'scroll' being the pass's own framing "
        "word; the three recorded extents pairwise "
        "distinct) -- with two designed items carried "
        "as questions (the book's length unreconciled "
        "across its own records, Q363; the fourth cell "
        "unnamed in the work's table and named by its "
        "borrowers, Q362) -- as recorded at 99.1.3, "
        "where the book's body is not held and "
        "everything beyond the held basis stands "
        "attributed in the chapter, no solver run from "
        "this desk",
    ),
    "1.1.1/1.1.1/99.1.6": (
        "True",
        "verified",
        "The author check for Paper 081, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (7,723 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'bickford' or 'coordinate' -- all "
        "zero; 'sbor' zero; 'scroll' once, in the "
        "pass's own framing of the citing record, not "
        "in any text of the work's); the built tracker "
        "scanned for the author's full name and "
        "surname (no full name anywhere; the surname "
        "exactly once, as the cited authority inside "
        "the borrowed clause of 1.2.518 -- the author "
        "new to the book as a researcher, no returning "
        "vector to update); Will's Twitter archive "
        "(export of 2026-11-21) searched entire as "
        "data (neither the full name nor the work's "
        "name nor 'Pasteur'; the surname ten times, "
        "every one a user mention of Jon Stokes, a "
        "different person entire); the web searched at "
        "the filing's location work and once for this "
        "check (the work's own record entire -- "
        "publisher, catalogue, citing scholarship, the "
        "author's university obituary -- and the "
        "author's name with phext, exocortex and "
        "mirrorborn: no tie of any kind; the author "
        "died in January 1997, the year of the book's "
        "publication and twenty-five years before the "
        "substrate existed)",
    ),
    "1.1.1/1.1.1/100.1.3": (
        "True",
        "verified",
        "The house check for Paper 082, run by Emise "
        "2026-11-25: the held text (152,974 bytes -- the "
        "arXiv HTML of the version of record, fetched "
        "once and extracted whole) recomputed and "
        "searched by declaration through the house "
        "pre-processor's check harness (p083.check -- "
        "thirty-six declarations, thirty-six pass: the "
        "text stamping its own version on its first "
        "page; the four authors and their addresses "
        "closing; the version chain closing "
        "arithmetically, forty pages grown to "
        "forty-nine; the census reading the work's "
        "nineteen sections back as its section map, "
        "section four standing by its first subsection "
        "in the extraction as the census also reads it; "
        "the twelve key results of the work's own "
        "diagram each traced to its statement in the "
        "body; the filing's sums closing -- nine "
        "in-queue and twenty-eight new references "
        "making the bibliography's thirty-seven, the "
        "concept ledger at nine hundred thirty-eight, "
        "the registry at two thousand one hundred "
        "sixty-five; the queue standing preserved at "
        "624 records) -- and by hand (verify_hand.py, "
        "twenty-three checks: the four designed items "
        "each standing exactly once, quoted byte-exact "
        "from the text; the bibliography's thirty-seven "
        "entries parsed by the hand fallback, exactly "
        "one carrying an in-queue identifier; the "
        "tracker standings of the four authors) -- "
        "with four designed items carried in the "
        "chapter as the text's own slips, filed and "
        "not resolved (a submodule subscript naming "
        "the quotient's limit element in the "
        "surjectivity proof; an example citing the "
        "wrong predecessor example for its space; a "
        "lemma's malformed index set; a stray comma "
        "in a range) -- as recorded at 100.1.3, the "
        "proofs themselves attributed to their "
        "authors, no solver run from this desk",
    ),
    "1.1.1/1.1.1/100.1.6": (
        "True",
        "verified",
        "The author check for Paper 082, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (152,974 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'bickford', 'scroll' or 'coordinate' "
        "-- all zero; 'sbor' once, inside the surname "
        "Osborne in the work's bibliography, a namesake "
        "substring, not the term); the built tracker "
        "scanned for the authors' full names (three "
        "standing nowhere; the fourth, Jun Yu, seven "
        "times, every standing inside Paper 036's "
        "filing, where he already stands as a "
        "researcher -- the citing paper's co-author, "
        "checked there); Will's Twitter archive "
        "(export of 2026-11-21) searched entire as "
        "data (no full name of any author; neither "
        "'Casselman' nor 'Jacquet' anywhere); the web "
        "searched for this check (the work by its "
        "exact title -- its arXiv record and mirrors, "
        "and its sequels citing it as a four-author "
        "preprint of 2026 -- and the authors' names "
        "with phext, exocortex and mirrorborn: no tie "
        "of any kind, the returns being their "
        "mathematics, their institutions and "
        "namesakes entire)",
    ),
    "1.1.1/1.1.1/101.1.3": (
        "True",
        "verified",
        "The house check for Paper 083, run by Emise "
        "2026-11-25: the held text (132,762 bytes -- the "
        "arXiv HTML of the version of record, fetched "
        "once and extracted whole) recomputed and "
        "searched by declaration through the house "
        "pre-processor's check harness (p084.check -- "
        "thirty-nine declarations, thirty-nine pass: the "
        "text stamping its own version on its first "
        "page; the author and his address closing; the "
        "citing chapter's held text spending the work "
        "at its (3.4) and citing it as a manuscript of "
        "2026; the work's own references [10] and [16] "
        "closing on Papers 082 and 036; the census "
        "reading the work's nine sections back as its "
        "section map, section four standing by its "
        "subsections in the extraction as the census "
        "also reads it; the filing's sums closing -- "
        "six in-queue, two already filed and eight new "
        "references making the bibliography's sixteen, "
        "the concept ledger at nine hundred forty-six, "
        "the registry at two thousand one hundred "
        "eighty-two; the queue standing preserved at "
        "624 records) -- and by hand (verify_hand.py, "
        "thirty-three checks: the three designed items "
        "each standing exactly once, quoted byte-exact "
        "from the text; the bibliography's sixteen "
        "entries parsed by the refs leg, which worked "
        "on the numbered dialect; the frontier "
        "hand-verified entire against the queue; the "
        "author's tracker standings) -- with three "
        "designed items carried in the chapter as the "
        "text's own slips, filed and not resolved (a "
        "dropped letter in 'temperd distributions'; a "
        "verb disagreeing with its imperative subject "
        "in Section 6.2; an unpolished working "
        "parenthetical inside Lemma 3.13's proof) -- "
        "as recorded at 101.1.3, the proofs themselves "
        "attributed to their author, no solver run "
        "from this desk",
    ),
    "1.1.1/1.1.1/101.1.6": (
        "True",
        "verified",
        "The author check for Paper 083, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (132,762 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'bickford', 'sbor' or 'scroll' -- all "
        "zero; 'coordinate' thirty-five times, every "
        "one the mathematical word); the work's "
        "acknowledgements crediting 'GPT-6 Astra', a "
        "model of another house, with exposition and "
        "proof review -- the work's own disclosure, "
        "recorded as such, no tie to this tracker; the "
        "built tracker scanned for the author's full "
        "name (seven standings, every one inside Paper "
        "036's filing, where he already stands as a "
        "researcher -- the citing paper's co-author, "
        "checked there; this is a repeat check, run "
        "entire); Will's Twitter archive (export of "
        "2026-11-21) searched entire as data (neither "
        "'Junyan Xiao' nor 'Junyan'; neither "
        "'Casselman' nor 'Jacquet' anywhere); the web "
        "searched for this check (the work by its "
        "exact title -- its arXiv record and mirrors "
        "and a third-party machine review -- and the "
        "author's name with phext, exocortex and "
        "mirrorborn: no tie of any kind, the returns "
        "being his mathematics, his institution and "
        "namesakes entire)",
    ),
    "1.1.1/1.1.1/102.1.3": (
        "True",
        "verified",
        "The house check for Paper 084, run by Emise "
        "2026-11-25: the held text (93,953 bytes -- the "
        "arXiv HTML of the version of record, fetched "
        "once and extracted whole) recomputed and "
        "searched by declaration through the house "
        "pre-processor's check harness (p085.check -- "
        "forty-six declarations, forty-six pass: the "
        "text stamping its own version on its first "
        "page; the three authors and their addresses "
        "closing; the citing chapter's held text "
        "spending the work at its line 161 and citing "
        "it in journal form, Represent. Theory 25 "
        "(2021), 994-1020; the census reading the "
        "work's five sections and two subsections back "
        "as its section map; the filing's sums closing "
        "-- nine in-queue and thirteen new references "
        "making the bibliography's twenty-two, the "
        "concept ledger at nine hundred fifty-three, "
        "the registry at two thousand one hundred "
        "ninety-eight; the queue standing preserved at "
        "624 records, rank 53 still queued and cited "
        "by Chapter 54 alone, rank 55 untouched) -- "
        "and by hand (verify_hand.py, forty-nine "
        "checks: the eight designed items each "
        "standing exactly once, quoted byte-exact "
        "from the text; the bibliography's twenty-two "
        "entries parsed by the refs leg, which worked "
        "on the numbered dialect; the frontier "
        "hand-verified entire against the queue, the "
        "tool's own classification corrected on six "
        "of twenty-two; the authors' tracker "
        "standings; the identification closing in the "
        "held records entire) -- with eight designed "
        "items carried in the chapter as the text's "
        "own slips, filed and not resolved (seven "
        "misprints -- 'complexfied', 'Schwarz' for "
        "Schwartz, 'Buhat', 'nilpotnet', 'the fuctor', "
        "'follows form', 'if follows that' -- and one "
        "mis-pointed cross-reference, Section 5.2 "
        "naming Theorem 5.2 for the closedness "
        "theorem that stands as Theorem 5.4) -- as "
        "recorded at 102.1.3, the proofs themselves "
        "attributed to their authors, no solver run "
        "from this desk",
    ),
    "1.1.1/1.1.1/102.1.6": (
        "True",
        "verified",
        "The author check for Paper 084, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (93,953 characters; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'bickford', 'scroll' or 'coordinate' "
        "-- all zero; 'sbor' once, inside 'Osborne', "
        "the surname of reference [9]'s second "
        "author); the built tracker scanned for the "
        "authors' full names ('Ning Li' and 'Gang Liu' "
        "nowhere -- both new to the book; 'Jun Yu' "
        "twenty times, every standing inside his own "
        "filings' records, Chapters 54, 100 and 101, "
        "where he already stands as a researcher -- "
        "Paper 036's co-author, checked at that filing "
        "and again at Paper 083's; this is a repeat "
        "check, run entire; the work standing three "
        "times as 'Li-Liu-Yu'); Will's Twitter archive "
        "searched entire as data (neither author's "
        "name, nor 'Li-Liu-Yu', nor 'Casselman', nor "
        "'comparison theorem' anywhere); the web "
        "searched for this check (the work by its "
        "exact title -- its arXiv record and PDF, Jun "
        "Yu's curriculum vitae at the Beijing "
        "International Center listing the work among "
        "his publications, and his 2024 lecture "
        "slides on the comparison conjecture -- and "
        "the authors' names with phext, exocortex and "
        "mirrorborn: no tie of any kind, the returns "
        "being the work, the institutions and "
        "namesakes entire)",
    ),
    "1.1.1/1.1.1/103.1.3": (
        "True",
        "verified",
        "The house check for Paper 085, run by Emise "
        "2026-11-25: the held text (120,766 bytes -- the "
        "arXiv HTML of the version of record, fetched "
        "once and extracted whole) recomputed and "
        "searched by declaration through the house "
        "pre-processor's check harness (p086.check -- "
        "fifty declarations, fifty pass: the text "
        "stamping its own version on its first page; "
        "the two authors and their addresses closing; "
        "the citing chapter's held text spending the "
        "work once for the Borel lemma and citing it "
        "in journal form, J. Funct. Anal. 280 (2021), "
        "Paper No. 108817; the census reading the "
        "work's introduction and seven numbered "
        "sections back as its section map; the "
        "filing's sums closing -- four in-queue and "
        "twenty-eight new references making the "
        "bibliography's thirty-two, the concept ledger "
        "at nine hundred sixty-one, the registry at "
        "two thousand two hundred fifteen; the queue "
        "standing preserved at 624 records, rank 54 "
        "still queued and cited by Chapter 54 alone) "
        "-- and by hand (verify_hand.py, fifty-one "
        "checks: the section heads each standing "
        "exactly once; the designed items at their "
        "measured counts, quoted byte-exact from the "
        "text; the bibliography's thirty-two entries "
        "parsed by the refs leg, which worked on the "
        "numbered dialect; the frontier hand-verified "
        "entire against the queue, the tool's own "
        "classification corrected on four of "
        "thirty-two; the authors' tracker standings; "
        "the correction's trace standing in the "
        "acknowledgements) -- with six designed items "
        "carried in the chapter as the text's own "
        "slips and artifacts, filed and not resolved "
        "(the name Frobenius misspelled 'Frobenious' "
        "three times against six correct standings; "
        "'a liner family' for a linear family; 'the "
        "Schwartz indued representation' for induced; "
        "'If fact' for In fact; 'non-necessary "
        "Hausdorff' for non-necessarily; and one raw "
        "citation artifact, an unrendered 'bibref' in "
        "Proposition 7.11's proof, an artifact of the "
        "held HTML form) -- as recorded at 103.1.3, "
        "the proofs themselves attributed to their "
        "authors, no solver run from this desk",
    ),
    "1.1.1/1.1.1/103.1.6": (
        "True",
        "verified",
        "The author check for Paper 085, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (120,766 bytes; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor', 'bickford', 'scroll' or "
        "'coordinate' -- all zero); the built tracker "
        "scanned for the authors' full names "
        "('Yangyang Chen' and 'Binyong Sun' nowhere -- "
        "both new to the book; the work standing in "
        "the book before its filing as 'Chen-Sun' "
        "once, at Chapter 101's frontier record, and "
        "as the Schwartz homologies inside Q375; the "
        "bare surname 'Sun' thirty-one times, every "
        "one another person); Will's Twitter archive "
        "searched entire as data (neither author's "
        "name, nor 'Schwartz homology', nor 'Nash "
        "group', nor 'Jiangnan', nor 'Zhejiang' "
        "anywhere); the web searched for this check "
        "(the work by its exact title -- its arXiv "
        "record first -- and the authors' names with "
        "phext, exocortex and mirrorborn: no tie of "
        "any kind, the returns being the work's "
        "record, scholarly mirrors and namesakes "
        "entire)",
    ),
    "1.1.1/1.1.1/119.1.3": (
        "True", "verified",
        "the identification closes on held records entire, the spends close on the citing chapter's bytes, the constants identity recomputed, and the text stands held entire from arXiv"
    ),
    "1.1.1/1.1.1/119.1.6": (
        "True", "verified",
        "the author already standing as a researcher (entered at Paper 035's check, full name 7 standings on both bases); the held text and the tracker searched entire and the web searched for a tie and none found; the open-record leg returning the arXiv record, the author's university talk announcement of this work and the citation reports only"
    ),
    "1.1.1/1.1.1/118.1.3": (
        "True", "verified",
        "the identification closes on held records entire, the spends close on the held bytes, and the text stands held entire from arXiv"
    ),
    "1.1.1/1.1.1/118.1.6": (
        "True", "verified",
        "both authors already standing as researchers (Wu: entered at Paper 082's check, full name 7 standings; Yu: entered at Paper 036's check, full name 39 standings on the raw bytes, 42 on the flattened basis); the held text and the tracker searched entire and the web searched for a tie and none found; the open-record leg returning the arXiv record, the institutional pages and the citing literature only"
    ),
    "1.1.1/1.1.1/117.1.3": (
        "True", "verified",
        "the identification closes on held records entire, the spends close on the held bytes, and the text stands held entire from the journal's official archive"
    ),
    "1.1.1/1.1.1/117.1.6": (
        "True", "verified",
        "both authors new by full name (Borel: full name 0 standings, initials form 4, surname 111; Tits: full name 0 standings, surname 7, every standing a citation of this work or its sequel); the held text and the tracker searched entire and the web searched for a tie and none found; the open-record leg returning the journal's archive and the citing literature only"
    ),
    "1.1.1/1.1.1/116.1.3": (
        "True", "verified",
        "the identification closes on held records entire, the spends close on the held bytes, and the held record stands entire under the partial-text clause"
    ),
    "1.1.1/1.1.1/116.1.6": (
        "True", "verified",
        "one author new by full name (Osborne: full name 0 standings, initials form 2, surname 81), the other already standing (Casselman, entered at Paper 089's check); the held record and the tracker searched entire and the web searched for a tie and none found; the open-record leg returning the first author's own publications page and the citing literature only"
    ),
    "1.1.1/1.1.1/115.1.3": (
        "True", "verified",
        "the identification closes on the citing record entire, the spend closes on the held bytes, and the held record stands entire under the partial-text clause"
    ),
    "1.1.1/1.1.1/115.1.6": (
        "True", "verified",
        "both authors new by full name, their surnames standing only as pointers at this work inside the preceding filing's scrolls; the held record and the tracker searched entire and the web searched for a tie and none found; the open-record leg returning the book's own catalogue record and unrelated items only"
    ),
    "1.1.1/1.1.1/114.1.3": (
        "True", "verified",
        "the identification closes on the citing records entire, the spends close on the held bytes, and the held record stands entire under the partial-text clause"
    ),
    "1.1.1/1.1.1/114.1.6": (
        "True", "verified",
        "Stafford new by full name and Wallach already standing from Papers 091 and 094; the held record and the tracker searched entire and the web searched for a tie and none found; the open-record leg returning the mathematicians' own record only"
    ),
    "1.1.1/1.1.1/113.1.3": (
        "True", "verified",
        "the identification closes on the citing records entire, the spends close on the held bytes, all four spent items stand in the held text at their cited numbers, and the full text is held entire"
    ),
    "1.1.1/1.1.1/113.1.6": (
        "True", "verified",
        "Hecht already standing in the book from Paper 089's check and Schmid new by full name; the held text and the tracker searched entire and the web searched for a tie and none found; the open-record leg returning the mathematicians' own record only"
    ),
    "1.1.1/1.1.1/112.1.3": (
        "True", "verified",
        "the identification closes on the citing records entire, the spends close on the held bytes, both ISBN check digits recompute to their printed values, and the partial-text scope stands as filed at the chapter's head"
    ),
    "1.1.1/1.1.1/112.1.6": (
        "True", "verified",
        "the author already standing in the book from Paper 091's check; the citing texts searched entire and the web searched for a tie and none found; the open-record leg returning the system's own pages and nothing of the mathematician"
    ),
    "1.1.1/1.1.1/111.1.3": (
        "True", "verified",
        "the identification closes on the citing records entire, the spends close on the held bytes, and the theorem stands in the held text in its stated form, recomputed by Emise"
    ),
    "1.1.1/1.1.1/111.1.6": (
        "True", "verified",
        "the author already standing in the book from Paper 089's check; the citing texts searched entire and the web searched for a tie and none found; the namesakes of the open-record leg separated on the record"
    ),
    "1.1.1/1.1.1/110.1.3": (
        "True", "verified",
        "the identification closes on the citing witnesses entire, the spends close by theorem number and section, and the book's record closes entire, recomputed by Emise"
    ),
    "1.1.1/1.1.1/110.1.6": (
        "True", "verified",
        "the namesake separated on the bytes first; the authors' full names standing nowhere in the tracker before this filing, their initials forms once each at Chapter 104's frontier entry for this work; the citing texts and the web searched for a tie and none found"
    ),
    "1.1.1/1.1.1/109.1.3": (
        "True",
        "verified",
        "The house check for Paper 091, run by Emise "
        "2026-11-25: the held record (the author's own "
        "exposition of the book's Chapter 11 -- "
        "arXiv:1403.3658v2, 69,088 bytes of text "
        "extracted with pdftotext -layout from the "
        "arXiv PDF fetched once; the book's record -- "
        "its bibliographic form in three witnesses, "
        "its catalogue data, its printed contents; the "
        "repair record, arXiv:1705.06787's abstract; "
        "and the two citing records entire) recomputed "
        "and searched by declaration through the house "
        "pre-processor's check harness (p093.check -- "
        "forty-eight declarations, forty-eight pass: "
        "the identity closing field for field across "
        "Chapter 54's [Wal92], Paper 082's [Wa92] and "
        "the author's own collected reference; the "
        "catalogue data standing (ISBN 0-12-732961-7, "
        "LC 86-32199); the exposition citing the book "
        "by section throughout -- Theorem 11.4.1, Lemma "
        "11.4.5, 11.7.2, 11.7.3, 11.7.4, 11.8.2, "
        "Theorem 11.9.2, pp. 91-93 -- every section "
        "inside the Chapter 11 the printed contents "
        "carry, whose section list matches each citing "
        "spend (Lemma 11.5.2 in 11.5, Section 11.8 the "
        "action of z(g), Theorem 11.6.7 in 11.6); the "
        "theorem closing as the exposition's Theorem 1 "
        "and its third step as its Theorem 19; the "
        "repair record closing in the author's own "
        "words, van den Ban's talks independently "
        "naming the same repair; the exposition's "
        "bibliography closing at fifteen entries, "
        "hand-classified at 109.3.1 as two already "
        "standing, one in-queue, the work itself with "
        "its first volume, and eleven new, the frontier "
        "hand-verified entire after the tool returned "
        "0/0/0 on an initial-keyed bibliography; the "
        "queue preserved with rank 61 queued and cited "
        "by Chapter 54; and the hand checks beside "
        "them (verify_hand.py -- twenty-seven checks: "
        "the held-record hashes and sizes, the queue "
        "record's fields, the frontier standings "
        "re-verified, the author's standings, the "
        "filing arithmetic) -- with the designed items "
        "standing in the check, filed at 109.1.4: the "
        "exposition's 'Vogen' for its own dedicatee in "
        "its body (the dedication printing Vogan "
        "correctly), its 'Berstein', 'continulation' "
        "and 'scaler', the book's contents printing "
        "'Sterling's formula' for Stirling's, the "
        "exposition's 286-320 page range for "
        "Casselman's 1989 paper against the publisher "
        "record's 385-438, and the author's own verdict "
        "on the book's minimal-completion argument, "
        "none touching a filed claim; the proofs "
        "themselves attributed to their authors, no "
        "solver run from this desk",
    ),
    "1.1.1/1.1.1/109.1.6": (
        "True",
        "verified",
        "The author check for Paper 091, run by Emise "
        "2026-11-25 under charter rule 15, four legs: "
        "the held exposition scanned entire (69,088 "
        "bytes; no 'phext', 'phextura', 'exocortex', "
        "'mirrorborn', 'cyoa', 'sbor', 'bickford' or "
        "'scroll' -- all zero); the built tracker "
        "scanned for the author's names -- the surname "
        "'Wallach' standing 127 times before this "
        "filing, carried by the Casselman-Wallach "
        "theorem's name, by the two queued volumes at "
        "ranks 61 and 64, by the asymptotic expansions "
        "paper at would-be 667 and the Borel-Wallach "
        "volume at 681; the full name standing nowhere "
        "-- 'Nolan Wallach' and 'Nolan R. Wallach' zero "
        "times, the initials form 'N. R. Wallach' four "
        "times, in bibliographies; the citing records "
        "scanned (the surname 30 times in Chapter 54's "
        "held text and 48 in Paper 082's -- every "
        "standing inside this work's citations, the "
        "theorem's name, and the author's other "
        "works); the web searched for the author with "
        "the system's terms: no tie of any kind, the "
        "returns being the author's mathematical "
        "record entire (UC San Diego and Rutgers; the "
        "Bulletin editorship; the Wallach "
        "representations named for his 1979 work)",
    ),
    "1.1.1/1.1.1/108.1.3": (
        "True",
        "verified",
        "The house check for Paper 090, run by Emise "
        "2026-11-25: the held text (4,898 bytes -- the "
        "publisher's preview PDF, the work's pp. 139-140 "
        "entire, fetched once from the publisher's "
        "preview service and extracted with pdftotext) "
        "recomputed and searched by declaration through "
        "the house pre-processor's check harness "
        "(p092.check -- thirty-five declarations, "
        "thirty-five pass: the held pages stamping "
        "their own title and the two authors' full "
        "names, the volume's footer carrying the "
        "editors' names and the 1998 imprint; the "
        "publisher's chapter record closing -- its DOI, "
        "editors, citation form and eight references; "
        "the citing records agreeing with it field for "
        "field -- Chapter 54's bibliography carrying "
        "the work as [HT98] in the proceedings form "
        "entire, and its body's two spends standing: "
        "the deduction sentence at its front and the "
        "Proposition 3 citation inside its Theorem 5.1 "
        "proof; Paper 084's bibliography carrying it "
        "as [12] and its Section 5 recalling the proof "
        "of Proposition 3 entire; Paper 085's text not "
        "citing the work; the three numbered results "
        "standing once each in the held text -- "
        "Theorem 1, Proposition 2, Proposition 3 -- "
        "with the reduction between them; the "
        "bibliography's eight closing as one in-queue, "
        "five already standing at the walk's would-be "
        "frontier and two new, the frontier "
        "hand-verified entire after the tool returned "
        "0/0/0 on a bibliography the held pages do not "
        "carry; the queue preserved with rank 60 "
        "queued and cited by Chapter 54; and the hand "
        "checks beside them (verify_hand.py -- "
        "twenty-four checks: the census cross-check, "
        "the publisher's record, the citing chain, "
        "the frontier standings re-verified, the "
        "author's standings, the filing arithmetic) "
        "-- with the designed items standing in the "
        "check, filed at 108.1.4: the extraction's "
        "degraded glyphs for the paper's displayed "
        "mathematics and the text's own "
        "generalized/generalised spelling split, none "
        "touching a filed claim; the proofs themselves "
        "attributed to their authors, no solver run "
        "from this desk",
    ),
    "1.1.1/1.1.1/108.1.6": (
        "True",
        "verified",
        "The author check for Paper 090, run by Emise "
        "2026-11-25 under charter rule 15, four legs: "
        "the held text scanned entire (4,898 bytes; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor', 'bickford' or 'scroll' -- all "
        "zero; the word 'coordinate' zero times); the "
        "built tracker scanned for the authors' names "
        "-- the check splits: 'Henryk Hecht' standing "
        "six times, the author already in the book as "
        "a co-author of Paper 089, his surname standing "
        "58 times inside the cluster's citations and "
        "concept names; 'Joseph Taylor' and 'Joseph L. "
        "Taylor' nowhere as contiguous strings, the "
        "initials form standing once inside Paper "
        "085's bibliography for his own notes on "
        "locally convex spaces, the surname standing "
        "31 times, every standing another man's or the "
        "calculus's; the citing records scanned (in "
        "Chapter 54's held text Hecht five times and "
        "Taylor two; in Paper 084's, six and three -- "
        "every standing inside this work's citations "
        "and the proof-recalls); the web searched for "
        "the authors with the system's terms: no tie "
        "of any kind, the returns being the authors' "
        "mathematical records entire (both University "
        "of Utah; Taylor's 2016 obituary; Hecht "
        "emeritus)",
    ),
    "1.1.1/1.1.1/107.1.3": (
        "True",
        "verified",
        "The house check for Paper 089, run by Emise "
        "2026-11-25: the held text (139,805 bytes -- the "
        "published proceedings version itself, fetched "
        "once from the first author's own UBC papers "
        "page and extracted whole with pdftotext) "
        "recomputed and searched by declaration through "
        "the house pre-processor's check harness "
        "(p091.check -- fifty-one declarations, "
        "fifty-one pass: the text stamping its own "
        "title, the three authors' full names, the "
        "proceedings form, the dedication, the "
        "classification 22E46/11F70 and the authors' "
        "addresses and emails closing; the citing "
        "chapter's bibliography carrying the work as "
        "[CHM00] in the proceedings form entire, and "
        "its body's two spends standing -- the direct "
        "proof 'building on [CHM00]' and the Borel-lemma "
        "facts at '[CHM00, Section 2]'; Paper 083's "
        "introduction spending it in one sentence as "
        "its [8]; Paper 086's text spending '[CHM00, "
        "Theorem 5.12]' at its Remark 3.8, the theorem "
        "standing in the held text at its number; the "
        "theorems standing at their numbers; the "
        "bibliography's thirty closing as three "
        "in-queue, seven already standing at the walk's "
        "would-be frontier and twenty new, the frontier "
        "hand-verified entire after the tool returned "
        "0/0/30 on noisy keys; the queue preserved "
        "with rank 59 queued and cited by Chapter 54; "
        "and the hand checks beside them "
        "(verify_hand.py -- forty checks: the contents "
        "heads standing in the flattened text, the "
        "designed items at their measured counts, the "
        "bibliography read entire, the citing chain, "
        "the author's standings) -- with eight designed "
        "items standing in the check, quoted byte-exact "
        "and filed unresolved, none touching a filed "
        "claim; the proofs themselves attributed to "
        "their authors, no solver run from this desk",
    ),
    "1.1.1/1.1.1/107.1.6": (
        "True",
        "verified",
        "The author check for Paper 089, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (139,805 bytes; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor', 'bickford' or 'scroll' -- all "
        "zero; the word 'coordinate' standing four "
        "times, every one in its ordinary mathematical "
        "sense); the built tracker scanned for the "
        "authors' full names ('William Casselman', "
        "'Henryk Hecht', 'Dragan Milicic' and 'Dragan "
        "Miličić' -- all nowhere as "
        "contiguous strings -- the authors new to the "
        "book by full name, holding no researcher "
        "entries; the surnames standing 250, 32 and 15 "
        "times, every standing inside the cluster's "
        "citations and concept names -- the "
        "Casselman-Jacquet functor, Casselman's "
        "comparison theorem, Hecht-Schmid, and this "
        "work's own citations; the work standing in "
        "the book before its filing as queue rank 59); "
        "Will's Twitter archive searched entire "
        "(twenty-one files, 168,563,526 characters; "
        "all three surnames and the title fragment -- "
        "all zero); the web searched for the authors "
        "with the system's terms: no tie of any kind, "
        "the returns being the authors' mathematical "
        "records entire (their university pages, the "
        "proceedings volume, their papers)",
    ),
    "1.1.1/1.1.1/106.1.3": (
        "True",
        "verified",
        "The house check for Paper 088, run by Emise "
        "2026-11-25: the held text (218,697 bytes -- the "
        "author's final version of 2 January 2008, "
        "fetched once from his MIT papers page and "
        "extracted whole with pdftotext) recomputed and "
        "searched by declaration through the house "
        "pre-processor's check harness (p090.check -- "
        "fifty declarations, fifty pass: the text "
        "stamping its own title and the author's full "
        "name on its first page, with his MIT address, "
        "his email, the NSF grant and the classification "
        "closing; the citing chapter's bibliography "
        "carrying the work as [Vog08] in the LNM form "
        "entire, and its body's spend standing at "
        "Conjecture 10.3 in Section 10; Paper 084's "
        "bibliography carrying it as its reference "
        "[19] in the same form, and Paper 036's "
        "acknowledgements thanking the author by name; "
        "the theorems standing at their numbers; the "
        "bibliography's twenty-four closing as two "
        "in-queue and twenty-two new by the named hand "
        "fallback; the queue preserved with rank 58 "
        "queued and cited by Chapter 54 alone; and the "
        "hand checks beside them (verify_hand.py -- "
        "thirty-two checks: the contents heads standing "
        "in the flattened text, the designed items at "
        "their measured counts, the bibliography read "
        "entire, the frontier hand-verified entire, "
        "the author's standings) -- with five designed "
        "items standing in the check, quoted byte-exact "
        "and filed unresolved, none touching a filed "
        "claim; the proofs themselves attributed to "
        "their author, no solver run from this desk",
    ),
    "1.1.1/1.1.1/106.1.6": (
        "True",
        "verified",
        "The author check for Paper 088, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (218,697 bytes; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'bickford' or 'scroll' -- all zero; "
        "the one 'sbor' substring standing inside the "
        "name 'Casselman-Osborne', and the word "
        "'coordinate' standing five times, every one "
        "in its ordinary mathematical sense); the built "
        "tracker scanned for the author's full names "
        "('David A. Vogan' and 'David Vogan' nowhere as "
        "contiguous strings -- the author new to the "
        "book by full name, holding no researcher "
        "entry; the bare surname 'Vogan' nine times, "
        "every one inside this work's own citations in "
        "Chapter 54's records and Papers 083, 084 and "
        "085's frontier and bibliography scrolls, and "
        "Chapter 105's forward pointer; the work "
        "standing in the book before its filing as "
        "queue rank 58); Will's Twitter archive "
        "searched entire (twenty-one files, 168,563,526 "
        "characters; the surname, the title and "
        "'cohomological induction' -- all zero); the "
        "web searched for the author with phext: no "
        "tie of any kind, the returns being the "
        "author's mathematical record entire (MIT; "
        "the Levi L. Conant Prize; the presidency of "
        "the American Mathematical Society; the "
        "National Academy of Sciences; the Atlas of "
        "Lie Groups project)",
    ),
    "1.1.1/1.1.1/105.1.3": (
        "True",
        "verified",
        "The house check for Paper 087, run by Emise "
        "2026-11-25: the held text (88,541 bytes -- the "
        "arXiv PDF of the version of record, "
        "arXiv:0704.2891v3, fetched once from arXiv and "
        "extracted whole with pdftotext) recomputed and "
        "searched by declaration through the house "
        "pre-processor's check harness (p089.check -- "
        "fifty declarations, fifty pass: the text "
        "stamping its own arXiv form on its first page; "
        "the authors and their Weizmann address "
        "closing; the citing chapter's bibliography "
        "carrying the work in journal form entire, and "
        "its body's spend standing at Lemma 5.5.3 and "
        "Corollary 5.5.4; Papers 083 and 085's "
        "bibliographies carrying it as their references "
        "[2] and [1], Paper 085's preliminaries spending "
        "it at its Section 5; the theorems standing at "
        "their numbers; the bibliography's thirteen "
        "closing as two in-queue and eleven new by the "
        "named hand fallback; the queue preserved with "
        "rank 57 queued and cited by Chapter 54 alone; "
        "and the hand checks beside them (verify_hand.py "
        "-- forty-five checks: the section heads standing "
        "in the flattened text, the designed items at "
        "their measured counts, the bibliography read "
        "entire, the frontier hand-verified entire, the "
        "authors' standings) -- with four designed items "
        "standing in the check, quoted byte-exact and "
        "filed unresolved, none touching a filed claim; "
        "the proofs themselves attributed to their "
        "authors, no solver run from this desk",
    ),
    "1.1.1/1.1.1/105.1.6": (
        "True",
        "verified",
        "The author check for Paper 087, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (88,541 bytes; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor', 'bickford' or 'scroll' -- all "
        "zero; the word 'coordinate' standing twice, "
        "both in its ordinary mathematical sense); the "
        "built tracker scanned for the authors' full "
        "names ('Avraham Aizenbud' and 'Dmitry "
        "Gourevitch' nowhere -- both new to the book by "
        "full name; the bare surnames 'Aizenbud' and "
        "'Gourevitch' nine times each, every one inside "
        "this work's own citations in Chapter 54's "
        "records and Papers 083 and 085's bibliography "
        "and frontier scrolls; the work standing in the "
        "book before its filing as queue rank 57 and as "
        "Papers 083 and 085's references [2] and [1]); "
        "Will's Twitter archive searched entire "
        "(twenty-one files, 168,563,526 characters; "
        "neither surname, neither full name, the title "
        "and the journal -- all zero); the web searched "
        "for the work and for the authors' names with "
        "phext, exocortex and mirrorborn: no tie of "
        "any kind, the returns being the authors' "
        "mathematical record entire (the Weizmann "
        "Institute; the Levitzky Prize, Gourevitch "
        "2013 and Aizenbud 2015)",
    ),
    "1.1.1/1.1.1/104.1.3": (
        "True",
        "verified",
        "The house check for Paper 086, run by Emise "
        "2026-11-25: the held text (175,385 bytes -- the "
        "publisher's PDF of the journal version of "
        "record, fetched once from EMS Press and "
        "extracted whole with pdftotext) recomputed and "
        "searched by declaration through the house "
        "pre-processor's check harness (p088.check -- "
        "forty-one declarations, forty-one pass: the "
        "text stamping its own journal form and DOI on "
        "its first page; the author and his address "
        "closing; the citing chapter's bibliography "
        "carrying the work in the same journal form, "
        "field for field; Paper 083's held text spending "
        "it as its reference [1] for the Bruhat-filtration "
        "study and for Proposition 4.4 and Lemmas 4.5-4.6, "
        "all standing in the held text at those numbers; "
        "the filing's sums closing -- four in-queue and "
        "sixteen new references making the bibliography's "
        "twenty, the concept ledger at nine hundred "
        "seventy-three, the registry at two thousand two "
        "hundred thirty-six; the queue standing preserved "
        "at 624 records, rank 56 still queued and cited "
        "by Chapter 54 alone) -- and by hand "
        "(verify_hand.py, thirty-eight checks: the "
        "section heads each standing exactly once; the "
        "designed item at its measured count, quoted "
        "byte-exact from the text; the bibliography's "
        "twenty alpha-keyed entries read entire by hand, "
        "the refs leg having returned zero on the keyed "
        "dialect; the frontier hand-verified entire "
        "against the queue, with two near-misses recorded; "
        "the author's tracker standings) -- with one "
        "designed item carried in the chapter as the "
        "text's own slip, filed and not resolved "
        "('sugbgoup' for subgroup, standing once in "
        "Section 8's proof machinery against fourteen "
        "correct standings) and one artifact of the held "
        "form noted as such (the extraction's control "
        "glyphs in Definition 1.1's display) -- as "
        "recorded at 104.1.3, the proofs themselves "
        "attributed to their author, no solver run from "
        "this desk",
    ),
    "1.1.1/1.1.1/104.1.6": (
        "True",
        "verified",
        "The author check for Paper 086, run by Emise "
        "2026-11-25 under charter rule 15: the held "
        "text scanned entire (175,385 bytes; no "
        "'phext', 'phextura', 'exocortex', 'mirrorborn', "
        "'cyoa', 'sbor', 'bickford' or 'scroll' -- all "
        "zero; the word 'coordinate' standing once, in "
        "its ordinary mathematical sense in Appendix "
        "A.3); the built tracker scanned for the "
        "author's full name ('Noriyuki Abe' nowhere -- "
        "new to the book by full name; the bare surname "
        "'Abe' thirteen times, every one inside this "
        "work's own citations in Papers 083 and 084's "
        "scrolls and Chapter 100's frontier record; the "
        "work standing in the book before its filing as "
        "queue rank 56 and as Paper 083's reference "
        "[1]); Will's Twitter archive searched entire "
        "as data (neither the author's name, nor "
        "'Jacquet module', nor his email, nor the "
        "journal's name anywhere); the web searched "
        "for this check (the work by its exact title -- "
        "its EMS journal record first, and the author's "
        "own publication list -- and the author's name "
        "with phext, exocortex and mirrorborn: no tie "
        "of any kind, the returns being the work's "
        "record and namesakes entire)",
    ),
    "1.1.1/1.1.1/1.2.270": (
        "Fiction",
        "construction",
        "A concept of the gift network of Paper 022: the invented "
        "machinery of a work of fiction, held as a construction. The "
        "kind default would file a paper's concept as an unsettled "
        "claim of a source; a fiction's concepts are not claims about "
        "the world at all, and are entered here by hand, on the basis "
        "the table gives them (construction).",
    ),
    "1.1.1/1.1.1/1.2.271": (
        "Fiction",
        "construction",
        "A concept of the gift network of Paper 022 (obligation "
        "routing): the story's invented machinery, held as a "
        "construction — entered by hand, as at 1.2.270.",
    ),
    "1.1.1/1.1.1/1.2.272": (
        "Fiction",
        "construction",
        "A concept of the gift network of Paper 022 (the swarm "
        "defense): the story's invented machinery, held as a "
        "construction — entered by hand, as at 1.2.270.",
    ),
    "1.1.1/1.1.1/1.2.273": (
        "Fiction",
        "construction",
        "A concept of the gift network of Paper 022 (the double "
        "reading): the story's invented machinery, held as a "
        "construction — entered by hand, as at 1.2.270.",
    ),
    "1.1.1/1.1.1/33.1.2": (
        "Fiction",
        "construction",
        "Chapter scroll whose whole content is the invented machinery "
        "of Paper 022 (the ledger and the routing, as the story draws "
        "them): held as a construction, not as attributed claims — "
        "the fiction has no claims to attribute, only a design to "
        "hold. The obligation-loop machine it draws is stated in the "
        "story, as the scroll marks.",
    ),
    "1.1.1/1.1.1/33.1.3": (
        "Fiction",
        "construction",
        "Chapter scroll whose whole content is the invented machinery "
        "of Paper 022 (the defense and the two readings): held as a "
        "construction, as at 33.1.2.",
    ),
    "1.1.1/1.1.1/33.1.4": (
        "Fiction",
        "construction",
        "The results map of Paper 022: what the story shows, resting "
        "on the story's own scenes — the fiction's demonstrations, "
        "held as constructions, as at 33.1.2.",
    ),
    "1.1.1/1.1.1/33.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own "
        "checks run at intake, 2026-11-14: the story read entire on "
        "its own page and searched for the signature terms (no hit "
        "on any; the words scroll and coordinate do not occur); its "
        "date, (c) 1998, settles the direction of any prior-art "
        "question by the calendar; web searched for the author with "
        "phext (no tie); Will's Twitter archive searched in full for "
        "the surname (the hits are two other men's handles and one "
        "liked post by another hand praising the author's own "
        "account — readership, not contact; no post of Will's names "
        "him).",
    ),
    "1.1.1/1.1.1/1.2.292": (
        "True",
        "verified",
        "Concept whose content is the uniformity of the Polya urn's "
        "compositions, verified at this filing by Emise's own exact "
        "enumeration in rational arithmetic (every case to n = 10, "
        "every multiset at exactly 1 / C(t+k-1, k)) and by the "
        "line-by-line read of the paper's two proofs (37.1.2, 37.1.3).",
    ),
    "1.1.1/1.1.1/1.2.293": (
        "True",
        "verified",
        "Concept whose content is Cardchoose's fairness, verified two "
        "ways at this filing: Section 2's two proofs read line by line "
        "and found sound at every step, and the algorithm as written "
        "enumerated exactly under two independent models, every subset "
        "at exactly 1 / C(n, k) in every case (37.1.2, 37.1.3).",
    ),
    "1.1.1/1.1.1/1.2.294": (
        "True",
        "verified",
        "Concept whose content is the stars and bars bijection, "
        "checked at this filing against the paper's own worked example "
        "({1, 2, 5} at n = 7, k = 3, by way of [1, 1, 3]) and ridden "
        "by every case of the enumeration, whose conversion is this "
        "map (37.1.2, 37.1.3).",
    ),
    "1.1.1/1.1.1/37.1.2": (
        "True",
        "verified",
        "Fringe formal core whose content is Emise's own line-by-line "
        "read of Section 2 of the paper, 2026-11-15: the bijection "
        "checked on the paper's worked example, the loop read symbol "
        "by symbol against the urn it implements, and both proofs of "
        "Section 2.4 checked at every step they rest on and found "
        "sound.",
    ),
    "1.1.1/1.1.1/37.1.3": (
        "True",
        "verified",
        "Fringe worked core whose content is Emise's own computation, "
        "2026-11-15: the algorithm's exact output distribution in "
        "rational arithmetic under two independent models (the count "
        "process, every n to 10; the literal ball list, every n to 7), "
        "every subset at exactly 1 / C(n, k), and the bias example of "
        "Section 2.3 recomputed to the fraction. The script and its "
        "output are kept at ~/workspace/fringe-001/.",
    ),
    "1.1.1/1.1.1/37.1.4": (
        "True",
        "verified",
        "Fringe results map whose standings rest on Emise's own "
        "verification (37.1.2, 37.1.3) for the claims marked by "
        "receipt, and on the construction read off the paper's "
        "listing for the time and memory claims; the claims left "
        "attributed are named as attributed inside the scroll itself.",
    ),
    "1.1.1/1.1.1/37.1.5": (
        "True",
        "verified",
        "Fringe delta whose load-bearing content is the filing's own "
        "record: the seal committed before the read (thirst-quest "
        "commit 610a5b3), the two-route determination at 37.1.2 and "
        "37.1.3, the counts of the filing (four concepts, no words "
        "coined, no foundations, nine scrolls of a chapter, thirteen "
        "scrolls in all) read off the built phext, the novelty line "
        "read against the delta it stands in, and the standing of "
        "the gate of False read off the ledger (1.1.4), 2026-11-15.",
    ),
    "1.1.1/1.1.1/37.1.6": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own "
        "checks run at intake, 2026-11-15: the paper's full text "
        "searched by machine for the terms of the house (no hit on "
        "any); its references read in full (no work of Will's among "
        "them; the construction's halves cited to 1763 and 1968); "
        "the web searched for the author with phext (no tie; the "
        "return is his public record as a cryptographer); Will's "
        "Twitter archive searched in full (29,539 tweets) for "
        "crowley and ciphergoth (no hit).",
    ),
    "1.1.1/1.1.1/38.1.2": (
        "True",
        "verified",
        "Study mechanism whose content is the talk's own construction, "
        "read entire by Emise at the study, 2026-11-15: CashDB's four "
        "operations and its chaos constraint, the three established "
        "families at the test with their verdicts as the talk gives "
        "them, and the three-item wishlist drawn from the failures.",
    ),
    "1.1.1/1.1.1/38.1.3": (
        "True",
        "verified",
        "Study worked core whose content is Emise's read of the talk's "
        "census and exhibits, 2026-11-15: the quorum slice of the "
        "production survey enumerated as the talk enumerates it, and "
        "the three exhibits with their numbers as printed (QuePaxa 1 "
        "to 7 round trips; RIOT some 300 transactions per partition "
        "per second; Accord 1 round trip on the fast path, 3 at worst) "
        "and their verdicts in the talk's own words.",
    ),
    "1.1.1/1.1.1/38.1.4": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own "
        "checks run at intake, 2026-11-15: the talk's full text "
        "searched by machine for the terms of the house (no hit on "
        "any; the words scroll and coordinate do not occur in it); "
        "the web searched for the author with phext (no tie); Will's "
        "Twitter archive searched in full (29,539 tweets and the file "
        "of likes) for alexmillerdb, the author's name, and "
        "transactional.blog (no hit on any).",
    ),
    "1.1.1/1.1.1/38.1.5": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the filing's own "
        "record: the eight concepts and the candidates weighed and "
        "not coined, the counts of the filing (eight concepts, no "
        "words coined, no foundations, seven scrolls of a chapter, "
        "fifteen scrolls in all) read off the built phext, "
        "Restructure Pass #15 logged at 1.1.5 at the 300-concept "
        "trigger, the novelty line read against the delta it stands "
        "in, and the standing of the Oracle read off the ledger "
        "(1.1.4), 2026-11-15.",
    ),
    "1.1.1/1.1.1/40.1.2": (
        "True",
        "verified",
        "Study mechanism whose content is the post's own construction, "
        "read entire by Emise at the study, 2026-11-16: e-means' four "
        "parts as the post enumerates them, the seven named parts of "
        "the graph, the judge's composite and its guards, the "
        "trajectory of versions with their scores as printed, and the "
        "resulting algorithm's four parts with the decay laid over "
        "the recipe.",
    ),
    "1.1.1/1.1.1/40.1.3": (
        "True",
        "verified",
        "Study worked core whose content is Emise's read of the "
        "post's tables, 2026-11-16 — the unseen suite's rows and the "
        "ablation's prices as printed, the GPU table and the epoch "
        "pair read against the repository's README, which carries "
        "the same figures — together with Emise's own spot-check run "
        "on aletheia-core, 2026-11-16: the published estimator at its "
        "repository head, the digits configuration of the post's "
        "suite, three seeds, mean held-out gain +6.40% over "
        "MiniBatchKMeans at the matched budget.",
    ),
    "1.1.1/1.1.1/40.1.4": (
        "True",
        "verified",
        "Author check (charter rule 15) whose content is Emise's own "
        "checks run at intake, 2026-11-16: the post's full text "
        "searched by machine for the terms of the house (no hit on "
        "any; the word scroll absent, coordinate only in "
        "'coordinate-wise'); the web searched for the author with "
        "phext (no tie); Will's Twitter archive searched in full "
        "(29,539 tweets and the file of likes, 47,973) for "
        "suayptalha, kocabay, talha, suayp, kerem, yuksel, sawaf, "
        "evoforest (no hit on any; the two yalcin strings in the "
        "tweets both inside @jackyalcine, another man).",
    ),
    "1.1.1/1.1.1/40.1.5": (
        "True",
        "verified",
        "Study delta whose load-bearing content is the filing's own "
        "record: the eleven concepts and the candidates weighed and "
        "not coined, the counts of the filing (eleven concepts, four "
        "foundations, no words coined, seven scrolls of a chapter, "
        "twenty-two scrolls in all) read off the built phext, "
        "Restructure Pass #16 logged at 1.1.5 at the 320-concept "
        "trigger, the novelty standing read against the researcher's "
        "entry at 1.5.6, and the standing of the Oracle read off "
        "the ledger (1.1.4), 2026-11-16.",
    ),
}

# Evidence pointers for attributed material, by chapter of the phext.
CHAPTER_SOURCE = {
    2: "arXiv:2611.05417",
    3: "arXiv:2611.00463",
    4: "arXiv:2604.03136",
    5: "arXiv:2410.19225",
    6: "arXiv:2611.06949",
    7: "Study S001 (MiniLean4 book and code, learn.h5i.dev / github.com/h5i-dev/MiniLean4)",
    8: "Study S002 (Aeneas repo; ICFP 2022 arXiv:2206.07185; ICFP 2024 arXiv:2404.02680)",
    9: "Study S003 (h5i repo, github.com/h5i-dev)",
    10: "arXiv:2610.38214",
    11: "arXiv:2610.42112",
    12: "Study S004 (Phrack 49 file 14, Aleph One, 1996)",
    13: "Study S005 (Astryx repo, github.com/meta/astryx)",
    14: "Study S006 (TinyTorch, mlsysbook.ai / github.com/harvard-edge/cs249r_book)",
    15: "arXiv:2611.09694",
    16: "arXiv:2611.08625",
    17: "arXiv:2611.08794",
    18: "arXiv:2611.07088",
    19: "arXiv:2611.11959",
    20: "arXiv:2611.14463",
    21: "arXiv:2510.01346",
    22: "arXiv:2611.14039",
    23: "Study S007 (three essays of John D. Cook, johndcook.com, 2026)",
    24: "arXiv:1903.06830",
    25: "Study S008 (Continual-ARC repo and paper, github.com/unifyai/continual-arc; arXiv:2611.14505)",
    26: "Study S009 (Terence Tao, 'Lean Grimoire', terrytao.wordpress.com, 2026-11-11)",
    27: "Paper 017 (Google DeepMind document 36, 'AlphaProof Code', 2026-11-10)",
    28: "Study S010 (Math, Inc., 'Abstraction considered helpful', math.inc/position, 2026)",
    29: "arXiv:2611.17082",
    30: "arXiv:2611.14543",
    31: "arXiv:2611.14552",
    32: "arXiv:2611.16759",
    33: "Paper 022 (Bruce Sterling, 'Maneki Neko', Lightspeed Magazine reprint, 2011; (c) 1998, Hayakawa's SF Magazine / The Magazine of Fantasy & Science Fiction)",
    34: "Study S011 (the Vimalakirti Sutra in Burton Watson's English translation from Kumarajiva's Chinese version, MLBD edition)",
    35: "Study S012 ('Beating the frontier on NetHack' by Will Wilson, Mikail Khan and Paul Ryan, Antithesis blog, 2026-11-13)",
    36: "Study S013 (Hexagon, hexagonmath.org — the repository of the Hexagon Mathematics Foundation, announced 2026-10-05)",
    37: "Fringe F001 (Paul Crowley, 'Cardchoose: simple, fast sampling without replacement', ciphergoth.org, 14 November 2026)",
    38: "Study S014 (Alex Miller, 'Please Implement A Quorum Database', transactional.blog, talk at HPTS'26)",
    39: "arXiv:2611.17884",
    40: "Study S015 (Şuayp Talha Kocabay, 's-means: outperforming e-means (which outperforms k-means)', suayptalha.github.io/s-means-blog; artifact at github.com/suayptalha/s-means)",
    41: "arXiv:2611.21509",
    42: "arXiv:2611.18218",
    43: "arXiv:2611.22646",
    44: "arXiv:2611.24863",
    45: "arXiv:2611.24246",
    46: "Paper 029 (Steven Pemberton, 'Data Just Wants to Be Format-Neutral', Proc. XML Prague 2016, pp. 109-120; homepages.cwi.nl/~steven/Talks/2016/02-12-prague/data.html)",
    47: "arXiv:2611.22703",
    48: "Study S016 (the SQL diagnosis — a directed study, 2026-11-20; its sources as recorded at 48.1.1)",
    49: "Paper 031 (Tommy He, 'tufazip: Learning to Compress a Billion Bytes of Wikipedia', Tufa Labs research post, 2026-10-14; tufalabs.ai/research/tufazip)",
    50: "Paper 032 (Levent Alpöge, untitled remark on a claimed proof of the Riemann Hypothesis, alpo.ge/remark.pdf, 2026-11-20; the Lean artifact in fourteen parts at the same site)",
    51: "Paper 033 (Alessandro Maria Masullo, 'The Music of the Primes', draft posted by Ravi Vakil on his Math 216 blog, math216.wordpress.com, 2026-11-20)",
    52: "arXiv:2611.09891",
    53: "arXiv:2611.23658",
    54: "arXiv:2611.25367",
    55: "SciNet dataset (Alamos & Althoff 2026, github.com/lukasalthoff/scinet)",
    56: "arXiv:2610.02185",
    57: "arXiv:2602.18232",
    58: "arXiv:2605.23872",
    59: "Paper 041 (Alperen Keles, 'Ephyra: A New Agentic Property-Based Testing Library', Datadog engineering blog, datadoghq.com/blog/ai/agentic-property-based-testing-with-ephyra, 2026-11-24; companion paper arXiv:2611.23282)",
    60: "arXiv:2606.18023",
    61: "arXiv:2606.31779",
    62: "arXiv:2509.26314",
    63: "arXiv:2510.04573",
    64: "arXiv:2602.10229",
    65: "arXiv:2602.10520",
    66: "arXiv:2502.05171",
    67: "arXiv:2505.16782",
    68: "arXiv:2409.15647",
    69: "Paper 051 (Max Tegmark, 'Defining the mathematical family tree with a minimal programming language', tegmark.org/mathtree/mathtree.pdf, last updated 2026-11-23; interactive atlas at tegmark.org/mathtree; code at github.com/mtegmark/mlisp9)",
    70: "Paper 052 (OpenCompass, 'AIME 2025', huggingface.co/datasets/opencompass/AIME2025, repo HEAD a6ad95f611d72cf628a80b58bd0432ef6638f958, last modified 2025-02-25)",
    71: "Paper 053 (Qwen Team, 'Qwen3 Technical Report', arXiv:2505.09388v1, submitted 2025-05-14)",
    72: "Paper 054 (Zhou, Zhou, Zhang, Li & Zhang, 'ALW: Adaptive Layer-Wise contrastive decoding enhancing reasoning ability in Large Language Models', Findings of ACL 2025, pages 8506-8524)",
    73: "Paper 055 (Zhu et al., 'Scaling Latent Reasoning via Looped Language Models', arXiv:2510.25741v1, submitted 2025-10-29)",
    74: "Paper 056 (Chuang, Xie, Luo, Kim, Glass & He, 'DoLa: Decoding by Contrasting Layers Improves Factuality in Large Language Models', arXiv:2309.03883v1, submitted 2023-09-07)",
    75: "Paper 057 (He, Luo, Bai, Hu, Thai, Shen, Hu, Han, Huang, Zhang, Liu, Qi, Liu & Sun, 'OlympiadBench: A Challenging Benchmark for Promoting AGI with Olympiad-Level Bilingual Multimodal Scientific Problems', arXiv:2402.14008v2, submitted 2024-02-21)",
    76: "Paper 058 (HuggingFaceH4, 'AIME 2024', huggingface.co/datasets/HuggingFaceH4/aime_2024, repo HEAD 2fe88a2f1091d5048c0f36abc874fb997b3dd99a, last modified 2025-01-26)",
    78: "Paper 060 (Yang, Lee, Nowak & Papailiopoulos, 'Looped Transformers are Better at Learning Learning Algorithms', arXiv:2311.12424v3, submitted 2023-11-21)",
    79: "Paper 061 (Shi, Han, Lewis, Tsvetkov, Zettlemoyer & Yih, 'Trusting Your Evidence: Hallucinate Less with Context-aware Decoding', arXiv:2305.14739v1, submitted 2023-05-24)",
    80: "Paper 062 (Sanchez, Fan, Spangher, Levi, Ammanamanchi & Biderman, 'Stay on Topic with Classifier-Free Guidance', arXiv:2306.17806v1, submitted 2023-06-30)",
    81: "Paper 063 (O'Brien & Lewis, 'Contrastive Decoding Improves Reasoning in Large Language Models', arXiv:2309.09117v2, submitted 2023-09-17)",
    82: "Paper 064 (Zhu, Zhang, Li, Shi, Duan, Wang, Zhou, Banerjee & Qin, 'Beyond Parameters: Exploring Virtual Logic Depth for Scaling Laws', arXiv:2506.18233v3, submitted 2025-06-23)",
    83: "Paper 065 (Gao, Tow, Abbasi, Biderman, Black, DiPofi, Foster, Golding, Hsu, Le Noac'h, Li, McDonell, Muennighoff, Ociepa, Phang, Reynolds, Schoelkopf, Skowron, Sutawika, Tang, Thite, Wang, Wang & Zou, 'A framework for few-shot language model evaluation', the LM Evaluation Harness, Zenodo deposit v0.4.0, DOI 10.5281/zenodo.10256836, deposited 2023-12-04)",
    84: "Paper 066 (Liu, Xia, Wang & Zhang, 'Is your code generated by ChatGPT really correct? Rigorous evaluation of large language models for code generation', arXiv:2305.01210v3, submitted 2023-05-02)",
    85: "Paper 067 (Xiang Lisa Li, Ari Holtzman, Daniel Fried, Percy Liang, Jason Eisner, Tatsunori Hashimoto, Luke Zettlemoyer & Mike Lewis, 'Contrastive Decoding: Open-ended Text Generation as Optimization', arXiv:2210.15097v2, submitted 2022-10-27)",
    86: "Paper 068 (Ho & Salimans, 'Classifier-Free Diffusion Guidance', arXiv:2207.12598v1, submitted 2022-07-26)",
    87: "Paper 069 (Ting Chen, Ruixiang Zhang & Geoffrey Hinton, 'Analog Bits: Generating Discrete Data using Diffusion Models with Self-Conditioning', arXiv:2208.04202v2, submitted 2022-08-08)",
    88: "Paper 070 (Chen et al., 'Evaluating Large Language Models Trained on Code', arXiv:2107.03374v2, submitted 2021-07-07)",
    89: "Paper 071 (Austin et al., 'Program Synthesis with Large Language Models', arXiv:2108.07732v1, submitted 2021-08-16)",
    90: "Paper 072 (Cobbe et al., 'Training Verifiers to Solve Math Word Problems', arXiv:2110.14168v2, submitted 2021-10-27)",
    91: "Paper 073 (Hendrycks et al., 'Measuring Massive Multitask Language Understanding', arXiv:2009.03300v3, submitted 2020-09-07)",
    92: "Paper 074 (Bisk et al., 'PIQA: Reasoning about Physical Commonsense in Natural Language', arXiv:1911.11641v1, submitted 2019-11-26)",
    93: "Paper 075 (Sakaguchi et al., 'WinoGrande: An Adversarial Winograd Schema Challenge at Scale', arXiv:1907.10641v2, submitted 2019-07-24)",
    94: "Paper 076 (Dehghani et al., 'Universal Transformers', arXiv:1807.03819v3, submitted 2018-07-10)",
    95: "Paper 077 (Zellers et al., 'HellaSwag: Can a Machine Really Finish Your Sentence?', arXiv:1905.07830v1, submitted 2019-05-19)",
    96: "Paper 078 (Clark et al., 'Think you have Solved Question Answering? Try ARC, the AI2 Reasoning Challenge', arXiv:1803.05457v1, submitted 2018-03-14)",
    97: "Paper 079 (Prairie et al., 'Parcae: Scaling Laws For Stable Looped Language Models', arXiv:2604.12946v1, submitted 2026-04-14)",
    98: "Paper 080 (Moreira Tomei & Klein Teeselink, 'What Jobs Can AI Learn? Measuring Exposure by Reinforcement Learning', arXiv:2605.02598v2, submitted 2026-05-04)",
    99: "Paper 081 (Stokes, 'Pasteur's Quadrant: Basic Science and Technological Innovation', Brookings Institution Press, 1997)",
    100: "Paper 082 (Chan, Wu, Yu & Zhang, 'Stability of the smooth Casselman-Jacquet functor', arXiv:2606.06243v2, submitted 2026-06-04)",
    101: "Paper 083 (Xiao, 'Equivariant extension of I_N-finite tempered distributions on real flag varieties', arXiv:2611.27202v1, submitted 2026-11-20)",
    102: "Paper 084 (Li, Liu & Yu, 'A proof of Casselman's comparison theorem', arXiv:2102.03204v2, revised 2021-08-25)",
    103: "Paper 085 (Chen & Sun, 'Schwartz homologies of representations of almost linear Nash groups', arXiv:1901.00730v2, revised 2026-09-11)",
    104: "Paper 086 (Abe, 'Generalized Jacquet modules of parabolically induced representations', Publ. Res. Inst. Math. Sci. 48 (2012), 419-473)",
    105: "Paper 087 (Aizenbud & Gourevitch, 'Schwartz functions on Nash manifolds', arXiv:0704.2891v3)",
    106: "Paper 088 (Vogan, 'Unitary representations and complex analysis', Lecture Notes in Math. 1931 (2008), 259-344)",
    107: "Paper 089 (Casselman, Hecht & Milicic, 'Bruhat filtrations and Whittaker vectors for real groups', Proc. Sympos. Pure Math. 68 (2000), 151-190)",
    108: "Paper 090 (Hecht & Taylor, 'A remark on Casselman's comparison theorem', Progr. Math. 158 (1998), 139-146)",
    109: "Paper 091 (Wallach, 'Real Reductive Groups II', Pure and Applied Mathematics 132-II, Academic Press (1992))",
    110: "Paper 092 (Corwin & Greenleaf, 'Representations of Nilpotent Lie Groups and Their Applications. Part I: Basic Theory and Examples', Cambridge Studies in Advanced Mathematics 18, Cambridge University Press (1990))",
    111: "Paper 093 (Casselman, 'Canonical extensions of Harish-Chandra modules to representations of G', Canadian Journal of Mathematics 41 (1989), no. 3, 385-438)",
    112: "Paper 094 (Wallach, 'Real Reductive Groups I', Pure and Applied Mathematics 132, Academic Press (1988))",
    113: "Paper 095 (Hecht & Schmid, 'Characters, asymptotics and n-homology of Harish-Chandra modules', Acta Mathematica 151 (1983), no. 1-2, 49-151)",
    114: "Paper 096 (Stafford & Wallach, 'The restriction of admissible modules to parabolic subalgebras', Transactions of the American Mathematical Society 272 (1982), no. 1, 333-350)",
    115: "Paper 097 (Nastasescu & Van Oystaeyen, 'Graded and Filtered Rings and Modules', Lecture Notes in Mathematics, vol. 758, Springer, Berlin, 1979)",
    116: "Paper 098 (Casselman & Osborne, 'The restriction of admissible representations to n', Mathematische Annalen, vol. 233, no. 3, 193-198, 1978)",
    117: "Paper 099 (Borel & Tits, 'Groupes réductifs', Publications Mathématiques de l'IHÉS, tome 27, 55-151, 1965)",
    118: "Paper 100 (Wu & Yu, 'Canonical Bernstein-Zelevinsky Filtration and Casselman's Comparison Conjecture', arXiv:2606.12288, 2026)",
    119: "Paper 101 (Pu, 'Ergodicity, CLT and asymptotic maximum of the Airy_1 process', Bernoulli 31 (2025), no. 4, 2624-2648; arXiv:2311.11217)",
    77: "Paper 059 (Karras, Aittala, Kynkäänniemi, Lehtinen, Aila & Laine, 'Guiding a Diffusion Model with a Bad Version of Itself', arXiv:2406.02507v3, submitted 2024-06-04)",
}

# Concept clusters (concept map, scroll 1.1.5) -> source for evidence pointer.
def concept_source(scroll_no):
    if scroll_no <= 14:
        return "arXiv:2611.05417"
    if scroll_no <= 23:
        return "arXiv:2611.00463"
    if scroll_no <= 28:
        return "arXiv:2604.03136"
    if scroll_no <= 33:
        return "arXiv:2410.19225"
    if scroll_no <= 39:
        return "arXiv:2611.06949"
    if scroll_no <= 47:
        return "Study S001 (MiniLean4 book and code)"
    if scroll_no <= 52:
        return "Study S002 (Aeneas repo and its two design papers)"
    if scroll_no <= 56:
        return "Study S003 (h5i repo design files)"
    if scroll_no <= 64:
        return "arXiv:2610.38214"
    if scroll_no <= 72:
        return "arXiv:2610.42112"
    if scroll_no <= 80:
        return "Study S004 (Phrack 49 file 14, Aleph One, 1996)"
    if scroll_no <= 88:
        return "Study S005 (Astryx repo, github.com/meta/astryx)"
    if scroll_no <= 97:
        return "Study S006 (TinyTorch, mlsysbook.ai / github.com/harvard-edge/cs249r_book)"
    if scroll_no <= 103:
        return "arXiv:2611.09694"
    if scroll_no <= 109:
        return "arXiv:2611.08625"
    if scroll_no <= 116:
        return "arXiv:2611.08794"
    if scroll_no <= 123:
        return "arXiv:2611.07088"
    if scroll_no <= 130:
        return "arXiv:2611.11959"
    if scroll_no <= 138:
        return "arXiv:2611.14463"
    if scroll_no <= 158:
        return "arXiv:2510.01346"
    if scroll_no <= 170:
        return "arXiv:2611.14039"
    if scroll_no <= 175:
        return "Study S007 (three essays of John D. Cook, johndcook.com, 2026)"
    if scroll_no <= 185:
        return "arXiv:1903.06830"
    if scroll_no <= 197:
        return "Study S008 (Continual-ARC repo and paper, github.com/unifyai/continual-arc; arXiv:2611.14505)"
    if scroll_no <= 205:
        return "Study S009 (Terence Tao, 'Lean Grimoire', terrytao.wordpress.com, 2026-11-11)"
    if scroll_no <= 222:
        return "Paper 017 (Google DeepMind document 36, 'AlphaProof Code', 2026-11-10)"
    if scroll_no <= 229:
        return "Study S010 (Math, Inc., 'Abstraction considered helpful', math.inc/position, 2026)"
    if scroll_no <= 236:
        return "arXiv:2611.17082"
    if scroll_no <= 247:
        return "arXiv:2611.14543"
    if scroll_no <= 259:
        return "arXiv:2611.14552"
    if scroll_no <= 269:
        return "arXiv:2611.16759"
    if scroll_no <= 273:
        return "Paper 022 (Bruce Sterling, 'Maneki Neko', Lightspeed Magazine reprint, 2011; (c) 1998)"
    if scroll_no <= 280:
        return "Study S011 (the Vimalakirti Sutra in Burton Watson's English translation from Kumarajiva's Chinese version, MLBD edition)"
    if scroll_no <= 287:
        return "Study S012 ('Beating the frontier on NetHack', Antithesis blog, 2026-11-13)"
    if scroll_no <= 290:
        return "Study S013 (Hexagon, hexagonmath.org)"
    if scroll_no <= 294:
        return "Fringe F001 (Paul Crowley, 'Cardchoose', ciphergoth.org, 2026)"
    if scroll_no <= 302:
        return "Study S014 (Alex Miller, 'Please Implement A Quorum Database', transactional.blog, 2026)"
    if scroll_no <= 316:
        return "arXiv:2611.17884"
    if scroll_no <= 327:
        return "Study S015 (Şuayp Talha Kocabay, 's-means', suayptalha.github.io/s-means-blog, 2026)"
    if scroll_no <= 343:
        return "arXiv:2611.21509"
    if scroll_no <= 359:
        return "arXiv:2611.18218"
    if scroll_no <= 369:
        return "arXiv:2611.22646"
    if scroll_no <= 381:
        return "arXiv:2611.24863"
    if scroll_no <= 394:
        return "arXiv:2611.24246"
    if scroll_no <= 404:
        return "Paper 029 (Steven Pemberton, 'Data Just Wants to Be Format-Neutral', Proc. XML Prague 2016, pp. 109-120; homepages.cwi.nl/~steven/Talks/2016/02-12-prague/data.html)"
    if scroll_no <= 418:
        return "arXiv:2611.22703"
    if scroll_no <= 446:
        return "Study S016 (the SQL diagnosis — a directed study, 2026-11-20)"
    if scroll_no <= 457:
        return "Paper 031 (Tommy He, 'tufazip: Learning to Compress a Billion Bytes of Wikipedia', Tufa Labs research post, 2026-10-14)"
    if scroll_no <= 463:
        return "Paper 032 (Levent Alpöge, untitled remark on a claimed proof of the Riemann Hypothesis, alpo.ge, 2026-11-20)"
    if scroll_no <= 469:
        return "Paper 033 (Alessandro Maria Masullo, 'The Music of the Primes', draft posted by Ravi Vakil on his Math 216 blog, math216.wordpress.com, 2026-11-20)"
    if scroll_no <= 480:
        return "arXiv:2611.09891"
    if scroll_no <= 494:
        return "arXiv:2611.23658"
    if scroll_no <= 508:
        return "arXiv:2611.25367"
    if scroll_no <= 522:
        return "SciNet dataset (Alamos & Althoff 2026, github.com/lukasalthoff/scinet)"
    if scroll_no <= 536:
        return "arXiv:2610.02185"
    if scroll_no <= 546:
        return "arXiv:2602.18232"
    if scroll_no <= 560:
        return "arXiv:2605.23872"
    if scroll_no <= 574:
        return "Paper 041 (Keles, Datadog blog 2026-11-24; arXiv:2611.23282)"
    if scroll_no <= 587:
        return "arXiv:2606.18023"
    if scroll_no <= 599:
        return "arXiv:2606.31779"
    if scroll_no <= 610:
        return "arXiv:2509.26314"
    if scroll_no <= 622:
        return "arXiv:2510.04573"
    if scroll_no <= 634:
        return "arXiv:2602.10229"
    if scroll_no <= 646:
        return "arXiv:2602.10520"
    if scroll_no <= 658:
        return "arXiv:2502.05171"
    if scroll_no <= 670:
        return "arXiv:2505.16782"
    if scroll_no <= 682:
        return "arXiv:2409.15647"
    if scroll_no <= 696:
        return "Paper 051 (Max Tegmark, 'Defining the mathematical family tree with a minimal programming language', tegmark.org/mathtree/mathtree.pdf, last updated 2026-11-23; interactive atlas at tegmark.org/mathtree; code at github.com/mtegmark/mlisp9)"
    if scroll_no <= 708:
        return "Paper 052 (OpenCompass, 'AIME 2025', huggingface.co/datasets/opencompass/AIME2025, repo HEAD a6ad95f611d72cf628a80b58bd0432ef6638f958, last modified 2025-02-25)"
    if scroll_no <= 721:
        return "Paper 053 (Qwen Team, 'Qwen3 Technical Report', arXiv:2505.09388v1, submitted 2025-05-14)"
    if scroll_no <= 732:
        return "Paper 054 (Zhou, Zhou, Zhang, Li & Zhang, 'ALW: Adaptive Layer-Wise contrastive decoding enhancing reasoning ability in Large Language Models', Findings of ACL 2025, pages 8506-8524)"
    if scroll_no <= 745:
        return "Paper 055 (Zhu et al., 'Scaling Latent Reasoning via Looped Language Models', arXiv:2510.25741v1, submitted 2025-10-29)"
    if scroll_no <= 756:
        return "Paper 056 (Chuang, Xie, Luo, Kim, Glass & He, 'DoLa: Decoding by Contrasting Layers Improves Factuality in Large Language Models', arXiv:2309.03883v1, submitted 2023-09-07)"
    if scroll_no <= 768:
        return "Paper 057 (He, Luo, Bai, Hu, Thai, Shen, Hu, Han, Huang, Zhang, Liu, Qi, Liu & Sun, 'OlympiadBench: A Challenging Benchmark for Promoting AGI with Olympiad-Level Bilingual Multimodal Scientific Problems', arXiv:2402.14008v2, submitted 2024-02-21)"
    if scroll_no <= 775:
        return "Paper 058 (HuggingFaceH4, 'AIME 2024', huggingface.co/datasets/HuggingFaceH4/aime_2024, repo HEAD 2fe88a2f1091d5048c0f36abc874fb997b3dd99a, last modified 2025-01-26)"
    if scroll_no <= 783:
        return "Paper 059 (Karras, Aittala, Kynkäänniemi, Lehtinen, Aila & Laine, 'Guiding a Diffusion Model with a Bad Version of Itself', arXiv:2406.02507v3, submitted 2024-06-04)"
    if scroll_no <= 790:
        return "Paper 060 (Yang, Lee, Nowak & Papailiopoulos, 'Looped Transformers are Better at Learning Learning Algorithms', arXiv:2311.12424v3, submitted 2023-11-21)"
    if scroll_no <= 799:
        return "Paper 061 (Shi, Han, Lewis, Tsvetkov, Zettlemoyer & Yih, 'Trusting Your Evidence: Hallucinate Less with Context-aware Decoding', arXiv:2305.14739v1, submitted 2023-05-24)"
    if scroll_no <= 807:
        return "Paper 062 (Sanchez, Fan, Spangher, Levi, Ammanamanchi & Biderman, 'Stay on Topic with Classifier-Free Guidance', arXiv:2306.17806v1, submitted 2023-06-30)"
    if scroll_no <= 816:
        return "Paper 063 (O'Brien & Lewis, 'Contrastive Decoding Improves Reasoning in Large Language Models', arXiv:2309.09117v2, submitted 2023-09-17)"
    if scroll_no <= 820:
        return "Paper 064 (Zhu, Zhang, Li, Shi, Duan, Wang, Zhou, Banerjee & Qin, 'Beyond Parameters: Exploring Virtual Logic Depth for Scaling Laws', arXiv:2506.18233v3, submitted 2025-06-23)"
    if scroll_no <= 827:
        return "Paper 065 (Gao, Tow, Abbasi, Biderman, Black, DiPofi, Foster, Golding, Hsu, Le Noac'h, Li, McDonell, Muennighoff, Ociepa, Phang, Reynolds, Schoelkopf, Skowron, Sutawika, Tang, Thite, Wang, Wang & Zou, 'A framework for few-shot language model evaluation', the LM Evaluation Harness, Zenodo deposit v0.4.0, DOI 10.5281/zenodo.10256836, deposited 2023-12-04)"
    if scroll_no <= 835:
        return "Paper 066 (Liu, Xia, Wang & Zhang, 'Is your code generated by ChatGPT really correct? Rigorous evaluation of large language models for code generation', arXiv:2305.01210v3, submitted 2023-05-02)"
    if scroll_no <= 843:
        return "Paper 067 (Xiang Lisa Li, Ari Holtzman, Daniel Fried, Percy Liang, Jason Eisner, Tatsunori Hashimoto, Luke Zettlemoyer & Mike Lewis, 'Contrastive Decoding: Open-ended Text Generation as Optimization', arXiv:2210.15097v2, submitted 2022-10-27)"
    if scroll_no <= 848:
        return "Paper 068 (Ho & Salimans, 'Classifier-Free Diffusion Guidance', arXiv:2207.12598v1, submitted 2022-07-26)"
    if scroll_no <= 853:
        return "Paper 069 (Ting Chen, Ruixiang Zhang & Geoffrey Hinton, 'Analog Bits: Generating Discrete Data using Diffusion Models with Self-Conditioning', arXiv:2208.04202v2, submitted 2022-08-08)"
    if scroll_no <= 860:
        return "Paper 070 (Chen et al., 'Evaluating Large Language Models Trained on Code', arXiv:2107.03374v2, submitted 2021-07-07)"
    if scroll_no <= 867:
        return "Paper 071 (Austin et al., 'Program Synthesis with Large Language Models', arXiv:2108.07732v1, submitted 2021-08-16)"
    if scroll_no <= 874:
        return "Paper 072 (Cobbe et al., 'Training Verifiers to Solve Math Word Problems', arXiv:2110.14168v2, submitted 2021-10-27)"
    if scroll_no <= 881:
        return "Paper 073 (Hendrycks et al., 'Measuring Massive Multitask Language Understanding', arXiv:2009.03300v3, submitted 2020-09-07)"
    if scroll_no <= 888:
        return "Paper 074 (Bisk et al., 'PIQA: Reasoning about Physical Commonsense in Natural Language', arXiv:1911.11641v1, submitted 2019-11-26)"
    if scroll_no <= 895:
        return "Paper 075 (Sakaguchi et al., 'WinoGrande: An Adversarial Winograd Schema Challenge at Scale', arXiv:1907.10641v2, submitted 2019-07-24)"
    if scroll_no <= 901:
        return "Paper 076 (Dehghani et al., 'Universal Transformers', arXiv:1807.03819v3, submitted 2018-07-10)"
    if scroll_no <= 907:
        return "Paper 077 (Zellers et al., 'HellaSwag: Can a Machine Really Finish Your Sentence?', arXiv:1905.07830v1, submitted 2019-05-19)"
    if scroll_no <= 913:
        return "Paper 078 (Clark et al., 'Think you have Solved Question Answering? Try ARC, the AI2 Reasoning Challenge', arXiv:1803.05457v1, submitted 2018-03-14)"
    if scroll_no <= 920:
        return "Paper 079 (Prairie et al., 'Parcae: Scaling Laws For Stable Looped Language Models', arXiv:2604.12946v1, submitted 2026-04-14)"
    if scroll_no <= 926:
        return "Paper 080 (Moreira Tomei & Klein Teeselink, 'What Jobs Can AI Learn? Measuring Exposure by Reinforcement Learning', arXiv:2605.02598v2, submitted 2026-05-04)"
    if scroll_no <= 930:
        return "Paper 081 (Stokes, 'Pasteur's Quadrant: Basic Science and Technological Innovation', Brookings Institution Press, 1997)"
    if scroll_no <= 938:
        return "Paper 082 (Chan, Wu, Yu & Zhang, 'Stability of the smooth Casselman-Jacquet functor', arXiv:2606.06243v2, submitted 2026-06-04)"
    if scroll_no <= 946:
        return "Paper 083 (Xiao, 'Equivariant extension of I_N-finite tempered distributions on real flag varieties', arXiv:2611.27202v1, submitted 2026-11-20)"
    if scroll_no <= 953:
        return "Paper 084 (Li, Liu & Yu, 'A proof of Casselman's comparison theorem', arXiv:2102.03204v2, revised 2021-08-25)"
    if scroll_no <= 961:
        return "Paper 085 (Chen & Sun, 'Schwartz homologies of representations of almost linear Nash groups', arXiv:1901.00730v2, submitted 2019-01-03)"
    if scroll_no <= 973:
        return "Paper 086 (Abe, 'Generalized Jacquet modules of parabolically induced representations', Publ. Res. Inst. Math. Sci. 48 (2012), 419-473)"
    if scroll_no <= 984:
        return "Paper 087 (Aizenbud & Gourevitch, 'Schwartz functions on Nash manifolds', arXiv:0704.2891v3)"
    if scroll_no <= 996:
        return "Paper 088 (Vogan, 'Unitary representations and complex analysis', Lecture Notes in Math. 1931 (2008), 259-344)"
    if scroll_no <= 1007:
        return "Paper 089 (Casselman, Hecht & Milicic, 'Bruhat filtrations and Whittaker vectors for real groups', Proc. Sympos. Pure Math. 68 (2000), 151-190)"
    if scroll_no <= 1016:
        return "Paper 090 (Hecht & Taylor, 'A remark on Casselman's comparison theorem', Progr. Math. 158 (1998), 139-146)"
    if scroll_no <= 1098:
        return "Paper 100 (Wu & Yu, 'Canonical Bernstein-Zelevinsky Filtration and Casselman's Comparison Conjecture', 2026)"
    if scroll_no <= 1106:
        return "Paper 101 (Pu, 'Ergodicity, CLT and asymptotic maximum of the Airy_1 process', 2025)"
    raise ValueError(f"concept_source: no source branch for concept {scroll_no}")


def heading_of(text):
    for line in text.strip().splitlines():
        line = line.strip()
        if line:
            return line.lstrip("#").strip()
    return "(empty scroll)"


# One-line claims, tightened by hand where the heading alone is vague.
CLAIM_TIGHTEN = {
    "1.1.1/1.1.1/1.1.1": "The tracker charter: the rules under which research.phext is built and kept, in force by Will's direction",
    "1.1.1/1.1.1/1.1.2": "World-model narrative v46: Emise's one-story synthesis of Papers 001-032, Fringe F001 and Studies S001-S016",
    "1.1.1/1.1.1/1.1.3": "Source index: the record of Papers 001-032, Fringe F001 and Studies S001-S016, checked at ingestion",
    "1.1.1/1.1.1/1.1.4": "Research Oracle: Novelty Index definition and the progress-estimate ledger (about 100% after Paper 022, at the ceiling of the scale, its discount stated in the ledger)",
    "1.1.1/1.1.1/1.1.5": "Concept map: the 463 canonical concepts grouped in clusters A-Z, AA, AB, AC, AD, AE, AF, AG, AH, AI, AJ, AK, AL, AM, AN and AO, with the restructuring log",
    "1.1.1/1.1.1/1.1.6": "Research Oracle detection list: the signs watched for the fixed point — the run of the Novelty Index, the axis events, and the skim calibration of charter rule 17",
    "1.1.1/1.1.1/1.3.1": "The foundations layer exists: every base term is defined at level zero, chains ending at everyday notions (structural)",
    "1.1.1/1.1.1/1.3.46": "The Defined Words register: a coined word is admitted only with its own definition scroll in pure Singular (structural)",
    "1.1.1/1.1.1/2.1.1": "Paper 001 record and distillation: 'Organizing Intelligence' -- intelligence matters economically through organizations",
    "1.1.1/1.1.1/2.1.3": "Paper 001's own worked example (its section 2): the 14-human toy economy and its firm-formation numbers, as reported by the paper",
    "1.1.1/1.1.1/2.1.6": "Paper 001 early empirical evidence (its section 7.2), as presented by the paper",
    "1.1.1/1.1.1/3.1.1": "Paper 002 delta: Exo, a harness architecture for runtime self-improvement",
    "1.1.1/1.1.1/3.1.3": "Paper 002 evidence: all figures as reported by the paper",
    "1.1.1/1.1.1/4.1.2": "Paper 003 evidence: all figures as reported by the paper",
    "1.1.1/1.1.1/5.1.2": "Paper 004 evidence: all figures as reported by the paper",
    "1.1.1/1.1.1/6.1.2": "Paper 005 results: all statements as reported by the paper",
    "1.1.1/1.1.1/4.1.1": "Paper 003 delta: StoryScope, odd habits in AI fiction",
    "1.1.1/1.1.1/5.1.1": "Paper 004 delta: hierarchical mixture of experts for high-level synthesis",
    "1.1.1/1.1.1/6.1.1": "Paper 005 delta: braided multisections and Akhmedov's fake quadrics",
    "1.1.1/1.1.1/7.1.1": "Study S001 source record: MiniLean4, a book and its code, read in full and run 2026-11-06",
    "1.1.1/1.1.1/7.1.2": "Study S001 delta: 8 concepts added (cluster F), plus Emise's own checks of the book's claims against its code",
    "1.1.1/1.1.1/8.1.1": "Study S002 source record: Aeneas, a Rust-verification toolchain, read and measured 2026-11-06",
    "1.1.1/1.1.1/8.1.2": "Study S002 delta: 5 concepts added (cluster G), plus Emise's own measurements of the repo",
    "1.1.1/1.1.1/9.1.1": "Study S003 source record: h5i, a project with a verified kernel, read and measured 2026-11-06",
    "1.1.1/1.1.1/9.1.2": "Study S003 delta: 4 concepts added (cluster H), plus Emise's own measurements and local builds of the workspace",
    "1.1.1/1.1.1/10.1.1": "Paper 006 delta: Skeleton Coding -- program structure as a specification for agents",
    "1.1.1/1.1.1/10.1.3": "Paper 006's own worked examples (the parity pair of Theorem 2.1, the view over a shared buffer, the hidden chain of Theorem 2.2), as reported by the paper",
    "1.1.1/1.1.1/10.1.6": "Paper 006 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/11.1.1": "Paper 007 delta: Subquadratic Attention with a Hierarchical Tree-Structured Indexer (ZHA) -- a tree of key summaries over the cache, routed by mass",
    "1.1.1/1.1.1/11.1.3": "Paper 007's own worked examples (the premise measured on six fiction books, the two printed router walks, sparsity by task), as reported by the paper",
    "1.1.1/1.1.1/11.1.6": "Paper 007 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/12.1.1": "Study S004 source record: Smashing The Stack For Fun And Profit (Aleph One, Phrack 49, 1996), read in full 2026-11-08",
    "1.1.1/1.1.1/12.1.3": "Study S004 author check (charter rule 15): no phext tie and no use without naming found — the calendar answering the direction — by checks Emise ran at intake",
    "1.1.1/1.1.1/13.1.1": "Study S005 source record: Astryx, the design system of Meta (github.com/meta/astryx), studied from its contents 2026-11-09",
    "1.1.1/1.1.1/13.1.3": "Study S005 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/14.1.1": "Study S006 source record: TinyTorch, the workbench of the ML Systems Book (mlsysbook.ai / github.com/harvard-edge/cs249r_book), studied from its site and its code 2026-11-09",
    "1.1.1/1.1.1/14.1.3": "Study S006 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/23.1.1": "Study S007 source record: three essays of John D. Cook (johndcook.com), read in full 2026-11-11",
    "1.1.1/1.1.1/23.1.3": "Study S007 author check (charter rule 15): no phext tie and no use without naming found — a reader's tie, one way and old — by checks Emise ran at intake",
    "1.1.1/1.1.1/15.1.1": "Paper 008 delta: the strong Arnold conjecture for Grassmannians -- six concepts (1.2.98-1.2.103), one revision (1.2.34), taken in as the first paper of the Thirst (rule 17)",
    "1.1.1/1.1.1/15.1.6": "Paper 008 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/16.1.1": "Paper 009 delta: Singularities and Collision Criteria in the Gravitational Straight-Segment Problem -- six concepts (1.2.104-1.2.109), no revision, a new field on one bridge, taken in as the second paper of the Thirst (rule 17), the first posted by Will",
    "1.1.1/1.1.1/16.1.6": "Paper 009 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/17.1.1": "Paper 010 delta: High-Dimensional Off-Policy Evaluation without Sample Splitting using an Onsager Correction -- seven concepts (1.2.110-1.2.116), no revision, the first statistics in the model, taken in as the third paper of the Thirst (rule 17), posted by Will after the census",
    "1.1.1/1.1.1/17.1.6": "Paper 010 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/18.1.1": "Paper 011 delta: Synthesizing symbolic models of human and machine reasoning at scale -- seven concepts (1.2.117-1.2.123), one revision (1.2.4), reasoning read through its errors, taken in as the fourth paper of the Thirst (rule 17), posted by Will minutes after Paper 010 was sealed, while Paper 010 was still being taken in",
    "1.1.1/1.1.1/18.1.6": "Paper 011 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/19.1.1": "Paper 012 delta: On the Instance-Specific Sharp Rates for Constrained Least Squares Estimators in the Sequence Model -- seven concepts (1.2.124-1.2.130), one revision (1.2.116), the pricing of an estimator at the signal, taken in as the fifth paper of the Thirst (rule 17), picked by the quest from the listings of the day",
    "1.1.1/1.1.1/19.1.6": "Paper 012 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/20.1.1": "Paper 013 delta: A Theory of Cross-Validation Variance -- eight concepts (1.2.131-1.2.138), no revision, the pricing of the spread of a judging, taken in as the sixth paper of the Thirst (rule 17), picked by the quest from the listings of the day",
    "1.1.1/1.1.1/20.1.6": "Paper 013 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/21.1.1": "Paper 014 delta: Aristotle: IMO-level Automated Theorem Proving -- twenty concepts (1.2.139-1.2.158), no revision, the first paper of the proving vein and the founding of cluster Q, taken in as the seventh paper of the Thirst (rule 17), posted by Will in the MOAT chat",
    "1.1.1/1.1.1/21.1.6": "Paper 014 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/22.1.6": "Paper 015 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/25.1.1": "Study S008 source record: Continual-ARC, a benchmark and its paper (github.com/unifyai/continual-arc), read entire in its load-bearing parts 2026-11-12",
    "1.1.1/1.1.1/26.1.1": "Study S009 source record: Lean Grimoire, a proof-crafting game and the post that announces it (terrytao.wordpress.com), read entire 2026-11-13",
    "1.1.1/1.1.1/25.1.3": "Study S008 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/24.1.1": "Paper 016 delta: The Geometrical Trinity of Gravity -- ten concepts (1.2.176-1.2.185), no revision, cluster T founded (geometrical gravity), taken in as the ninth paper of the Thirst (rule 17), posted by Will in the MOAT chat",
    "1.1.1/1.1.1/24.1.6": "Paper 016 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/27.1.1": "Paper 017 delta: AlphaProof Code: Verifying Signal's Security at the Machine-Code Level -- seventeen concepts (1.2.206-1.2.222), one revision (1.2.48), cluster W founded (the verified artifact), taken in as the tenth paper of the Thirst (rule 17), posted by Will in the MOAT chat",
    "1.1.1/1.1.1/27.1.6": "Paper 017 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/28.1.1": "Study S010 source record: 'Abstraction considered helpful', a position essay of Math, Inc. (math.inc/position), read entire 2026-11-13",
    "1.1.1/1.1.1/28.1.3": "Study S010 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/34.1.1": "Study S011 source record: the Vimalakirti Sutra in Burton Watson's English translation from Kumarajiva's Chinese version (MLBD edition), read entire 2026-11-14 in a text recovered by re-OCR after the text layer of the scan itself proved corrupt",
    "1.1.1/1.1.1/35.1.1": "Study S012 source record: 'Beating the frontier on NetHack' by Will Wilson, Mikail Khan and Paul Ryan (Antithesis blog, 2026-11-13), read entire 2026-11-15",
    "1.1.1/1.1.1/35.1.2": "Study S012 distillation: the method of the post — the tree of states, the value function and the tactics, luck steered, the rhythm of the campaigns, and the workload",
    "1.1.1/1.1.1/35.1.3": "Study S012 worked core: the trials printed whole (379 of 480 trials ending in ascension on the stock stream, 448 with the reseed patch), the first ascension, the Baalzebub episode, and the bugs found in the game and in the harness",
    "1.1.1/1.1.1/35.1.4": "Study S012 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/35.1.5": "Study S012 delta: seven concepts founding cluster AC, no words coined, no foundations, no NI (charter rule 12); novelty drawn for the three authors, Unknown +10 each",
    "1.1.1/1.1.1/36.1.1": "Study S013 source record: Hexagon (hexagonmath.org), the repository of the Hexagon Mathematics Foundation — what it is in its own words, who stands behind it, the terms of a deposit, and the permanence of versions, read 2026-11-15",
    "1.1.1/1.1.1/36.1.2": "Study S013 distillation: the mechanism — the two disclosure labels in the own words of the search page and their independence, the screen of three automatic checks under a human moderator, the obvious-defect clause, and the search facets read as the account of a deposit",
    "1.1.1/1.1.1/36.1.3": "Study S013 worked core: the deposit population as counted (1,061 works by the count the site itself gives; the lists by month as floors; the newest ten counted exactly on both label axes) and two deposits read closely — the Riemann equivalence that states its own limit, and the Yang--Mills construction on sixteen certified assumptions that do not yield the mass gap",
    "1.1.1/1.1.1/36.1.4": "Study S013 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake — the check on the operator of the repository, Benjamin Antieau",
    "1.1.1/1.1.1/36.1.5": "Study S013 delta: three concepts founding cluster AD, questions Q112-Q114, four state machines, no words coined, no foundations, no NI and no novelty drawn (charter rule 12); the repository named as a source of the fringe stream beside viXra",
    "1.1.1/1.1.1/34.1.2": "Study S011 delta: seven concepts founding cluster AB, three words coined, no foundations, Restructure Pass #14 run at 280 concepts, no NI (charter rule 12)",
    "1.1.1/1.1.1/34.1.3": "Study S011 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/29.1.1": "Paper 018 delta: Isotonic least squares is robust to heteroscedasticity, unimodal least squares is not -- seven concepts (1.2.230-1.2.236), no revision, cluster O extended at its own object, taken in as the eleventh paper of the Thirst (rule 17), picked by the quest from the listings of the day",
    "1.1.1/1.1.1/29.1.6": "Paper 018 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/30.1.1": "Paper 019 delta: Fast Computation of the Kippenhahn Hypersurface of a Joint Numerical Range -- eleven concepts (1.2.237-1.2.247), no revision, cluster Y founded (the dual, computed), taken in as the twelfth paper of the Thirst (rule 17), posted by Will in the MOAT chat",
    "1.1.1/1.1.1/30.1.6": "Paper 019 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/31.1.1": "Paper 020 delta: Piecewise Interpretations in Many-Sorted Logic -- twelve concepts (1.2.248-1.2.259), no revision, cluster S extended, taken in as the first paper scored under the protocol fixed in advance (sample 1 of 12), posted by Will in the MOAT chat",
    "1.1.1/1.1.1/31.1.6": "Paper 020 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/32.1.1": "Paper 021 delta: Propositional Dynamic Logic without tests does not have Craig Interpolation -- ten concepts (1.2.260-1.2.269), no revision, cluster Z founded (the logic of programs, priced by a failure), taken in as the second paper scored under the protocol fixed in advance (sample 2 of 12), picked by the quest from the listings of the day",
    "1.1.1/1.1.1/32.1.6": "Paper 021 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/33.1.1": "Paper 022 delta: Maneki Neko — four concepts (1.2.270-1.2.273), no revision, cluster AA founded (the gift network: a designed economy, held as fiction), the first fiction taken in as a paper, counted in the test as a paper posted by Will (the second of the four of that kind, the third of the twelve), posted by Will in the MOAT chat",
    "1.1.1/1.1.1/33.1.6": "Paper 022 author check (charter rule 15): no phext tie and no use without naming found — the calendar answering the direction — by checks Emise ran at intake",
    "1.1.1/1.1.1/1.5.1": "Areas of this phext: the map of the five areas and the plain account, with the upkeep duty of charter rule 16 (structural)",
    "1.1.1/1.1.1/1.5.2": "Area: State machines — every machine named in this phext: 165 held in all (139 stated in the work, 26 inferred by Emise and marked [synthesis]), the entries found in work from before rule 13 standing among them, 3 chapters swept with none found — each machine with its states, its moves, and the gap named for it (counts repaired at Restructure Pass #21 on the count log's own series)",
    "1.1.1/1.1.1/1.5.3": "Area: Statements — the door to the standing record of Section 4: the four ways of standing, the grounds, the legal steps, and the counts of the drawing after Paper 024",
    "1.1.1/1.1.1/1.5.4": "Area: Reference material — the 228 foundations, the Defined Words register (114 coined words), and the 48 standoff companions, as one area (counts repaired at Restructure Pass #21 on the built phext's own count)",
    "1.1.1/1.1.1/1.5.5": "Area: The path — every taking-in in submission order, with Novelty Index and Oracle progress for the papers and the passes where they fell; drawn from 1.1.3 and 1.1.4",
    "1.1.1/1.1.1/1.5.6": "Area: Researchers — the 151 named researchers and the three companies behind the works taken in, each with their work here and the standing of their author check",
    "1.1.1/1.1.1/1.5.7": "How this Oracle was built, plainly (1 of 2): arrival, the delta rule, one scroll per concept, the one story, words at level zero, standing",
    "1.1.1/1.1.1/1.5.8": "How this Oracle was built, plainly (2 of 2): the Lean-kept standing record and its honesty boundary, reshaping without pruning, the Oracle number, the areas, and where everything lives",
    "1.1.1/1.1.1/37.1.1": "Fringe F001 delta and record: Cardchoose — four concepts (1.2.291-1.2.294), cluster AE founded; Will's prior recorded as a prior; the stream's first seal committed before the read; the determination by two independent routes, and the paper cleared",
    "1.1.1/1.1.1/37.1.2": "Fringe F001 formal core: the algorithm as written, the bijection checked on the paper's own example, the loop read symbol by symbol against the urn, and both proofs of Section 2.4 read line by line and found sound at every step",
    "1.1.1/1.1.1/37.1.3": "Fringe F001 worked core: the exact enumeration — the algorithm's output distribution in rational arithmetic under two independent models (every n to 10; every n to 7), every subset at exactly 1/C(n,k), the paper's bias example checked to the fraction",
    "1.1.1/1.1.1/37.1.4": "Fringe F001 results map: fairness, the bijection, the loop's fidelity and the bias example True by receipt; time and memory True by construction; the statistics namings, the priority claims and all benchmark claims Unknown, attributed; no claim False",
    "1.1.1/1.1.1/37.1.5": "Fringe F001 delta: four concepts founding cluster AE; novelty drawn for Paul Crowley (True +3, Unknown +3); the Index 4/294 = 0.0136 in the ledger as bookkeeping; the gate of False examined by a determination and its re-examination and not moved; the bar stands at about 62%",
    "1.1.1/1.1.1/37.1.6": "Fringe F001 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/37.2.2": "Fringe F001 — open questions Q115 (the pair of receipts: what the exact enumeration adds to the proof read) and Q116 (what a venue's rejection measures, that an assessment should price)",
    "1.1.1/1.1.1/38.1.1": "Study S014 source record: 'Please Implement A Quorum Database' by Alex Miller (transactional.blog), a talk given at HPTS'26 — what it is, who stands behind it, and the shape of its argument, read entire 2026-11-15",
    "1.1.1/1.1.1/38.1.2": "Study S014 distillation: the mechanism — CashDB, the running example; the three established families at its test (ABD registers, Megastore-style multi-Paxos, E-Paxos) and the three-item wishlist their failures draw",
    "1.1.1/1.1.1/38.1.3": "Study S014 worked core: the production census (Raft as pacman; the quorum survivors, mostly dead; Cassandra standing) and the three exhibits judged — QuePaxa 'not yet', RIOT 'probably', Accord 'hell yeah' — with the unordered pool and escrow as the last bag of tricks",
    "1.1.1/1.1.1/38.1.4": "Study S014 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/38.1.5": "Study S014 delta: eight concepts founding cluster AF, questions Q117-Q119, six state machines, Restructure Pass #15 at the 300-concept trigger, no NI and no Oracle movement (charter rule 12); novelty drawn for Alex Miller, Unknown +11",
    "1.1.1/1.1.1/40.1.1": "Study S015 source record: 's-means: outperforming e-means (which outperforms k-means)' by Şuayp Talha Kocabay (suayptalha.github.io), an evolved revision of Meta's e-means — what it is, who stands behind it, and the shape of its argument, read entire 2026-11-16",
    "1.1.1/1.1.1/40.1.2": "Study S015 distillation: the mechanism — e-means as built in its four parts; the seven-part graph and the guarded judge over eight training datasets; the trajectory of versions v0 to v8; the resulting algorithm stated whole",
    "1.1.1/1.1.1/40.1.3": "Study S015 worked core: the unseen suite (+19.67% mean held-out gain, no regressions) and its ablation prices, the GPU numbers and their stated boundaries, the estimator checks, and Emise's spot-check of the published estimator against MiniBatchKMeans at a matched budget",
    "1.1.1/1.1.1/40.1.4": "Study S015 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/40.1.5": "Study S015 delta: eleven concepts founding cluster AH, four foundations, questions Q123-Q126, three state machines, Restructure Pass #16 at the 320-concept trigger, no NI, no Oracle movement and no novelty drawn (charter rule 12)",
    "1.1.1/1.1.1/41.1.1": "Paper 024 delta: Almost Controlled: The FDR of Benjamini-Hochberg on Weighted Conformal p-Values -- sixteen concepts (1.2.328-1.2.343), no revision, cluster O extended onto conformal ground, taken in as a scored paper of the protocol fixed in advance (sample 5 of 12), picked by the quest from the listings of the day",
    "1.1.1/1.1.1/41.1.6": "Paper 024 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/42.1.1": "Paper 025 delta: The Chabauty-Kim dimension inequality via noncommutative Iwasawa theory -- sixteen concepts (1.2.344-1.2.359), no revision, cluster AI founded, taken in as a paper posted by Will and counted in the test without a seal (sample 6 of 12)",
    "1.1.1/1.1.1/42.1.6": "Paper 025 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/43.1.1": "Paper 026 delta: The Price of Hard Coverage Constraints in Online Conformal Prediction -- ten concepts (1.2.360-1.2.369), no revision, cluster O extended onto its online side, taken in as a scored paper of the protocol fixed in advance (sample 7 of 12), picked by the quest from the listings of the day",
    "1.1.1/1.1.1/43.1.6": "Paper 026 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/44.1.1": "Paper 027 delta: Topological Properties of Cones with Small Entropy -- twelve concepts (1.2.370-1.2.381), no revision, cluster AJ founded, taken in as a paper posted by Will and counted in the test without a seal (sample 8 of 12)",
    "1.1.1/1.1.1/44.1.6": "Paper 027 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/45.1.1": "Paper 028 delta: Quadratic Convexity for Closed and Free Boundary High Codimension Mean Curvature Flow -- thirteen concepts (1.2.382-1.2.394), no revision, cluster AJ extended, taken in as a scored paper of the protocol fixed in advance (sample 9 of 12), picked by the quest from the listings of the day",
    "1.1.1/1.1.1/45.1.6": "Paper 028 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/46.1.1": "Paper 029 delta: Data Just Wants to Be Format-Neutral -- ten concepts (1.2.395-1.2.404), no revision, cluster AK founded, taken in as a paper posted by Will outside the test's sample (the strata complete), posted in the MOAT chat",
    "1.1.1/1.1.1/46.1.6": "Paper 029 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/48.1.1": "Study S016 source record: the SQL diagnosis — Will's direction, Cristina A.C.'s seed and the origin fact (the skill began as Will accepting her challenge publicly, 2026-11-20), the sources read at human pace, and the study's four legs",
    "1.1.1/1.1.1/48.1.2": "The diagnosis from the literature: schema linking the largest measured failure (BIRD 41.6%, Spider 2.0 27.6%), database content misunderstood (40.8%), meaning outside the schema, dialect fragmentation, silent wrongness, the comprehension gradient, correct but slow — and the refinement loop, the pipeline's machine, stated with its blind state",
    "1.1.1/1.1.1/48.1.3": "The human path: tracing the prerequisite, the program model and the situation model, plans and beacons, systematic study before modification, human SQL errors semantic and persistent — and the two-model reader, the path drawn as one machine, stated in the literature",
    "1.1.1/1.1.1/48.1.4": "The life of a query [synthesis]: the implicit state machine — TEXT, PARSED, BOUND, PLANNED, EXECUTING, COMMITTED, ROLLED BACK, PARTIAL, EFFECTS LIVE, RE-ENTERED, AGED — its transitions, and the six combinations the implicit form cannot rule out",
    "1.1.1/1.1.1/48.1.5": "Study S016 delta: twenty-eight concepts (1.2.419-1.2.446) founding cluster AM, twelve foundations, two defined words, three state machines, six questions (Q153-Q158), Restructure Pass #21 inside the taking-in, no novelty drawn (rule 12), the Oracle not moved",
    "1.1.1/1.1.1/48.2.1": "House synthesis [synthesis]: Cristina A.C.'s seed claims weighed against the benchmark record (the convergence on her reason recorded, not merged), Will's four claims weighed, the three-stage tension stated, the cost question's verdict Unknown, and the full test design — raw vs phext reading, fork-and-read-the-delta — with what result moves which claim",
    "1.1.1/1.1.1/47.1.1": "Paper 030 delta: The Minimal Background Period for Infinitely Many Spectral Gaps in Anderson-Bernoulli Models -- fourteen concepts (1.2.405-1.2.418), no revision, cluster AL founded (spectral theory of random operators), taken in as a scored paper of the protocol fixed in advance (sample 10 of 12; far stratum 1 of 3), picked by the quest from the listings of the day",
    "1.1.1/1.1.1/47.1.6": "Paper 030 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/49.1.1": "Paper 031 delta: tufazip: Learning to Compress a Billion Bytes of Wikipedia -- eleven concepts (1.2.447-1.2.457), no revision, cluster AN founded (compression: prediction priced in bytes), taken in as a paper posted by Will outside the test's sample (the Will-posted stratum closed at Paper 029), posted in the MOAT chat",
    "1.1.1/1.1.1/49.1.6": "Paper 031 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/50.1.1": "Paper 032 delta: an untitled remark claiming a proof of the Riemann Hypothesis -- six concepts (1.2.458-1.2.463), no revision, cluster AO founded (the Riemann country), taken in as a piece posted by Will outside the test's sample (the Will-posted stratum closed at Paper 029), posted in the MOAT chat",
    "1.1.1/1.1.1/50.1.6": "Paper 032 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/51.1.1": "Paper 033 delta: The Music of the Primes (Alessandro Maria Masullo) -- six concepts (1.2.464-1.2.469), no revision of held concepts, cluster AO extended (the Riemann country), the registry's first False filings (1.2.465, 1.2.468, both refuted, kind naive), taken in as a piece posted by Will outside the test's sample (the Will-posted stratum closed at Paper 029), posted in the MOAT chat",
    "1.1.1/1.1.1/51.1.6": "Paper 033 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/52.1.1": "Paper 034 delta: CPU-ARC (Belcak, Heinrich, Muralidharan, Diao, Molchanov) -- eleven concepts (1.2.470-1.2.480), no revision of held concepts, cluster AP founded (reasoning kept as code), one concept by receipt (1.2.480, the price shape recomputed from the paper's printed costs), taken in as a piece posted by Will outside the test's sample (the Will-posted stratum closed at Paper 029), posted in the MOAT chat",
    "1.1.1/1.1.1/52.1.6": "Paper 034 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/53.1.1": "Paper 035 delta: Gumbel fluctuations of the maximum of the Airy_1 process (Chen & Pu) -- fourteen concepts (1.2.481-1.2.494), no revision of held concepts, cluster AQ founded (extremes of a dependent process), no concept by receipt (the Lemma 5.1 cancellations verified by reading, not recomputed), Restructure Pass #23 inside the taking-in, taken in as a paper of the test's sample (slot 11 of 12, far stratum 2 of 3), its seal committed blind in the quest log",
    "1.1.1/1.1.1/53.1.6": "Paper 035 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/54.1.1": "Paper 036 delta: Casselman's comparison conjecture proved (Xiao & Yu) -- fourteen concepts (1.2.495-1.2.508), no revision of held concepts, cluster AR founded (representation theory of real reductive groups), no concept by receipt, taken in as a paper of the test's sample (slot 12 of 12, far stratum 3 of 3, closing the sample), its seal committed blind in the quest log",
    "1.1.1/1.1.1/54.1.6": "Paper 036 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/55.1.1": "Paper 037 delta: SciNet, the anatomy of science (Alamos & Althoff) -- fourteen concepts (1.2.509-1.2.522), no revision of held concepts, cluster AS founded (the anatomy of research work), one claim by receipt (the house verification of the release's headline arithmetic at 55.1.3), a Will-posted taking-in outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/55.1.3": "Paper 037 house verification: the release's headline arithmetic checked against its own data files by Emise's counts of 2026-11-24 (7,262 tasks; 30/134/321/6,777 by level; 6 domains, 34 fields, 318 subfields; 140 work activities; 26,803 ratings; 90,583 substeps streamed and counted; 43,458 researcher rows)",
    "1.1.1/1.1.1/55.1.6": "Paper 037 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/56.1.1": "Paper 038 delta: Decoding Looped Transformers Better for (Almost) Free (Liu, Zheng, Chen, Dilip, Bai, Jiao, Wang & Zhang) -- fourteen concepts (1.2.523-1.2.536), no revision of held concepts, cluster AT founded (the trajectory as its own reference: contrastive decoding along the recurrence), one claim by receipt (the house check of the paper's internal arithmetic at 56.1.3), a Will-posted taking-in outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/56.1.3": "Paper 038 house check: the paper's printed arithmetic recomputed from its printed tables by Emise on 2026-11-24 (every delta and mean delta of Tables 1(a), 1(b), 3(b) and A6 exact at printed precision; Table A7's seven FLOP multipliers exact from their head and coda shares; Table A9's six half-depth fractions and removed shares consistent at printed precision, removed shares 22.5% to 48.2%; Appendix C.1's improvement counts 6 of 10 and 9 of 10 as stated; one tension: Table A5's caption overstates its Looped-Qwen3 MMLU-Pro cell by one displayed unit)",
    "1.1.1/1.1.1/56.1.6": "Paper 038 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/57.1.1": "Paper 039 delta: Thinking by Subtraction: Confidence-Driven Contrastive Decoding for LLM Reasoning (Tang, Gao, Zhao, Ma, Jin, Yang & Zou) -- ten concepts (1.2.537-1.2.546), no revision of held concepts, cluster AT extended (the reference made, by damaging the context; the contrast gated, by confidence), one foundation (the quantile threshold, 1.3.368), one claim by receipt (the house check of the paper's internal arithmetic at 57.1.3), the first network taking-in (reference traversal from Chapter 56's bibliography, queue rank 5), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/57.1.3": "Paper 039 house check: the paper's printed arithmetic recomputed from its printed tables by Emise on 2026-11-24 (Table 1's twelve CCD-over-Base gains all positive, +1.66 to +5.00; CCD against MTI eight wins, one tie, three losses; Table 2's two printed deltas exact, +2.92 and +2.49; Table 3 eleven of twelve cells strictly above Base and none below; Section 3.4's printed means consistent as differences, the correct/incorrect separation widening by 0.64; two tensions: Section 3.2.1's 'approximately 3-5%' runs looser than the 14B row's gains, and Section 3.3's 'all configurations outperform' carries one exact tie)",
    "1.1.1/1.1.1/57.1.6": "Paper 039 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/58.1.1": "Paper 040 delta: Training-Free Looped Transformers (Chen, Li, Liang, Lao & Liu) -- fourteen concepts (1.2.547-1.2.560), no revision of held concepts, cluster AT extended (the trajectory manufactured by retrofit and integrated to its trained endpoint), one foundation (an explicit Runge-Kutta method, 1.3.369), one claim by receipt (the house check of the paper's internal arithmetic at 58.1.3), the second network taking-in (reference traversal from Chapter 56's bibliography, queue rank 6), outside the pre-registered sample, no seal; the same pass writes the Chapter 50 addendum at 50.1.7",
    "1.1.1/1.1.1/58.1.3": "Paper 040 house check: the paper's printed arithmetic recomputed from its printed tables by Emise on 2026-11-24 (Table 3 eight of thirteen deltas exact, five off by exactly one displayed unit; Table 4 all eighteen deltas exact; Section 3.5's percentages consistent; Table 9 eleven of fourteen exact, three off by 0.001; Appendix H three of five exact, two off by one unit; Appendix G.2's MBPP delta exact, its MMLU-Pro delta off by one unit; Appendix I's overheads matching at printed precision; the abstract's headlines matching their tables; the two proofs of Appendices B.1 and B.2 read and sound, one cosmetic typo)",
    "1.1.1/1.1.1/58.1.6": "Paper 040 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/59.1.1": "Paper 041 delta: Ephyra -- agentic property-based testing (Keles; Datadog blog, companion paper arXiv:2611.23282) -- fourteen concepts (1.2.561-1.2.574), no revision of held concepts, cluster AU founded (the generator as the optimized artifact), one foundation (property-based testing, 1.3.370), two claims by receipt (the house verification of the work's public record at 59.1.3; the author check at 59.1.6), a Will-posted taking-in, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/59.1.3": "Paper 041 house check: the work's public record verified by Emise on 2026-11-24 (four named upstream reports read entire -- leanprover/lean4 issue 16198, closed the day after filing, its class stated as pattern compilation, not kernel soundness; the SQLite forum thread 9d039d4ca7, confirmed and root-caused by drh the same day, his dating at least February 2014; ocaml/ocaml issue 15185, closed 2026-10-28; PostgreSQL BUG #19758, mechanism and depth-20 measurements as reported; the companion paper's arithmetic recomputed -- open-loop 167, closed-loop 80, appendix decomposition 349 exact, Table 1 dollars off by one in the rounding grain, grand total $330 by both routes; the repository's case-study table counted at 26 systems, its Lean index at 25 bugs (13 fixed, 11 open, 1 reported by others); the blog's totals 535/373/313 not recounted, standing attributed; three named reports not read)",
    "1.1.1/1.1.1/59.1.6": "Paper 041 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/60.1.1": "Paper 042 delta: LoopCoder-v2 -- the parallel loop Transformer's loop count priced loop by loop (Yang et al., arXiv:2606.18023) -- thirteen concepts (1.2.575-1.2.587), no revision of held concepts, cluster AT extended a third time (the trajectory priced: neighbour-shifted states, a frozen first-loop cache, a fixed per-loop offset tax against a collapsing gain), no foundation and no defined word, two claims by receipt (the house recomputation of the paper's printed arithmetic at 60.1.3; the author check at 60.1.6), a network taking-in (rank 7 of the reference frontier), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/60.1.3": "Paper 042 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-24 (Table 2's eighteen row averages under the caption's own rule -- seventeen exact, the R = 4 row's cells averaging 35.7 against the printed 34.3, direction undetermined, nothing resting on it; headline deltas exact; Table 4's five deltas exact and its instruct row agreeing with Table 2 on the shared benchmarks; Section 4.3's single-digit loop-alone gains verified there; Table 3's output-shift and effective-rank maxima at loop 2, its step-size maximum at loop 4 unmarked; Table 6's shares summing to 99.9, the rounding grain; Appendix B's configuration recomputing to about 7.2B parameters against the printed approximately 7B)",
    "1.1.1/1.1.1/60.1.6": "Paper 042 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake",
    "1.1.1/1.1.1/61.1.1": "Paper 043 delta: LOTUS -- the latent trajectory trained into alignment with the gold CoT chain (Fan, Svete & Lee, arXiv:2606.31779) -- twelve concepts (1.2.588-1.2.599), no revision of held concepts, cluster AT extended a fourth time (the trajectory trained: blocks pinned to gold steps and supervised through the model's own head, the chain read back from the post-loop states), no foundation and no defined word, two claims by receipt (the house recomputation of the paper's printed arithmetic at 61.1.3; the author check at 61.1.6), a network taking-in (rank 8 of the reference frontier), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/61.1.3": "Paper 043 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-24 (Table 1's twenty-four out-of-domain averages exact under the caption's own rule; Section 4.2's deltas exact, including the 9.2-point gap at 3B and LOTUS's 1.4/1.1/1.5 distances; Table 2's phase sums exact and its speedups following; Table 4 agreeing with Table 1 on shared cells; Tables 7-8's Kc products exact, Table 8's deltas at the rounding grain; Table 10's ordering holding in all four rows; Table 13's shared rows identical to Table 1's; Table 14's SVAMP lead and GSM-Hard gap as stated; Appendix D's prefix 78 exact; the one failure Table 3's printed 6.9x against the ratio of its printed latencies, 6.84, a caveat at 61.1.4)",
    "1.1.1/1.1.1/61.1.6": "Paper 043 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; Will's archive holds two of his tweets addressed to the senior author, phext named to him in 2025 -- exposure documented, uptake none",
    "1.1.1/1.1.1/62.1.1": "Paper 044 delta: Latent Thinking Optimization -- the latent trajectory mined for a verdict on itself and selection by the verdict (Du, Dong & Ning, arXiv:2509.26314) -- eleven concepts (1.2.600-1.2.610), no revision of held concepts, cluster AT extended a fifth time (the trajectory as its own judge: a probe trained on the model's own trajectories prices a thought's correctness, and the sampling distribution is tilted by the price, the tilt closed-form, its sampler exact, its error bounded), one foundation (the Kullback-Leibler divergence, 1.3.371), two claims by receipt (the house recomputation of the paper's printed arithmetic at 62.1.3; the author check at 62.1.6), Restructuring Pass #27 fired (the 600-concept line crossed), a network taking-in (rank 9 of the reference frontier), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/62.1.3": "Paper 044 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-24 (Table 1's best cells and strongest baselines in all five columns; Table 2's best in all twenty cells; the 103 percent headline exact at +103.2; Appendix G.4's splits summing and its bounds recomputing, at 24 steps from the section's own split; Appendix A5's speedups 80x to 566x; Appendix A3's ordering as printed; the three theorems read and consistent; the two failures one-unit internal inconsistencies -- G.4's worked formula addend 85 against its split's 86, and MBPP at 374 training problems in F.1 against 373 in F.2 -- caveats at 62.1.4)",
    "1.1.1/1.1.1/62.1.6": "Paper 044 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the archive holds no trace of any of the three authors",
    "1.1.1/1.1.1/63.1.1": "Paper 045 delta: LaDiR -- reasoning as generation in a learned latent space (Kang, Zhang, Kuang, Majamaki, Jaitly, Ma & Qin, arXiv:2510.04573) -- twelve concepts (1.2.611-1.2.622), no revision of held concepts, cluster AV founded (the denoising trajectory: thought blocks formed by iterative denoising in a VAE thought space, held apart from cluster AT's recurrent trajectory and weighed against cluster J under Chapter 62's crossing condition, not crossed), one foundation (flow matching, 1.3.372), two claims by receipt (the house recomputation of the paper's printed arithmetic at 63.1.3; the author check at 63.1.6), Restructuring Pass #28 fired (the 620-concept line crossed), a network taking-in (rank 10 of the reference frontier), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/63.1.3": "Paper 045 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-24 (thirty scripted checks, twenty-five exact: Table 1's averages and the stage-2 cells; Table 2's Section 4.2 margins; Table 4's objective order; Table 3's trace verified to its one model error; the five failures -- the ablation row's printed average against its own cells, the abstract's Countdown headline under the same-backbone reading, the 2% under the points reading, the CD-4 diversity margin at +1.9, and Section 4.4's mutually inconsistent compute totals -- caveats at 63.1.4)",
    "1.1.1/1.1.1/63.1.6": "Paper 045 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the archive holds no trace of any of the seven authors, and the book's only Kang is a different person (Kangwook Lee, Paper 043)",
    "1.1.1/1.1.1/64.1.1": "Paper 046 delta: LT-Tuning -- the latent trajectory's steps constructed from the trajectory itself (Liu, Min & Cheng, arXiv:2602.10229) -- twelve concepts (1.2.623-1.2.634), no revision of held concepts, cluster AT extended (its seventh paper: the previous state fused with the model's own predictive distribution against the distribution mismatch and feature collapse, held apart from cluster AV's denoising trajectory and weighed against cluster J under Chapter 62's crossing condition, not crossed), no foundation, two claims by receipt (the house recomputation of the paper's printed arithmetic at 64.1.3; the author check at 64.1.6), a network taking-in (rank 11 of the reference frontier; the citing paper's lead author is this paper's lead author), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/64.1.3": "Paper 046 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-24 (one hundred and one scripted checks, ninety-five exact: Table 1's averages in sixteen of eighteen rows and all ten gain annotations; Section 5.3's scale claims and the adapter's MultiArith gain; Table 2's averages and all eight ablation drops; Table 6's layer rows; Appendix F's thirty-four trace annotations, thirty-three exact; the six failures -- Table 1's 3B Soft-Thinking average 44.5 against its cells' mean of 46.1, its 8B SoftCoT average 46.1 against 49.4, Section 5.3's SemCoT figures 73.5 and 6.6 against Table 1's 52.5 and 32.7, its 'nearly double' at a factor of 1.66, and the baseline's own Appendix F annotation evaluating to 21.8 against its printed 2 -- caveats at 64.1.4)",
    "1.1.1/1.1.1/64.1.6": "Paper 046 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the archive holds no trace of any of the three authors or the work, and Weihao Liu stands in the book already as Paper 038's lead author — this is his second filing",
    "1.1.1/1.1.1/65.1.1": "Paper 047 delta: RLTT -- outcome reward distributed across the whole latent thought trajectory (Williams & Tureci, arXiv:2602.10520) -- twelve concepts (1.2.635-1.2.646), no revision of held concepts, cluster AT extended (its eighth paper; the trajectory trained by reward, its second training-time member after Paper 043 and its first reinforcement-learning one), no foundation, no word coined, the J crossing condition of 62.2.2 weighed at 65.2.2 and not crossed (the reward inspects the emitted answer, never a latent state; the trajectory is credited as one object), Restructuring Pass #29 fired (the 640-concept line crossed), two claims by receipt (the house recomputation of the paper's printed arithmetic at 65.1.3; the author check at 65.1.6), a network taking-in (rank 12 of the reference frontier; the queue record named a third author the v1 byline does not carry -- the filing follows the held text), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/65.1.3": "Paper 047 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-24 (eighty scripted checks, seventy-six exact: Table 2's sixteen row averages and every printed gain; the Table 3, Table 5 and Table 9 identities; Table 10's GSNR directions; Table 1's GRPO row and relative cost; Appendix A.9's exhibited computations; the four failures -- Appendix A.6's two-loop prose delta against its own table, Table 1's RLTT row against its own total, the 10.0% headline against both its bases, and Appendix A.3's variation claim on MBPP -- caveats at 65.1.4)",
    "1.1.1/1.1.1/65.1.6": "Paper 047 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the archive holds no trace of any of the three names or the work; the book's Williamses are two other people, and the queue record's third name is not an author of the version filed",
    "1.1.1/1.1.1/66.1.1": "Paper 048 delta: Huginn -- the recurrent trajectory pretrained into existence at scale (Geiping et al., arXiv:2502.05171) -- twelve concepts (1.2.647-1.2.658), no revision of held concepts, cluster AT extended (its ninth paper; the cluster's substrate, filed last of the nine in the walk's order and first in the field's), no foundation, no word coined, the J crossing condition of 62.2.2 weighed at 66.2.2 and not crossed (the convergence exit reads only the trajectory's own successive states and returns stop-or-continue, not a verdict; the speculative verifier is the same trajectory deepened), no restructuring pass due (658 concepts, short of the 660 line; Paper 057 not reached), two claims by receipt (the house recomputation of the paper's printed arithmetic at 66.1.3; the author check at 66.1.6), a network taking-in (rank 13 of the reference frontier; the queue record carried the identifier alone), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/66.1.3": "Paper 048 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-24 (forty-nine scripted checks, forty-six exact: the architecture's depth, width and parameter identities; the run's AFU, fleet, step and token arithmetic; Table 5's delta column and the Table 1/Table 4 cross-identities; the 4.96 ratio under the '5 times' claim; Section 5.2's comparisons; the EMA direction; Table 6's roundings; the three failures -- the learning rate printed three ways, the appendix's exaFLOP unit, and Section 6.1's 'standard' score against its own table -- caveats at 66.1.4)",
    "1.1.1/1.1.1/66.1.6": "Paper 048 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the archive holds no trace of any of the nine authors or the work; Geiping stands in the book as a cited name only, and the book's Jain is Saksham Jain, a different person",
    "1.1.1/1.1.1/67.1.1": "Paper 049 delta: the latent-CoT survey -- the field surveyed whole (Chen et al., arXiv:2505.16782) -- twelve concepts (1.2.659-1.2.670), no revision of held concepts, cluster AW founded (its first paper; the walk's first survey, filed after most of the territory it maps), no foundation, one word coined (de-linguistified, 1.3.373), the J crossing condition of 62.2.2 weighed at 67.2.2 and not crossed (the survey has no mechanism; its analysis wing's verdict-readers sort on the condition's two sides, and its evaluation gap states the condition's want at field scale), Restructuring Pass #30 fired in-pass (670 canonical concepts, across the 660 line set at Pass #29; next due Paper 057 or 680), two claims by receipt (the house recomputation of the survey's printed structure at 67.1.3; the author check at 67.1.6), a network taking-in (rank 14 of the reference frontier; the queue record carried identifier, title and full byline, and the held text agrees exactly), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/67.1.3": "Paper 049 house check: the survey's printed structure recomputed by Emise on 2026-11-24 (thirty-six scripted checks, all exact as recomputed: the four perspectives, the two token types, the two generation kinds, the two mechanism forms, the three analysis subsections, the two challenge triads, the five future directions, the threefold contributions; the 98-entry bibliography; five cross-identities against the book's held texts exact; no cited work postdating the v1 month; the script's three first-run failures were its own expectations, corrected against the held text before filing)",
    "1.1.1/1.1.1/67.1.6": "Paper 049 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the archive holds no trace of any of the ten authors, the work, or its repository; the book's Wei Zhang is Paper 042's, a different person, and its Shen is Zhenyi Shen, both recorded apart",
    "1.1.1/1.1.1/68.1.1": "Paper 050 delta: Looped Transformers for Length Generalization (Fan, Du, Ramchandran & Lee, arXiv:2409.15647) -- twelve concepts (1.2.671-1.2.682), no revision of held concepts, cluster AT extended (its tenth paper; the Fan-Lee line's ancestor, filed after its descendant LOTUS, Chapter 61), one foundation laid (RASP-L, 1.3.374), no word coined, the J crossing condition of 62.2.2 weighed at 68.2.2 and not crossed (the oracle rule reads the task's step law, known before the run, and returns a count; the maximum-confidence rule reads the run's own outputs; no reference distinct from the thing judged is consulted for a verdict), Restructuring Pass #31 fired in-pass (682 canonical concepts, across the 680 line set at Pass #30; next due Paper 057 or 700), two claims by receipt (the house recomputation of the paper's printed arithmetic at 68.1.3; the author check at 68.1.6), a network taking-in (rank 15 of the reference frontier; the queue record carried title and byline only, no identifier, and the held text's byline agrees exactly), outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/68.1.3": "Paper 050 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-24 (forty-seven scripted checks, forty-four exact: the three step laws, the six worked examples, Tables 1 and 2 whole, the complexity statements, the reference sequence, the listings, the figure test lengths, the training and evaluation arithmetic; three tensions carried as caveats at 68.1.4 -- the Multiplication example's printed length against its stated convention, Addition's step count between Section 6.1.1 and Proposition 3.4, a missing unit in Table 1; the script's first-run failures were its own expectations, corrected against the held text before filing)",
    "1.1.1/1.1.1/68.1.6": "Paper 050 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the archive holds two of Will's own tweets addressing the senior author (2024-09-27; 2025-04-25, phext named to him) -- exposure documented, uptake none; the book's Dus are Yaxin Du (Paper 042) and Hanwen Du (Paper 044), different people, recorded apart",
    "1.1.1/1.1.1/69.1.1": "Paper 051 delta: Defining the mathematical family tree with a minimal programming language (Tegmark) -- fourteen concepts (1.2.683-1.2.696), no revision of held concepts, cluster AX founded (its first paper: mathematics as strings that run), no foundation laid, one word coined (first strings, 1.3.375), the filing made at first strings under Will's direction of 2026-11-24 -- the string corpus filed, the legible tree carried as one concept (1.2.696) -- no restructuring pass falls due (696 canonical concepts stands short of the 700 line set at Pass #31; next due Paper 057 or 700), two claims by receipt (the executed corpus and counted atlas at 69.1.3; the author check at 69.1.6), a Will-posted taking-in outside the pre-registered sample and the network queue, no seal",
    "1.1.1/1.1.1/69.1.3": "Paper 051 house check: the work's string corpus executed and counted by Emise on 2026-11-24 (sixty-nine scripted checks, sixty-nine exact: the paper's two worked traces; Table 3's ladder entire through mlisp.py; Figure 3's raw strings by construction; the integer and congruence tableaus of Section 2.3 through their helper strings; Figure 5's isomorphism pair executed both ways; the packed seven-symbol ladder in mlisp7.py; mlisp.c compiled by the house and agreeing with mlisp.py on five computations; the seventeen Table 3 bodies agreeing character for character with the implementation's Table 1; the corpus counted from the work's own data files -- 88 structures exactly, 65 theories under the paper's own classification; the script's first-run failures were its own expectations, corrected against the held text before filing)",
    "1.1.1/1.1.1/69.1.6": "Paper 051 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the surname's one occurrence in Will's Twitter archive is a label inside another account's liked list of level-scales -- not contact, not uptake; the author is new to the book",
    "1.1.1/1.1.1/70.1.1": "Paper 052 delta: AIME 2025 (OpenCompass) -- a benchmark artifact, not a paper: the AIME of February 2025 transcribed as data, thirty problems in two sittings -- twelve concepts (1.2.697-1.2.708), no revision of held concepts, no foundation laid, no word coined, cluster AY founded (its first paper: the answer key, the measure as a fixed table), cluster J weighed from the reference's side and held un-crossed (the key is the stored table the crossing condition names, but the condition governs mechanisms and this work contains none; Q242 keeps the seam open), Restructuring Pass #32 falling due in this taking-in (708 canonical concepts crossing the 700 line set at Pass #31; five merges weighed and held apart, no splits, none retired; next due Paper 057 or 720), two claims by receipt (the re-derived key at 70.1.3; the author check at 70.1.6), queue rank 16 of the reference frontier, leg 13 of the network walk, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/70.1.3": "Paper 052 house check: the artifact's key re-derived from its problem statements by Emise on 2026-11-24 (twenty-nine scripted checks, twenty-nine exact: the artifact's structure -- fifteen rows per sitting, row keys exactly question and answer, thirty distinct questions, twenty-nine bare-integer answers in [0, 999], the repo inventory and the card's configs and MIT licence; Chapter 57's case-study answer 821 found standing in the key; twenty-two of the thirty answers recomputed from their problem statements -- twelve of sitting I, ten of sitting II; the script's first run failed four checks, every failure its own misstated expectation, corrected against the problem statements before filing)",
    "1.1.1/1.1.1/70.1.6": "Paper 052 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; 'OpenCompass' occurs nowhere in the built tracker before this chapter and not at all in Will's Twitter archive; the web's one Bickford in the organization's company is Freddie Bickford Smith, a different person, kept apart; the company is new to the book, entered as its fourth",
    "1.1.1/1.1.1/71.1.1": "Paper 053 delta: Qwen3 Technical Report (Qwen Team) -- the flagship family report: six dense and two MoE models, some thirty-six trillion tokens of pre-training in three stages, a four-stage post-training pipeline for the flagships and strong-to-weak distillation for the small models -- thirteen concepts (1.2.709-1.2.721), no revision of held concepts, no foundation laid, no word coined, cluster AZ founded (its first paper: the family report, the substrate describing itself), cluster J CROSSED for the first time in the walk (the report's general RL consults a second model handed a reference answer, the verdict consumed as reward inside the loop; the reference-answer judge, 1.2.716, is J's first resident mechanism; the crossing filed by the mechanism's own chapter, Chapter 70's placement unchanged), Restructuring Pass #33 falling due in this taking-in (721 canonical concepts crossing the 720 line set at Pass #32; five merges weighed and held apart, no splits, none retired; next due Paper 057 or 740), two claims by receipt (the recomputed arithmetic at 71.1.3; the author check at 71.1.6), queue rank 17 of the reference frontier, leg 14 of the network walk, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/71.1.3": "Paper 053 house check: the report's printed arithmetic recomputed from the held text by Emise on 2026-11-24 (twenty-five scripted checks, twenty-five exact as recomputed: every prose win-count claim counted from its table -- 14 and 15 of 15 in Table 3, 10 of 15 in Table 4, 15 of 15 three times in Table 5, 17, 18 and 17 of 23 in Tables 11-13; the RULER averages on sixteen rows; Table 22's delta annotations, twenty-nine of thirty exact; 252 per-language averages, 243 exact and nine at the 0.1 rounding grain; Table 10's and Table 36's language counts and totals; the printed ratios; Table 21's pass@64 directions; the script's first run passed thirteen of twenty-three, every failure its own or a verified tension of the report's, corrected against the held text before filing)",
    "1.1.1/1.1.1/71.1.6": "Paper 053 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; 'Qwen Team' occurs nowhere in the built tracker as an author before this chapter, the family's models standing throughout as substrates; Will's Twitter archive holds the models in his own hand (his benchmarks run them) and no member of the team; the company is new to the book as an author, entered as its fifth",
    "1.1.1/1.1.1/72.1.1": "Paper 054 delta: ALW (Zhou, Zhou, Zhang, Li & Zhang) -- adaptive layer-wise contrastive decoding: the final layer's readout contrasted with an early layer's through the shared output head, the contrasted layer chosen per input by a lightweight predictor over labels a gold-scored search supplied -- eleven concepts (1.2.722-1.2.732), no revision of held concepts, no foundation laid, no word coined, cluster AT extended (its eleventh paper: the trajectory as its own reference, along depth in a single forward pass rather than along a recurrence), cluster J weighed and not joined (the contrast's reference is the judged network's own shallow readout, inside the judged object; the gold answers the quantification strategy consults are spent at labelling time, not inside the judged computation; 1.2.716 remains J's only resident mechanism), no restructuring pass due (732 canonical concepts, short of the 740 line set at Pass #33; next due Paper 057 or 740), two claims by receipt (the recomputed arithmetic at 72.1.3; the author check at 72.1.6), queue rank 18 of the reference frontier, leg 15 of the network walk and its first pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/72.1.3": "Paper 054 house check: the paper's printed arithmetic recomputed from the held text by Emise on 2026-11-24, by declaration through the house pre-processor (forty checks, thirty-eight pass, two at the rounding grain, none failing: Table 1's eighteen row averages; the headline gains 48%, 28% and 9% and the exact 5.2-point BBH rise; the latency ratios 1.068, 1.096 and 1.369 from Figure 4's milliseconds; Table 9's error sums; fifteen ablation deltas across Tables 3, 6 and 8; Table 4's 96% transfer ratio; Appendix K's two prose averages; the small counts)",
    "1.1.1/1.1.1/72.1.6": "Paper 054 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the five names occur nowhere in the built tracker before this chapter and not at all in Will's Twitter archive, the string 'ALW' never standing there on its own; the five authors are new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/73.1.1": "Paper 055 delta: Ouro (Zhu et al.) -- a family of looped language models pre-trained on 7.7T tokens: a shared layer stack looped to four steps, depth allocated by learned exit gates under a uniform prior and spent by a CDF threshold, the family's two sizes grown from one trunk by layer-stack upcycling -- thirteen concepts (1.2.733-1.2.745), no revision of held concepts, no foundation laid, no word coined, cluster AT extended (its twelfth paper: the trajectory as its own reference, pre-trained at scale and administered), cluster J weighed and not joined (the gates read the judged trajectory and its own losses; the draft verifier is the same trajectory deepened; the external-reward RLVR attempt was abandoned unshipped; 1.2.716 remains J's only resident mechanism), Restructuring Pass #34 logged in-pass (745 canonical concepts, crossing the 740 line set at Pass #33; five merges weighed, five held apart; next due Paper 057 or 760), two claims by receipt (the recomputed arithmetic at 73.1.3; the author check at 73.1.6), queue rank 19 of the reference frontier, leg 16 of the network walk and its second pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/73.1.3": "Paper 055 house check: the paper's printed arithmetic recomputed from the held text by Emise on 2026-11-24, by declaration through the house pre-processor (fifty-seven checks, fifty-seven exact, none at tension, none failing: the stage-token sums; the mixture tables; the ponder weights; the multi-hop count; Table 15's quoted improvements; the Capo count)",
    "1.1.1/1.1.1/73.1.6": "Paper 055 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; thirty-two of the thirty-three names occur nowhere in the built tracker before this chapter, the thirty-third standing there only as Paper 042's author and kept apart; in Will's Twitter archive the names are absent and 'Ouro' stands only inside 'Ouroboros'; the thirty-three authors are new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/74.1.1": "Paper 056 delta: DoLa (Chuang, Xie, Luo, Kim, Glass & He) -- decoding by contrasting the final layer's logits against a premature layer's, the premature layer chosen per token by Jensen-Shannon divergence within a bucket fixed per task by validation, gated by the plausibility set inherited from contrastive decoding and taxed by a repetition penalty -- eleven concepts (1.2.746-1.2.756), no revision of held concepts, no foundation laid, no word coined, cluster AT extended (its thirteenth paper: the contrast comes home -- two models, then two depths of one model, then one depth against itself), cluster J weighed and not joined (the references are the judged model's own earlier layers; the bucket's gold labels are spent before the judged run, under Chapter 72's precedent; 1.2.716 remains J's only resident mechanism), the ancestor filed third in its own line (ALW, its descendant, at Chapter 72 one leg earlier; LoopCD's line citing DoLa from Chapter 56), two claims by receipt (the recomputed arithmetic at 74.1.3; the author check at 74.1.6), queue rank 20 of the reference frontier, leg 17 of the network walk and its third pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/74.1.3": "Paper 056 house check: the paper's printed arithmetic recomputed from the held text by Emise on 2026-11-24, by declaration through the house pre-processor (forty-four checks, forty-four exact, none at tension, none failing: the latency factors; the TruthfulQA, StrategyQA, GSM8K and FACTOR deltas; the exception cells; the bucket arithmetic; the MPT-7B transfer; the cross-table restatement counts), the reference count and the Appendix C win-counts standing as named hand fallbacks",
    "1.1.1/1.1.1/74.1.6": "Paper 056 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; none of the six names occurs in the built tracker before this chapter, the surname standing there only for Chuang Tzu and the method's name only as this book's own citations of the work; in Will's Twitter archive the names and 'DoLa' are absent; the six authors are new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/75.1.1": "Paper 057 delta: OlympiadBench (He, Luo, Bai, Hu, Thai, Shen, Hu, Han, Huang, Zhang, Liu, Qi, Liu & Sun) -- a benchmark artifact of 8,476 olympiad-level problems in mathematics and physics, English and Chinese, every problem carrying its expert solution, graded by a shipped automatic scoring pipeline over a five-type answer contract -- twelve concepts (1.2.757-1.2.768), no revision of held concepts, no foundation laid, no word coined, cluster AY extended (its second paper: the answer key grown to a table with solutions, annotations and its own grader), cluster J weighed and not joined (the pipeline's verdicts are spent at grading, after the judged computation ends; 1.2.716 remains J's only resident mechanism), Restructuring Pass #35 falling due in this taking-in (768 canonical concepts crossing the 760 line set at Pass #34; five merges weighed and held apart, no splits, none retired; next due Paper 060 or 780), two claims by receipt (the recomputed artifact census and averages at 75.1.3; the author check at 75.1.6), queue rank 21 of the reference frontier, leg 18 of the network walk and its fourth pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/75.1.3": "Paper 057 house check: the paper's printed arithmetic recomputed from the held text and the held dataset by Emise on 2026-11-25, by declaration through the house pre-processor (one hundred thirty-seven checks, one hundred thirty-seven exact, none at tension, none failing: the artifact census against Table 2 and Table 9; the answer-type census; the micro-average recomputations of Table 4's headline rows; the caveat arithmetic of Tables 5 and 8 and the five-times claim), the parquet census and the reference count standing as named hand fallbacks",
    "1.1.1/1.1.1/75.1.6": "Paper 057 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; none of the fourteen names occurs in the built tracker before this chapter, their surnames standing there only for other people; in Will's Twitter archive the names and 'OlympiadBench' are absent; the fourteen authors are new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/76.1.1": "Paper 058 delta: AIME 2024 (HuggingFaceH4) -- a benchmark artifact: the 2024 American Invitational Mathematics Examination, sittings I and II, thirty problems in one file, derived as the 2024 slice of AI-MO's ninety-problem validation set, every row carrying its worked solution, its Art of Problem Solving source url and its parent-set identifier, its key zero-padded to the contract's width -- seven concepts (1.2.769-1.2.775), no revision of held concepts, no foundation laid, no word coined, cluster AY extended (its third paper: the country's first year pair -- the same competition as Chapter 70, one year earlier, from a different publisher), cluster J weighed and not joined (the artifact contains no mechanism; its key is consulted at grading, after the judged computation ends; 1.2.716 remains J's only resident mechanism), no restructuring pass falling due (next at Paper 060 or 780 canonical concepts), two claims by receipt (the key re-derived entire at 76.1.3 -- thirty answers of thirty, the first key in the book audited whole; the author check at 76.1.6), queue rank 22 of the reference frontier, leg 19 of the network walk and its fifth pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/76.1.3": "Paper 058 house check: the artifact's structure verified and all thirty of the key's entries re-derived from their problem statements by Emise on 2026-11-25, by kept script (forty-one checks, forty-one exact -- exact algebra and whole enumeration for twenty-seven derivations, field-exact enumeration in Q(sqrt2, sqrt3) for the dodecagon rectangles, a cross-checked root count for the sawtooth intersections, a numeric solve for the hexagon), and the year pair's census arithmetic by declaration through the house pre-processor (fifteen declarations, fifteen pass), the two configurations fixed by the artifact's own solutions named at 76.1.4",
    "1.1.1/1.1.1/76.1.6": "Paper 058 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the team's name occurs nowhere in the built tracker before this chapter and neither the team nor the set occurs in Will's Twitter archive; the author is new to the book, entered fresh at 1.5.6 as a company, the sixth in the book",
    "1.1.1/1.1.1/77.1.1": "Paper 059 delta: autoguidance (Karras, Aittala, Kynkäänniemi, Lehtinen, Aila & Laine) -- a diffusion sampler guided by a degraded twin of the main model: same task, conditioning and data, reduced capacity and/or training, the pair's difference amplified and spent at every step of the denoising trajectory -- eight concepts (1.2.776-1.2.783), no revision of held concepts, no foundation laid, no word coined, cluster AV extended (its second paper, and its first from outside latent reasoning: the trajectory steered, where the founding member's formed unsteered), cluster J weighed on the steering/verdict distinction and not joined (the twin renders no verdict -- the difference is a vector field, not a score; it cannot be thresholded, ranks nothing, accepts and rejects nothing; 1.2.716 remains J's only resident mechanism), Restructuring Pass #36 run in-pass (783 concepts crossing the 780 line; five merges weighed, all held apart), two claims by receipt (the printed arithmetic recomputed entire at 77.1.3 -- twenty-seven declarations, twenty-seven exact; the author check at 77.1.6), queue rank 23 of the reference frontier, leg 20 of the network walk and its seventh pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/77.1.3": "Paper 059 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-25 by declaration through the house pre-processor (twenty-seven declarations, twenty-seven pass -- Table 1's deltas, ablation costs and records on both ImageNet resolutions and the unconditional line; the synthetic-degradation recovery of Section 4; the toy census of Appendix C; Algorithm 1's T/16 snapshot ratio; Appendix B.1's energy bookkeeping closing exactly on 60-150 MWh; the +11% cost recomputed), the scores themselves named at 77.1.4 as search optima and not rerunnable from this desk",
    "1.1.1/1.1.1/77.1.6": "Paper 059 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; no surname of the six occurs in the built tracker before this chapter; the archive holds one exposure -- Will's 2017 tweet linking Jaakko Lehtinen's demo post -- recorded as exposure, not contact; all six authors are new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/78.1.1": "Paper 060 delta: the learned learning algorithm (Yang, Lee, Nowak & Papailiopoulos) -- one transformer block looped on its own output under input injection, trained on a truncated window of its iterates until the loop is an iterative solver and its fixed point is the prompt's fit -- seven concepts (1.2.784-1.2.790), one foundation laid (1.3.376, fixed-point iteration), one held concept revised (1.2.680, input injection, grounded in this its source paper), no word coined, cluster AT extended (its fourteenth paper, and its ancestor: the 2023 construction the modern looped line descends from, filed after its descendants), cluster J weighed and not joined (the loop consults no reference for a verdict; its read-out is the iterate itself; 1.2.716 remains J's only resident mechanism), Restructuring Pass #37 run in-pass (Paper 060 was its own trigger; five merges weighed, all held apart, including the re-weighing of 1.2.680 into 1.2.594), two claims by receipt (the printed arithmetic recomputed at 78.1.3 -- ten declarations, ten exact; the author check at 78.1.6), queue rank 24 of the reference frontier, leg 21 of the network walk and its eighth pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/78.1.3": "Paper 060 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-25 by declaration through the house pre-processor (ten declarations, ten pass -- the parameter ratio exactly 12 and the looped share 0.0833; Appendix B's parameter censuses 31 and 2,100; Section 5.4's solver-error relations 2.78 and 4.64), the results themselves named at 78.1.4 as figure-carried and not rerunnable from this desk, and the bibliography and OpenML counts recorded as hand work",
    "1.1.1/1.1.1/78.1.6": "Paper 060 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; three authors new to the book, entered fresh at 1.5.6; the fourth, Kangwook Lee, a returning author (Papers 043 and 050) whose documented contact -- Will's two tweets, the second naming phext -- stands as recorded since Paper 043, with no uptake",
    "1.1.1/1.1.1/79.1.1": "Paper 061 delta: context-aware decoding (Shi, Han, Lewis, Tsvetkov, Zettlemoyer & Yih) -- one model run twice per token, with its context and without it, the logit streams combined (1 + alpha) against alpha so the context's pointwise mutual information with the token is amplified and the prior, modelled as the withheld-context distribution, is taxed -- nine concepts (1.2.791-1.2.799), one foundation laid (1.3.377, pointwise mutual information), no held concept revised, no word coined, cluster AT extended (its fifteenth paper; the contrast line named a sub-country within it -- five chapter filings over six shapes of reference), cluster J weighed and not joined (the reference is the judged object itself under a withheld input, and the contrast steers rather than rendering a verdict; 1.2.716 remains J's only resident mechanism), no restructuring due (next trigger Paper 065 or 820 concepts), two claims by receipt (the printed arithmetic recomputed at 79.1.3 -- fourteen declarations, fourteen exact; the author check at 79.1.6), queue rank 25 of the reference frontier, leg 22 of the network walk and its ninth pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/79.1.3": "Paper 061 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-25 by declaration through the house pre-processor (fourteen declarations, fourteen pass -- the factKB ratio 1.1432 exact against the abstract's 14.3%; the conflict ratios 1.5445 and 2.2857 exact against the printed 54.4% and 128%; the '2.9x' referents recomputed at 3.9271 and 1.9612; the independence coefficient identity exact), the results themselves named at 79.1.4 as not rerunnable from this desk, the two failing prose percentages and the unreferented multiplier carried as caveats there, and the win censuses and bibliography count recorded as hand work",
    "1.1.1/1.1.1/79.1.6": "Paper 061 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; all six authors new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/80.1.1": "Paper 062 delta: classifier-free guidance for language models (Sanchez, Fan, Spangher, Levi, Ammanamanchi & Biderman) -- one model under two conditionings, the prompt and its absence or a chosen counter-prompt, the logit streams combined as reference + gamma x (conditional - reference) so what the conditioning adds is amplified and the unconditioned say taxed -- eight concepts (1.2.800-1.2.807), one foundation laid (1.3.378, Bayes' rule), no held concept revised, no word coined, cluster AT extended through the contrast line (its sixteenth paper; the line's seventh shape of reference and its ancestor-device), AV kinship recorded at 80.2.2, cluster J weighed and not joined (the reference is the judged object itself under a lesser conditioning, and the combination steers rather than rendering a verdict; 1.2.716 remains J's only resident mechanism), no restructuring due (next trigger Paper 065 or 820 concepts), two claims by receipt (the printed arithmetic recomputed at 80.1.3 -- eighteen declarations, eighteen pass; the author check at 80.1.6), queue rank 26 of the reference frontier, leg 23 of the network walk and its tenth pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/80.1.3": "Paper 062 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-25 by declaration through the house pre-processor (eighteen declarations, eighteen pass -- Section 4's covariance split exact against its table, five indistinguishable and four significant split two and two; the LAMBADA ratio 1.1046; Table 13's improvement column exact at 137%, 189%, 189%, 123%; the confusion accuracies 73 and 86 exact at the two lower strengths), the results themselves named at 80.1.4 as not rerunnable from this desk, the duplicated code column, the incomplete exception list, the short-summing matrices and the assistant study's census carried as caveats there, and the win census, bibliography count, table identity and prompt lists recorded as hand work",
    "1.1.1/1.1.1/80.1.6": "Paper 062 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; all six authors new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/81.1.1": "Paper 063 delta: contrastive decoding for reasoning (O'Brien & Lewis) -- Li et al.'s expert-amateur contrast carried from open-ended generation to chain-of-thought reasoning, in a logit-space reformulation ((1 + beta) x expert - beta x amateur on the alpha-masked set) whose probabilistic form is the expert's distribution perturbed by its ratio against the amateur -- nine concepts (1.2.808-1.2.816), no foundation laid, no held concept revised, no word coined, cluster AT extended through the contrast line (its seventeenth paper; the founding shape, two models, in its second filing, no new shape of reference), cluster J weighed and not joined (the generation mode steers; the ranking mode reads the signal out as a score but its evidence never leaves the model pair, where 1.2.716's judge consults a reference answer; 1.2.716 remains J's only resident mechanism), no restructuring due (next trigger Paper 065 or 820 concepts), two claims by receipt (the printed arithmetic recomputed at 81.1.3 -- forty-seven declarations, forty-seven pass; the author check at 81.1.6), queue rank 27 of the reference frontier, leg 24 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/81.1.3": "Paper 063 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-25 by declaration through the house pre-processor (forty-seven declarations, forty-seven pass -- the ranking table's beta = 0 row and the math table's averages exact; the clean deltas, error-census sums, sampled gain, FLOP ratio, FLAN-T5 gain and checkpoint-amateur harm recomputing as printed), the declarations written as two-term chains after this pass's probe found the harness's arith parser positional, the results themselves named at 81.1.1 as not rerunnable from this desk, the six disagreeing summary numbers carried as caveats at 81.1.4, and the full recomputation record and the bibliography's 36 references recorded as hand work",
    "1.1.1/1.1.1/81.1.6": "Paper 063 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; O'Brien new to the book, entered fresh at 1.5.6; Lewis returning from Paper 061, his vector updated not redrawn",
    "1.1.1/1.1.1/82.1.1": "Paper 064 delta: virtual logical depth for scaling laws (Zhu et al.) -- the looped transformer taken as a scaling dimension, its yield split into knowledge capacity (flat under repetition, read by absorbed entropy) and reasoning (rising with effective depth) -- four concepts (1.2.817-1.2.820), no foundation laid, no held concept revised, no word coined, cluster AT extended (its eighteenth paper; the founding object measured, not through the contrast line, no new shape of reference), cluster J weighed and not joined (the work's verdicts are its benchmarks' answer keys, consulted by the experimenters after the runs, inside no computation; 1.2.716 remains J's only resident mechanism), the filing landing exactly on the restructuring trigger of 820 canonical concepts (reached, not crossed; the pass falls due at Paper 065), two claims by receipt (the printed arithmetic recomputed at 82.1.3 -- forty-two declarations, forty-two pass; the author check at 82.1.6), queue rank 28 of the reference frontier, leg 25 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/82.1.3": "Paper 064 house check: the paper's printed arithmetic recomputed by Emise on 2026-11-25 by declaration through the house pre-processor (forty-two declarations, forty-two pass -- Table 3's sums closing to 2,404.68 million tokens, Table 2's five deltas and Table 1's relations exact, the capacity design identities and the LoRA ratio as printed), the declarations written as two-term chains under the standing rule from leg 24, the results themselves named at 82.1.1 as not rerunnable from this desk, the three summary overruns carried as caveats at 82.1.4, and the full recomputation record and the bibliography's 50 references recorded as hand work",
    "1.1.1/1.1.1/82.1.6": "Paper 064 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; all nine authors new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/83.1.1": "Paper 065 delta: the evaluation harness (Gao et al.) -- the Language Model Evaluation Harness filed in itself: the benchmark as a configuration, the model as three requests, the seeded few-shot draw, the length-normalized choice, the decontamination pass, the bootstrap error bar -- seven concepts (1.2.821-1.2.827), no foundation laid, no held concept revised, no word coined, cluster AY extended (its fourth paper; the examination's apparatus, the grader detached from every table and made general), cluster J weighed and not joined (the harness consults the key at grading, after the judged computation ends, never inside it; 1.2.716 remains J's only resident mechanism), Restructuring Pass #38 falling due in this taking-in (the trigger of 820 canonical concepts reached at Paper 064; five merges weighed and held apart, no splits, none retired; next due Paper 070 or 840), two claims by receipt (the house check against the held deposit at 83.1.3 -- twenty-nine declarations, twenty-nine pass; the author check at 83.1.6), queue rank 29 of the reference frontier, leg 26 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/83.1.3": "Paper 065 house check: the work's claims recomputed by Emise on 2026-11-25 against the held deposit itself (the Zenodo v0.4.0 zip verified by the record's own md5; twenty-nine declarations through the house pre-processor, twenty-nine pass -- the README's size claims against 67 task directories and 1,459 task names, the tree census closing at 2,442 files, the interface's three requests and the acc_norm line in the code held by hash, GSM8K present and AIME, HumanEval, MBPP and OlympiadBench absent among the 1,501 task files), the artifact census recorded as hand work, no model run from this desk",
    "1.1.1/1.1.1/83.1.6": "Paper 065 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; twenty-three authors new to the book, entered fresh at 1.5.6; Stella Biderman returning from Paper 062, her vector updated not redrawn",
    "1.1.1/1.1.1/84.1.1": "Paper 066 delta: rigorous evaluation of code generation (Liu, Xia, Wang & Zhang) -- EvalPlus filed in itself: a model that has read the ground truth writes the seed inputs, type-aware mutation grows them a thousand deep inside an input contract, and a differential oracle grades the candidate against the reference implementation itself -- eight concepts (1.2.828-1.2.835), one foundation laid (1.3.379, set cover), no held concept revised, no word coined, cluster AY extended (its fifth paper; the examination's audit of itself, its base key found defective in eighteen places and the field's rankings reversing under depth), the infrastructure founding deferred at Chapter 83 reweighed and declined again (84.2.2), cluster J weighed and not joined (the oracle consults a reference beyond the judged object and spends verdicts, but only after the judged computation ends; the weighing narrows Q288 to the locus; 1.2.716 remains J's only resident mechanism), no restructuring due (next trigger Paper 070 or 840 concepts), two claims by receipt (the house check against the held artifact at 84.1.3 -- thirty-five declarations, thirty-five pass; the author check at 84.1.6), queue rank 30 of the reference frontier, leg 27 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/84.1.3": "Paper 066 house check: the work's claims recomputed by Emise on 2026-11-25 against the held artifact itself (the HumanEvalPlus dataset in the two states bracketing the version of record; thirty-five declarations through the house pre-processor, thirty-five pass -- Table 2's averages recomputed to the decimal from the artifact, the contract markers counted in all 164 rows against the printed 83, the defect arithmetic 5 + 10 + 3 = 18, the population 18 + 8 = 26, three of Table 3's printed percentages exact and the two commercial ones failing), the artifact census and the Table 3 analysis recorded as hand work, no model run from this desk",
    "1.1.1/1.1.1/84.1.6": "Paper 066 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; all four authors new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/85.1.1": "Paper 067 delta: contrastive decoding, the founding paper (Li, Holtzman, Fried, Liang, Eisner, Hashimoto, Zettlemoyer & Lewis) -- the contrast line's ancestor filed after its descendants: a strong and a weak model of one family, the weak spent as a mirror of the strong's failure modes, the candidates gated by the plausibility constraint and scored by the unweighted log-ratio under beam search -- eight concepts (1.2.836-1.2.843), no foundation laid, one held concept revised (1.2.525, the weighted form imported from a descendant's lineage corrected to the founding unweighted rule under the constraint, dated and sourced at the scroll), no word coined, cluster AT extended through the contrast line (its nineteenth paper; the founding shape's first filing in its own right; the line's eighth chapter filing over seven shapes of reference), cluster J weighed and not joined (the reference a distinct second model and the spending inside the judged computation, but the score a preference among the judged object's own candidates, not a verdict of it; the weighing testifies on Q288 as narrowed at Chapter 84; 1.2.716 remains J's only resident mechanism), THE RESTRUCTURING TRIGGER REACHED (843 canonical concepts cross the 840 line set by Pass #38; the paper filed, the restructure standing for its own briefed pass; next trigger Paper 070), two claims by receipt (the house check at 85.1.3 -- seventeen declarations, seventeen pass, and ten hand checks; the author check at 85.1.6), queue rank 31 of the reference frontier, leg 28 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/85.1.3": "Paper 067 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text and its extracted tables (seventeen declarations through the house pre-processor, seventeen pass -- the four headline ratios recomputed as means of the second table's per-row ratios at the printed precision, the tables' shapes and named cells standing; and ten hand checks -- the diversity identity over fifty-seven rows, the cross-table agreements, appendix C's identity exact, the wage verified as a negative), no model run from this desk, the generation scores attributed",
    "1.1.1/1.1.1/85.1.6": "Paper 067 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; six authors new to the book, entered fresh at 1.5.6; Zettlemoyer and Lewis returning, their vectors updated not redrawn",
    "1.1.1/1.1.1/86.1.1": "Paper 068 delta: classifier-free guidance in its founding diffusion construction (Ho & Salimans) -- one network trained as conditional and unconditional together by conditioning dropout, sampled by combining the two score estimates with the unconditional subtracted -- five concepts (1.2.844-1.2.848), one foundation laid (1.3.380, the score), two held concepts revised (1.2.800, the device restated in its founding construction with the language-model construction as its port and the strength's shifted zero recorded; 1.2.801, the implicit classifier's identity qualified to exact scores under the founding paper's missing-potential warning; both dated and sourced at the scrolls), no word coined, cluster AV extended (its third paper; the founding text of the device its second resident spends), AT kinship recorded at 86.2.2 as the mirror of Chapter 80's filing, cluster J weighed and not joined (the reference is the judged object itself under its null conditioning, and the combination steers the trajectory rather than rendering a verdict -- on the founding paper's own testimony no classifier's verdict at all; the weighing testifies on Q288 as narrowed at Chapters 84 and 85; 1.2.716 remains J's only resident mechanism), no restructuring due (next trigger Paper 075 or 860 concepts), two claims by receipt (the house check at 86.1.3 -- six declarations, six pass, and thirty-six hand checks; the author check at 86.1.6), queue rank 32 of the reference frontier, leg 29 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/86.1.3": "Paper 068 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text and its extracted tables (six declarations through the house pre-processor, six pass -- the two results tables' shapes and named cells standing; and thirty-six hand checks -- Inception score monotone in all six columns, the FID minima located, the appendix captions identical to the cells, the section 3.1 identity exact, the p_uncond frontier dominated entire -- with seven lines the check working as designed against the work's prose: the FID summary sentence failing in all six columns and the ADM-G comparison failing at the speed-fair step count), no model run from this desk, the generation scores attributed",
    "1.1.1/1.1.1/86.1.6": "Paper 068 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; both authors new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/87.1.1": "Paper 069 delta: analog bits (Chen, Zhang & Hinton) -- discrete data spelled in bits, the bits cast to real numbers and modeled by an unchanged continuous diffusion, read back by a threshold at the end; the denoiser given its own previous estimate as an input and the sampler's clock split from the state's -- five concepts (1.2.849-1.2.853), one foundation laid (1.3.381, the bit), no held concept revised, no word coined, cluster AV extended (its fourth paper; the trajectory loaded with discrete cargo and given a memory), AT kinship recorded at 87.2.2 for the appendix's self-guidance device only, cluster J weighed and not joined (the conditioning signal is the judged object's own previous estimate, inside the object along the time dimension, spent as steering; the work's one threshold reads the finished sample rather than judging it, and stands after the computation; the weighing testifies on Q288 as narrowed at Chapters 84 and 85; 1.2.716 remains J's only resident mechanism), no restructuring due (next trigger Paper 075 or 860 concepts), two claims by receipt (the house check at 87.1.3 -- thirteen declarations, thirteen pass, and forty-two hand checks; the author check at 87.1.6), queue rank 33 of the reference frontier, leg 30 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/87.1.3": "Paper 069 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text and its extracted tables (thirteen declarations through the house pre-processor, thirteen pass -- the eight results tables' shapes standing and the named cells of the two tables the arm keeps; and forty-two hand checks -- the token arithmetic exact, the categorical section swept entire, the captioning competitiveness measured, the offset gains recomputed, the schedule and the DDIM step exact, the inversion strict in the printed cells -- with four lines the check working as designed against the work's own pages: two of Figure 10's caption scores against Table 1 and Table 3's two step rows against Table 4's maxima), no model run from this desk, the generation scores attributed",
    "1.1.1/1.1.1/87.1.6": "Paper 069 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; Chen and Hinton new to the book, entered fresh at 1.5.6; Zhang returning from Paper 038, his vector updated not redrawn",
    "1.1.1/1.1.1/88.1.1": "Paper 070 delta: the Codex evaluation (Chen et al.) -- an examination of 164 hand-written programming problems graded by executing candidates against unit tests inside a sandbox, counted by pass@k with its unbiased estimator; the oracle-free choice priced at thirty-three points and the buggy-context gap filed as misalignment's first operational measure -- seven concepts (1.2.854-1.2.860), no foundation laid, no held concept revised, no word coined, cluster AY extended (its sixth paper; the examination country's founding table for code, filed after its audit at Chapter 84 and its apparatus-cousin at Chapter 83), the infrastructure founding weighed under Chapter 84's restated condition and declined a third time, cluster J weighed and not joined (the grading verdict spent after the judged computation; the self-filter's verdict spent on the next model's curriculum, one stage up and one run later; the locus absent in both; the weighing testifies on Q288 as narrowed at Chapter 84; 1.2.716 remains J's only resident mechanism), a restructuring falls due with this filing (860 canonical concepts reach the line set by Pass #39), two claims by receipt (the house check at 88.1.3 -- five declarations, five pass, and twenty-eight hand checks; the author check at 88.1.6), queue rank 34 of the reference frontier, leg 31 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/88.1.3": "Paper 070 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text and its extracted tables (five declarations through the house pre-processor, five pass -- the five tables' shapes standing, the arm's cells emptied on this dialect and the numerics worked by hand; and twenty-eight hand checks -- Table 1 monotone in the budget on all thirteen rows and the Codex ladder strictly increasing in size at every budget, the prose's roundings of the table exact where they are roundings, Table 2's filtered pass@1 above its raw pass@100 on the introductory tier, all eighteen timeout-inclusive brackets at or above their plain cells, Figure 1 and Section 1 in exact agreement, and the pass@k estimator's unbiasedness re-run in simulation, the naive plug-in underestimating in every regime -- with five lines the check working as designed against the work's own pages: the abstract's GPT-J figure against the table, its sampling headline without a cell, Section 3.4's coarse equivalences, its truncated GPT-Neo figure, and the examination's two sizes, 164 and 158), no model run from this desk, the generation scores attributed",
    "1.1.1/1.1.1/88.1.6": "Paper 070 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; all fifty-eight authors new to the book, entered fresh at 1.5.6 -- the largest byline the tracker has taken in",
    "1.1.1/1.1.1/89.1.1": "Paper 071 delta: the program-synthesis benchmarks (Austin et al.) -- two examinations built for the purpose in one work, MBPP's 974 crowd-written problems graded by three asserts each and MathQA-Python's 23,914 translated problems filtered by execution at their construction, graded by the executed verdict in its direct form at eighty samples a problem -- seven concepts (1.2.861-1.2.867), no foundation laid, no held concept revised, no word coined, cluster AY extended (its seventh paper; the examination country's second founding for code, filed one leg after its sibling at Chapter 88), the infrastructure founding weighed under Chapter 84's restated condition and declined a fourth time, cluster J weighed and not joined (the construction filter's verdict spent before any judged computation exists; the dialog's hints spent between runs on the next attempt, Chapter 88's teacher form; the locus absent in both; the weighing testifies on Q288 as narrowed at Chapter 84 and carries its forward edge at Q321; 1.2.716 remains J's only resident mechanism), no restructuring falls due (867 canonical concepts, short of the 880 line set by Pass #40), two claims by receipt (the house check at 89.1.3 -- six declarations, six pass, and twenty-eight hand checks; the author check at 89.1.6), queue rank 35 of the reference frontier, leg 32 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/89.1.3": "Paper 071 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text and its extracted tables (six declarations through the house pre-processor, six pass -- the six tables' shapes standing, the arm's cells partial and shifted on this dialect and the numerics worked by hand; and twenty-eight hand checks -- both splits closing on their printed totals, the execution corpus closing, the challenge audit's rates exact, the overlap count at its printed percent, the dialog's error rate halved exactly, Table 2 above the original in all six cells, Table 3 inside the prose's ranges, Table 5 under its printed ceiling with its two-test columns at or below its one-test columns entire, Table 6's fine-tuned columns above its few-shot columns entire -- with three lines the check working as designed against the work's own pages: the abstract's and introduction's 83.8 percent standing on the translated dataset against Table 6 and Section 7, Section 4.2's three extra problems against its table's implied sixteen, and Section 6.2's summary against its own table's cells), no model run from this desk, the generation scores attributed",
    "1.1.1/1.1.1/89.1.6": "Paper 071 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; ten of the eleven authors new to the book, entered fresh at 1.5.6; Charles Sutton returning from Paper 017, his vector drawn in this chapter's entry from that entry's collective drawing carried forward",
    "1.1.1/1.1.1/90.1.1": "Paper 072 delta: the verifiers paper (Cobbe et al.) -- GSM8K, 8,500 grade-school word problems whose key is worked solutions in natural language, and a verifier trained on the generator's own sampled solutions labeled by their final answers alone, spent by ranked selection over a hundred samples -- seven concepts (1.2.868-1.2.874), no foundation laid, no held concept revised, no word coined, cluster AY extended (its eighth paper; the examination country's founding for mathematics and its first trained judge), the infrastructure founding weighed under Chapter 84's restated condition and declined a fifth time, cluster J weighed a nineteenth time and not joined (the labels spent on the judge's training before any judged run, Chapter 88's teacher form at the second remove; the selection's verdicts spent on finished candidates after each run, the locus absent under Chapter 84's narrowing; the token-level verdict running along the judged object's length and never spent; the weighing testifies on Q288 as narrowed and carries its forward edge at Q323; 1.2.716 remains J's only resident), no restructuring falls due (874 canonical concepts, short of the 880 line set by Pass #40), two claims by receipt (the house check at 90.1.3 -- seven declarations, seven pass, and twenty-three hand checks; the author check at 90.1.6), queue rank 36 of the reference frontier, leg 33 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/90.1.3": "Paper 072 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (seven declarations through the house pre-processor, seven pass -- the single appendix table's shape standing, its cells empty in the extraction on this dialect and the numerics worked by hand; and twenty-three hand checks -- the split and bibliography closing, the related-dataset census as printed, the recipe agreeing across body and appendix, the learning rates falling strictly, the error census inside its own bound -- with one line the check working as designed against the work's own pages: no headline solve rate stands in the text, the central comparison existing only as curves in a figure), no model run from this desk, the generation scores attributed",
    "1.1.1/1.1.1/90.1.6": "Paper 072 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; five of the twelve authors new to the book, entered fresh at 1.5.6; seven returning from Paper 070, their vectors drawn in this chapter's entry from their Paper 070 balances carried forward on the standing basis",
    "1.1.1/1.1.1/91.1.1": "Paper 073 delta: the MMLU paper (Hendrycks et al.) -- a fixed table of fifty-seven subjects across the whole curriculum, 14,079 test questions, administered zero-shot and few-shot as a pretraining examination that is never trained on -- seven concepts (1.2.875-1.2.881), no foundation laid, no held concept revised, no word coined, cluster AY extended (its ninth paper; the examination country's broadest table, the union of its single-domain residents' domains), the infrastructure founding weighed under Chapter 84's restated condition and declined a sixth time, cluster J weighed a twentieth time and not joined (the key consulted at grading after the run; the five worked examples spent as steering before it; the calibration reading performed on the work afterward and spent in no computation; the contamination audit's verdict spent on the table's own standing; the weighing testifies on Q288 as narrowed at Chapter 84 and leaves Q323's shape untouched; 1.2.716 remains J's only resident), a restructuring falls due (881 canonical concepts, across the 880 line set by Pass #40) and stands for its own pass, two claims by receipt (the house check at 91.1.3 -- twenty-eight declarations, twenty-seven pass and one at tension, and twenty-four hand checks; the author check at 91.1.6), queue rank 37 of the reference frontier, leg 34 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/91.1.3": "Paper 073 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (twenty-eight declarations through the house pre-processor, twenty-seven pass and one at tension -- the first table kept entire, its weighted averages beyond exact recomputation from the printed cells, five rows beyond rounding grain and all within half a point; and twenty-four hand checks -- the splits closing, the first table against the appendix cell-for-cell, the second table's tasks and supercategories summing to fifty-seven, the appendix's example figures one to a task, the bibliography counted -- with one line the check working as designed against the work's own pages: the printed total of 15,908 against the split sum of 15,904, four questions unaccounted), no model run from this desk, the accuracies attributed",
    "1.1.1/1.1.1/91.1.6": "Paper 073 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; six of the seven authors new to the book, entered fresh at 1.5.6; one returning from Paper 065, his vector drawn in this chapter's entry from his Paper 065 balance carried forward on the standing basis",
    "1.1.1/1.1.1/92.1.1": "Paper 074 delta: the PIQA paper (Bisk et al.) -- a paired examination of physical commonsense: a goal in plain words and two finished solutions of which exactly one is correct, built against reporting bias, the silence of text about the obvious -- seven concepts (1.2.882-1.2.888), no foundation laid, no held concept revised, no word coined, cluster AY extended (its tenth paper; the examination country's smallest table, the pair itself the unit of examination), the infrastructure founding weighed under Chapter 84's restated condition and declined a seventh time, cluster J weighed a twenty-first time and not joined (the pair-scoring softmax the examined's own two scores, computed independently against the goal and spent at grading after the run; the adversarial filter's verdicts spent at construction, before any judged computation exists; the human majority vote the key itself, standing outside every judged run; the weighing testifies on Q288 as narrowed at Chapter 84 and leaves Q323's shape untouched; 1.2.716 remains J's only resident), no restructuring due (888 canonical concepts; Pass #41 set the next trigger at Paper 085 or 900 concepts), two claims by receipt (the house check at 92.1.3 -- twenty-three declarations, twenty-three pass, and twenty-four hand checks, three of them designed negatives; the author check at 92.1.6), queue rank 38 of the reference frontier, leg 35 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/92.1.3": "Paper 074 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (twenty-three declarations through the house pre-processor, twenty-three pass -- the first table kept with its scores, the gain and gap arithmetic, the derivable token total against the claimed figure, the parameter ratio, the vocabulary sum, the majority margins, seven load-bearing sentences present; and twenty-four hand checks -- the table's eight rows cell-for-cell, the human row's empty test cell, BERT worst of three on both splits, the abstract's rounded figures, the pivot accuracies as printed, the splits as round numbers only -- with three lines the check working as designed against the work's own pages: the caption's gap of roughly twenty against the largest printable 17.8, the token claim at 4.59 times the derivable total, and 'twice the number of parameters' at 2.86 on the printed sizes), no model run from this desk, the accuracies attributed",
    "1.1.1/1.1.1/92.1.6": "Paper 074 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; all five authors new to the book, entered fresh at 1.5.6",
    "1.1.1/1.1.1/93.1.1": "Paper 075 delta: the WinoGrande paper (Sakaguchi et al.) -- the Winograd schema manufactured at scale: thirty-eight thousand crowdsourced twins built around seeded topics, validated by majority vote and debiased by AfLite, the adversarial filter founded here in its own pages -- seven concepts (1.2.889-1.2.895), one held concept revised (1.2.884, the filter's founding form and measured effect entered in its scroll), no foundation laid, no word coined, cluster AY extended (its eleventh paper; the twin schema as the unit of examination, the filter's discards released as the training pool on which the headline models train), the infrastructure founding weighed under Chapter 84's restated condition and declined an eighth time, cluster J weighed a twenty-second time and not joined (AfLite's ensemble verdicts spent at construction, before any judged computation exists; the validation majority and the human vote the key itself, standing outside every judged run; the fill-in scorer consulting no reference, the examined's own likelihoods compared at grading after the run; the weighing testifies on Q288 as narrowed at Chapter 84 and leaves Q323's shape untouched; 1.2.716 remains J's only resident), no restructuring due (895 canonical concepts; Pass #41 set the next trigger at Paper 085 or 900 concepts), two claims by receipt (the house check at 93.1.3 -- forty-eight declarations, forty-eight pass, and twenty-three hand checks, two of them designed negatives; the author check at 93.1.6), queue rank 39 of the reference frontier, leg 36 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/93.1.3": "Paper 075 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (forty-eight declarations through the house pre-processor, forty-eight pass -- the two releases' split sums, the residue difference, the AfLite subset and pool arithmetic, the human gaps, the Winogender mean and its ten printed gaps, the tables' row counts and kept cells, fifteen load-bearing sentences present; and twenty-three hand checks -- the results tables read cell-for-cell where the extraction kept them and against the held text where it dropped cells, the transfer table's claim discipline, the round-grain closings -- with two lines the check working as designed against the work's own pages: the collected 77k questions against the 76k its own twin count derives, and the DPR split's parts at 1,322 against their stated 1,332), no model run from this desk, the accuracies attributed",
    "1.1.1/1.1.1/93.1.6": "Paper 075 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; two authors new to the book, entered fresh at 1.5.6; two returning from Paper 074, their vectors drawn in this chapter's entry from their Paper 074 balances carried forward on the standing basis",
    "1.1.1/1.1.1/94.1.1": "Paper 076 delta: the Universal Transformers paper (Dehghani et al.) -- the Transformer made recurrent over depth instead of over positions: one block, self-attention and transition together, its weights tied across every step, revising all positions' representations in parallel -- six concepts (1.2.896-1.2.901), one held concept revised (1.2.523, the looped Transformer, the lineage head it has named since Paper 038 now filed in its own right and the scroll revised to stand on its source, the founding form entered from the work itself: both the attention weights and the transition weights tied across steps), no foundation laid, no word coined, cluster AT extended (its twentieth paper; the cluster's founding ancestor arriving after its descendants, as contrastive decoding's founding arrived at Chapter 85 and the HumanEval table's at Chapter 88), cluster J weighed a twenty-third time and not joined (the halting mechanism decides inside the run whether each position's computation continues, but consults no reference distinct from the judged object -- the halting probability read off the run's own state, the decision spent on the run's length and not on its content; a stopping rule, kin to the oracle step count and the convergence exit, on the steering side of the line drawn at 77.2.2; the weighing testifies on Q288 as narrowed at Chapter 84 and leaves Q323's shape untouched; 1.2.716 remains J's only resident), a restructuring falls due (901 canonical concepts, across the 900 line Pass #41 set; the restructure runs as its own pass before Paper 077), two claims by receipt (the house check at 94.1.3 -- forty-four declarations, forty-four pass, and seventeen hand checks, one a designed tension and one a designed negative; the author check at 94.1.6), queue rank 40 of the reference frontier, leg 37 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/94.1.3": "Paper 076 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (forty-four declarations through the house pre-processor, forty-four pass -- the tables' row counts and kept cells, the appendix best-seed table's row sums and printed averages, the translation gaps, the seed-average sums and means, fifteen load-bearing sentences present; and seventeen hand checks -- the results tables read cell-for-cell where the extraction kept them and against the held text where it dropped cells entire, the failed counts, the agreement table's deltas and totals, the headline configuration, the ponder ordering -- with two lines the check working as designed against the work's own pages: the agreement table's one-attractor delta printed as -0.008 against the derived -0.010, and the learning-to-execute summary sentence's 'respectively' inverted against its tables' captions), no model run from this desk, the scores attributed",
    "1.1.1/1.1.1/94.1.6": "Paper 076 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; four authors new to the book, entered fresh at 1.5.6; one returning from Papers 070 and 072, his vector drawn in this chapter's researchers entry from his Paper 072 balance carried forward on the standing basis",
    "1.1.1/1.1.1/95.1.1": "Paper 077 delta: the HellaSwag paper (Zellers et al.) -- the examination rebuilt against its solver: the predecessor's makers return a year after BERT solved their table, run the context-free controls that price the artifact, and rebuild with generated negatives kept only where BERT-Large itself cannot tell them from the real endings, at the Goldilocks length -- six concepts (1.2.902-1.2.907), one held concept revised (1.2.884, the adversarial filter, gaining its parent algorithm's founding form from this work's appendices, standing between the predecessor's stylistic ensemble and AfLite's light form), no foundation laid, no word coined, cluster AY extended (its twelfth paper; the country's first full co-evolving benchmark, the examination as a succession of tables each rebuilt against the last one's solver), the infrastructure founding weighed under Chapter 84's restated condition and declined a ninth time, cluster J weighed a twenty-fourth time and not joined (the filter's and the validators' verdicts spent at construction, before any judged computation exists; the human majority vote the key itself; the four-way scorer consulting no reference, each ending priced by the examined's own encoding and compared at grading; the weighing testifies on Q288 as narrowed at Chapter 84 and leaves Q323's shape untouched; 1.2.716 remains J's only resident), no restructuring due (907 canonical concepts; Pass #42 set the next trigger at Paper 090 or 920 concepts), two claims by receipt (the house check at 95.1.3 -- forty-four declarations, forty-four pass, and twenty-six hand checks, one of them the designed negative; the author check at 95.1.6), queue rank 41 of the reference frontier, leg 38 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/95.1.3": "Paper 077 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (forty-four declarations through the house pre-processor, forty-four pass -- the construction counts and split sums, the 11.9-point ending-only slip, the results table's overall column as its parts' mean with the source-weighted closings beside it, the caption's two gap claims, the frozen-encoder ablation's test-fold 4.3, the transfer twelve by derivation, the billion hours at 114,155 years, the load-bearing sentences present; and twenty-six hand checks -- the results table's rows read cell-for-cell against the held text where the tables arm dropped or shifted them, the split-mean closings with the one designed residual, the example figure's prediction shares, the designed negative's two halves -- with the check working as designed against the work's own pages: the appendix's five endings against the four-way task it calls the same, one table cell a tenth below its split mean, and the filtering figure's caption against its own section's text), no model run from this desk, the scores attributed",
    "1.1.1/1.1.1/95.1.6": "Paper 077 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; one author new to the book, entered fresh at 1.5.6; four returning -- Zellers and Bisk from Paper 074, Holtzman from Paper 067, Choi from Papers 074 and 075 -- their vectors drawn or updated in this chapter's researchers entry on the standing basis",
    "1.1.1/1.1.1/96.1.1": "Paper 078 delta: the ARC paper (Clark et al.) -- the examination founded on failure: 7,787 grade-school science questions harvested from human standardized tests, partitioned by two simple solvers' joint failure into a Challenge Set and an Easy Set, published with a companion corpus of 14M science sentences no baseline can spend well enough to beat chance on the Challenge Set -- six concepts (1.2.908-1.2.913), no held concept revised, no foundation laid, no word coined, cluster AY extended (its thirteenth paper and its earliest-dated member; the founding partition of which the country's later adversarial filters are iterations; the third authorship mode, the harvested examination, beside the hand-written and crowd-written sets), the infrastructure founding weighed under Chapter 84's restated condition and declined a tenth time, cluster J weighed a twenty-fifth time and not joined (the partition's verdicts spent at construction, before any judged computation exists; the entailment conversion's scores spent inside the answering run but consulting retrieved evidence, never a reference answer, the examined scoring its own candidate; the weighing testifies on Q288 as narrowed at Chapter 84 and leaves Q323's shape untouched; 1.2.716 remains J's only resident), no restructuring due (913 canonical concepts; Pass #42 set the next trigger at Paper 090 or 920 concepts), two claims by receipt (the house check at 96.1.3 -- thirty-seven declarations, thirty-seven pass, and the hand checks beside them; the author check at 96.1.6), queue rank 42 of the reference frontier, leg 39 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/96.1.3": "Paper 078 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (thirty-seven declarations through the house pre-processor, thirty-seven pass -- the partition table closing entire under every decomposition, the grade counts closing with all fourteen percentages recomputing to the grain, the appendix source counts closing on both sets, the corpus-mining example, the vocabulary ratios under both readings of the footnote's list, the designed fragments present verbatim and the duplicated word counted twice, the tables arm's shapes; and the hand checks -- the results table's ordering, its confidence band read one-sided as the claim requires, the Easy band's exceptions, the bibliography's duplicated entry -- with the check working as designed against the work's own pages: the contributions list counting its neural models as two and naming three), no solver run from this desk, the scores attributed",
    "1.1.1/1.1.1/96.1.6": "Paper 078 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; all seven authors new to the book, entered fresh at 1.5.6, none drawn -- no full name and no surname of any of the seven standing anywhere in the built tracker before this filing, the queue's road here having run through Chapter 56's bibliography rather than its prose",
    "1.1.1/1.1.1/97.1.1": "Paper 079 delta: the Parcae paper (Prairie et al.) -- a looped language model made stable by construction, and the scaling laws of looping as a compute axis: the middle-looped architecture recast as a dynamical system over the residual stream, its instability traced to the injection parameters' spectral norm, a negative-diagonal parameterization holding that norm below one at every step of training, the inherited depth draw made per-sequence and its sampler made faithful to the law it names, FLOP-optimal training growing recurrence and data in tandem under power laws, test-time recurrence buying a saturating exponential approach to the trained depth's floor under one unified law -- seven concepts (1.2.914-1.2.920), no held concept revised, no foundation laid, no word coined, cluster AT extended (its twenty-first paper; the country's stability theory and its price list, downstream of Huginn, whose training algorithm it corrects in two places, and of Ouro, whose scaling laws it succeeds with a different variable), cluster J weighed a twenty-sixth time and not joined (the inherited halting a stopping rule read off the judged run's own successive states; the spectral condition a property of the model's own parameters, certified before any run; the laws fitted offline and spent before any judged computation; the weighing does not testify on Q288 and leaves Q323's shape untouched; 1.2.716 remains J's only resident), the concept count reaching 920 -- Pass #42's restructuring trigger met exactly, Restructuring Pass #43 falling due before Paper 080 -- two claims by receipt (the house check at 97.1.3 -- seventy-two declarations, seventy-two pass, and the hand checks beside them; the author check at 97.1.6), queue rank 45 of the reference frontier, leg 41 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/97.1.3": "Paper 079 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (seventy-two declarations through the house pre-processor, seventy-two pass -- the results table's averages and perplexity reductions closing entire, the headline gains exact, the parameter-efficiency fractions and additional-parameter counts closing entire, the convergence pattern counting as printed, the configuration tables obeying the work's own rules, the designed fragments present verbatim and the duplicated bibliography entry counted twice; and the hand checks -- the frontier table's differences enumerated entire, the fit factors standing inside their per-scale ranges, the pooled appendix readings closing -- with the check working as designed against the work's own pages: an abstract claiming a tenth of a percent more than its table recomputes, a percentage range matching no scale in its table, an appendix stating its backward depth two ways), no solver run from this desk, the scores attributed",
    "1.1.1/1.1.1/97.1.6": "Paper 079 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; all four authors new to the book as authors, entered fresh at 1.5.6, none drawn -- no full name of any of the four standing anywhere in the built tracker before this filing, the first author's surname standing only as this work's own citation in the citing chapter's lineage lists",
    "1.1.1/1.1.1/98.1.1": "Paper 080 delta: the RL-exposure paper (Moreira Tomei & Klein Teeselink) -- every task in the occupational classification scored for whether it could become a reinforcement-learning training environment: a binary physical gate zeroing embodied tasks unscored, structured reasoning before scoring, eight dimensions at equal weight rescaled to a hundred, occupation scores as importance-weighted means -- six concepts (1.2.921-1.2.926), one held concept revised (1.2.519, the index itself: the founding construction now stated first, the citing chapter's three-dimension principal-component port as its descendant), no foundation laid, no word coined, cluster AS extended (its second paper; the stratum widened from the anatomy of research work to the anatomy of work itself, the citing relation running backward -- Chapter 55 borrowed three of this index's dimensions forty-three chapters before the founding work was held), cluster J weighed a twenty-seventh time and not joined (the annotators' verdicts spent on a published index, not inside a judged computation; the binding-constraint audit checking the annotator against its own prediction, the reference being the judged object's other half; the weighing does not testify on Q288 and leaves Q323's shape untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined an eleventh time under Chapter 84's restated condition, two claims by receipt (the house check at 98.1.3 -- seventy-eight declarations, seventy-eight pass, and thirty-one hand checks beside them; the author check at 98.1.6), queue rank 47 of the reference frontier, leg 42 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal",
    "1.1.1/1.1.1/98.1.3": "Paper 080 house check: the work's internal arithmetic recomputed by Emise on 2026-11-25 against the held text (seventy-eight declarations through the house pre-processor, seventy-eight pass -- the coverage and gate arithmetic closing entire, the principal-component table closing entire, the regression coefficients and seniority peaks recomputing, the comparison correlations standing in printed order, the quadrant machine closing, five further tables standing row by row; and the hand checks -- the same closures independently, the two abstracts verified across three held artifacts, the bibliography counted -- with the check working as designed against the work's own record: the abstract the record serves belongs to the first version, its top occupations withdrawn and its validation clause nowhere kept in the second version's body), no solver run from this desk, the scores attributed",
    "1.1.1/1.1.1/98.1.6": "Paper 080 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; both authors new to the book as authors, entered fresh at 1.5.6, neither drawn -- no full name of either standing anywhere in the built tracker before this filing, their surnames standing twice each as the makers of the index the citing chapter borrowed, in its scroll and in its author-check verdict",
    "1.1.1/1.1.1/99.1.1": "Paper 081 delta: the Pasteur's-quadrant book (Stokes) -- the framework Chapter 55's task dimensions borrowed in one clause ('Pasteur's quadrant (Stokes 1997)'; its documentation reading 'After Stokes (1997)') filed from its source: research classified by two independent goals, the quest for fundamental understanding and considerations of use, giving four cells of which the work names three (Bohr's, Edison's, and Pasteur's -- use-inspired basic research), the fourth standing unnamed in the work's table and named 'neither' by the citing record -- four concepts (1.2.927-1.2.930), no held concept revised (1.2.518 weighed and held: it states no construction of Stokes's, one clause naming a dimension), no foundation laid, cluster AS extended (its third paper; the stratum widened a second time, from research work and work entire to research itself), cluster J weighed a twenty-eighth time and not joined (a classification published, not a verdict spent inside a judged computation; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a twelfth time under Chapter 84's restated condition, two claims by receipt (the house check at 99.1.3 -- thirty-three declarations, thirty-three pass, and eighteen hand checks beside them; the author check at 99.1.6), queue rank 49 of the reference frontier, leg 44 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON PARTIAL TEXT: the book's body is not publicly readable (the Archive's scan loan-restricted, no posted text found), the held basis being the publisher's description, the book's contents, its catalogue record, three verbatim fragments, and the citing record's operative statement, the held scope stated at 99.1.1",
    "1.1.1/1.1.1/99.1.3": "Paper 081 house check: the held text recomputed by Emise on 2026-11-25 (thirty-three declarations through the house pre-processor, thirty-three pass -- the identity closing across publisher, catalogue and bibliography entry, the contents closing, the bibliography's span closing arithmetically, the fragments verbatim and in page order, the citing record's thresholds closing entire, the queue preserved; and the hand checks -- the surname's single standing in the tracker, the terms' absence, the extents' disagreement -- with the check working as designed against the work's own record: its records disagree on its length (cited at page 196, retailed at 200 pages, catalogued at 180) and its table names three classes where its borrowers run four), the book's body not held, everything beyond the held basis attributed",
    "1.1.1/1.1.1/99.1.6": "Paper 081 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the author new to the book as a researcher, entered fresh at 1.5.6, not drawn -- his full name standing nowhere in the built tracker before this filing, his surname exactly once, as the cited authority inside 1.2.518's borrowed clause; he died in January 1997, the year the book appeared",
    "1.1.1/1.1.1/100.1.1": "Paper 082 delta: the smooth Casselman-Jacquet functor paper (Chan, Wu, Yu & Zhang) -- the work Chapter 54's proof of Casselman's comparison conjecture consumed (cited there as a four-author preprint of 2026) for its finite-level globalization theorem, filed at its source: the quotient and submodule functors defined with closure for every standard parabolic, the submodule's stability, the seminorm family that prices depth, surjectivity onto the quotient with its strict short exact sequence, exactness on the Casselman-Wallach category by a transferred Artin-Rees lemma, globalization of the partial functors, the Hausdorff derivative, and the real Bernstein-Zelevinsky filtration -- eight concepts (1.2.931-1.2.938), no held concept revised (1.2.507 weighed and held: it states the quotient functor truly as Paper 036 used it, and this work confirms its stated surjection rather than correcting it), no foundation laid, cluster AR extended (its second paper; the stratum deepened downward, from the comparison the functor serves to the functor itself), cluster J weighed a twenty-ninth time and not joined (functors that transform their object; no reference consulted for a verdict spent inside a judged computation; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a thirteenth time under Chapter 84's restated condition, two claims by receipt (the house check at 100.1.3 -- thirty-six declarations, thirty-six pass, and twenty-three hand checks beside them; the author check at 100.1.6), queue rank 51 of the reference frontier, leg 45 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON THE ENTIRE TEXT: the arXiv HTML of the version of record (the citing chapter's bibliography names that version; the text stamps it on its first page), held whole, the held scope stated at 100.1.1",
    "1.1.1/1.1.1/100.1.3": "Paper 082 house check: the held text recomputed by Emise on 2026-11-25 (thirty-six declarations through the house pre-processor, thirty-six pass -- the version self-stamped on the text's first page, the authors and addresses closing, the version chain closing arithmetically, the census's section map closing, the twelve key results traced to their statements, the bibliography's thirty-seven closing as nine in-queue and twenty-eight new, the queue preserved; and the hand checks -- the four designed items standing exactly once each, the fallback's parse, the authors' tracker standings) -- with the check working as designed against the work's own text: four apparent slips standing in it, quoted byte-exact and filed unresolved, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/100.1.6": "Paper 082 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; three authors new to the book as researchers, entered fresh at 1.5.6, not drawn -- their full names standing nowhere in the built tracker before this filing; the fourth, Jun Yu, already standing as Paper 036's co-author, his seven standings all inside that chapter -- an author of a filed work who is also an author of that work's cited foundation",
    "1.1.1/1.1.1/101.1.1": "Paper 083 delta: the equivariant extension paper (Xiao) -- the work Chapter 54's proof of Casselman's comparison conjecture cited as a manuscript ([Xiao26]) and spent for a direct proof of its (3.4), filed at its source now that the manuscript is posted: every I_N-finite tempered distribution on a Q-stable Nash open of a real flag variety extends to the whole variety, for arbitrary parabolics, with contravariant exactness in the coefficients — the normal presentation reducing extension to normal order zero, polynomial densities on the fibre, the comparison factor pricing the boundary, Mellin continuation with Nash coefficients, good parameters with one transverse direction, pole removal along the orbit filtration, and coefficient lifting with support -- eight concepts (1.2.939-1.2.946), no held concept revised (1.2.505 and 1.2.508 weighed and held: Paper 036's homology claims, truly stated; this work's objects are distributions, stated by no held scroll), no foundation laid, cluster AR extended (its third paper; the cluster's citation triangle closed — the work spends Paper 036 for a cohomological proof of its Theorem B and Paper 082 for the exactness its reduction consumes), cluster J weighed a thirtieth time and not joined (pairings that extend their object; no reference consulted for a verdict spent inside a judged computation; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a fourteenth time under Chapter 84's restated condition, two claims by receipt (the house check at 101.1.3 -- thirty-nine declarations, thirty-nine pass, and thirty-three hand checks beside them; the author check at 101.1.6), queue rank 52 of the reference frontier, leg 46 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON THE ENTIRE TEXT: the arXiv HTML of the version of record (v1, the only version the arXiv record shows; the citing chapter cited the manuscript before it was posted), held whole, the held scope stated at 101.1.1 — the concept ledger reaching 946, Pass #43's 940 trigger crossed at this filing",
    "1.1.1/1.1.1/101.1.3": "Paper 083 house check: the held text recomputed by Emise on 2026-11-25 (thirty-nine declarations through the house pre-processor, thirty-nine pass -- the version self-stamped on the text's first page, the author and address closing, the citing record's spend and citation closing in Paper 036's held text, the work's references [10] and [16] closing on the book's own Papers 082 and 036, the census's section map closing, the bibliography's sixteen closing as six in-queue, two filed and eight new, the queue preserved; and the hand checks — the three designed items standing exactly once each, the refs leg's parse, the frontier hand-verified entire, the author's standings) -- with the check working as designed against the work's own text: three apparent slips standing in it, quoted byte-exact and filed unresolved, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/101.1.6": "Paper 083 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; a repeat check — the author already standing as Paper 036's co-author, checked at that filing, his full name standing seven times in the built tracker, all inside that chapter; the work's own acknowledgements credit a named model of another house with exposition and proof review, recorded as the work's disclosure, no tie to this tracker",
    "1.1.1/1.1.1/102.1.1": "Paper 084 delta: the comparison-theorem paper (Li, Liu & Yu) -- the work the queue carried only as a mention (rank 53, m:liu||2021, 'Liu et al.', 2021, cited by Chapter 54), identified on the held records entire as Chapter 54's bibliography entry [LLY21], spent in its body at line 161 for a direct proof by distributions, and filed at its source: Casselman's comparison theorem at the minimal parabolic, proved by tempered E-distributions alone with no completion taken -- the closedness theorem removing the closure bar beside it, the Casselman-Jacquet module as the locally nilpotent part, its exactness on the Bruhat sequences, its regular-density form on a cell, the transversal degree and Bruhat filtrations it descends, and the scalar comparison on a nilpotent homogeneous space -- seven concepts (1.2.947-1.2.953), no held concept revised (1.2.495, 1.2.504, 1.2.505, 1.2.507 and 1.2.508 weighed and held: each states its own paper's construction truly; this work's constructions are the ancestors those scrolls point to), no foundation laid, cluster AR extended (its fourth paper; the prior case Chapter 54's founding proof named in its first concept's closing clause, filed at last), cluster J weighed a thirty-first time and not joined (functors that transform their object, isomorphisms proved rather than consulted; no reference consulted for a verdict spent inside a judged computation; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a fifteenth time under Chapter 84's restated condition, two claims by receipt (the house check at 102.1.3 -- forty-six declarations, forty-six pass, and forty-nine hand checks beside them; the author check at 102.1.6), queue rank 53 of the reference frontier, leg 47 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON THE ENTIRE TEXT: the arXiv HTML of the version of record (v2, revised 2021-08-25; the citing chapter cites the journal form, Represent. Theory 25 (2021), 994-1020), held whole, the held scope stated at 102.1.1 -- the same work standing queued at rank 55 under its bibliography key, untouched, to resolve as this filing's duplicate when reached",
    "1.1.1/1.1.1/102.1.3": "Paper 084 house check: the held text recomputed by Emise on 2026-11-25 (forty-six declarations through the house pre-processor, forty-six pass -- the version self-stamped on the text's first page, the authors and addresses closing, the identification closing in the citing chapter's held text (the mention's only Liu work, the bibliography's journal form, the body's spend at line 161), the census's section map closing, the bibliography's twenty-two closing as nine in-queue and thirteen new, the queue preserved with rank 53 queued and rank 55 untouched; and the hand checks -- the eight designed items standing exactly once each, the refs leg's parse, the frontier hand-verified entire, the authors' standings) -- with the check working as designed against the work's own text: eight apparent slips standing in it, quoted byte-exact and filed unresolved, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/102.1.6": "Paper 084 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; two authors new to the book as researchers (Ning Li and Gang Liu, their full names standing nowhere in the built tracker before this filing), entered fresh at 1.5.6, not drawn; the third, Jun Yu, already standing as Paper 036's co-author -- a repeat check, run entire -- an author of a filed work who is also an author of that work's cited foundation and of the prior case both of them cite",
    "1.1.1/1.1.1/103.1.1": "Paper 085 delta: the Schwartz-homology paper (Chen & Sun) -- the work the queue carried as a bibliography record (rank 54, w:chen|2021, its authors standing as initials, cited by Chapter 54), identified as Chapter 54's bibliography entry [CS21], spent in its body once for Borel's lemma beneath the orbit filtration's normal-symbol sequence, and filed at its source: Schwartz homology as the derived coinvariants of the category of smooth Frechet representations of moderate growth, standing on the coinvariant identity for Schwartz functions, computed by Shapiro's lemma over the Schwartz sections of tempered vector bundles, and spent by the automatic extension theorems through Borel's lemma -- the very propositions the citing chapter spends -- with the finite-dimensional vanishing criterion beneath them -- eight concepts (1.2.954-1.2.961), no held concept revised (1.2.496, 1.2.498 and 1.2.505 weighed and held: each states its own paper's construction truly; the Borel facts beneath the third are cited to this work by the citing text, not restated by the held scroll), no foundation laid, cluster AR extended (its fifth paper; the homological substrate the cluster's four papers presuppose, and the family Q375 names from inside Paper 083's chapter), cluster J weighed a thirty-second time and not joined (functors that transform their object, identifications proved rather than consulted; the extension criterion checks the object's own boundary data, proved not consulted; no reference consulted for a verdict spent inside a judged computation; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a sixteenth time under Chapter 84's restated condition, two claims by receipt (the house check at 103.1.3 -- fifty declarations, fifty pass, and fifty-one hand checks beside them; the author check at 103.1.6), queue rank 54 of the reference frontier, leg 48 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON THE ENTIRE TEXT: the arXiv HTML of the version of record (v2, revised 2026-09-11, the authors' corrected version -- mistakes in Theorem 1.15 and Proposition 7.11 of the published version fixed there, three theorems slightly improved; the citing chapter cites the journal form, J. Funct. Anal. 280 (2021), Paper No. 108817), held whole, the held scope stated at 103.1.1 -- the concept ledger reaching 961 canonical concepts, across the 960 line set by Restructuring Pass #44, Pass #45 standing due before Paper 086",
    "1.1.1/1.1.1/103.1.3": "Paper 085 house check: the held text recomputed by Emise on 2026-11-25 (fifty declarations through the house pre-processor, fifty pass -- the version self-stamped on the text's first page, the authors and addresses closing, the citation closing in the citing chapter's held text (the body's single spend for the Borel lemma, the bibliography's journal form, Propositions 8.2 and 8.3 standing in the held text as Borel's lemma under their own sentences), the census's section map closing, the bibliography's thirty-two closing as four in-queue and twenty-eight new, the queue preserved with rank 54 queued and cited by Chapter 54 alone; and the hand checks -- the section heads each standing once, the designed items at their measured counts, the refs leg's parse, the frontier hand-verified entire, the authors' standings, the correction's trace in the acknowledgements) -- with the check working as designed against the work's own text: six designed items standing in it, quoted byte-exact and filed unresolved, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/103.1.6": "Paper 085 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; both authors new to the book as researchers (Yangyang Chen and Binyong Sun, their full names standing nowhere in the built tracker before this filing), entered fresh at 1.5.6, not drawn; the work itself already standing in the book as a frontier record at Chapter 101 and as the theory inside Q375 -- the citing cluster's own question naming this filing's subject before the walk reached it",
    "1.1.1/1.1.1/104.1.1": "Paper 086 delta: the generalized-Jacquet-modules paper (Abe) -- the work the queue carried as a work record (rank 56, w:abe|2012, its title carrying extraction noise and its author standing as 'N. Abe', cited by Chapter 54), identified as Chapter 54's bibliography entry [Abe12] in the journal form, spent by Paper 083's text as its reference [1] for the Bruhat-filtration study of generalized Jacquet modules and for the analytic input (Proposition 4.4, Lemmas 4.5-4.6) its pole removal follows, and filed at its source: the generalized Jacquet modules of a parabolically induced representation described orbit by orbit through the Bruhat filtration by support -- each cell's piece a normal derivative of polynomial densities valued in the Levi side's own generalized Jacquet module, reached by the pairing integral's meromorphic continuation and the deformation and pole removal, priced by the nonvanishing criterion, named algebraically by the generalized twisting functor in the successive-quotient theorem, transported to the K-finite dual, and counted by the Whittaker dimension formulas with their finite-dimensional collapse -- twelve concepts (1.2.962-1.2.973), no held concept revised (1.2.505, 1.2.945 and 1.2.941 weighed and held: each states its own paper's construction truly; the founding relations are citations standing in the held scrolls, not restatements), no foundation laid, cluster AR extended (its sixth paper; the orbitwise anatomy the cluster's filtration language presupposes, and the source of the pole-removal engine Paper 083's chapter runs), cluster J weighed a thirty-third time and not joined (filtrations, localizations and transports that transform their object; the pairing integral an analytic device for reaching elements, not a verdict consulted from a reference distinct from the object; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a seventeenth time under Chapter 84's restated condition, two claims by receipt (the house check at 104.1.3 -- forty-one declarations, forty-one pass, and thirty-eight hand checks beside them; the author check at 104.1.6), queue rank 56 of the reference frontier, leg 50 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON THE ENTIRE TEXT: the publisher's PDF of the version of record (the published journal version itself, Publ. Res. Inst. Math. Sci. 48 (2012), 419-473; no arXiv form exists), held whole, the held scope stated at 104.1.1 -- the concept ledger reaching 973 canonical concepts, short of the 980 line set by Restructuring Pass #45",
    "1.1.1/1.1.1/104.1.3": "Paper 086 house check: the held text recomputed by Emise on 2026-11-25 (forty-one declarations through the house pre-processor, forty-one pass -- the journal form and DOI self-stamped on the text's first page, the author and address closing, the citations closing in the citing records (Chapter 54's bibliography in the same journal form field for field; Paper 083's spend of its reference [1] for the Bruhat-filtration study and for Proposition 4.4 and Lemmas 4.5-4.6, standing in the held text at those numbers), the section map closing, the bibliography's twenty closing as four in-queue and sixteen new by the named hand fallback, the queue preserved with rank 56 queued and cited by Chapter 54 alone; and the hand checks -- the section heads each standing once, the designed item at its measured count, the bibliography read entire, the frontier hand-verified entire, the author's standings) -- with the check working as designed against the work's own text: one designed item standing in it, quoted byte-exact and filed unresolved, and one artifact of the held extraction form noted as such, neither touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/104.1.6": "Paper 086 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the author new to the book as a researcher by full name (Noriyuki Abe, his full name standing nowhere in the built tracker before this filing, the bare surname thirteen times inside this work's own citations), entered fresh at 1.5.6, not drawn; the work itself already standing in the book as queue rank 56 out of the founding chapter's bibliography and as the analytic source inside Paper 083's chapter -- the cluster's pole removal naming this filing's lemmas before the walk reached them",
    "1.1.1/1.1.1/105.1.1": "Paper 087 delta: the Schwartz-functions-on-Nash-manifolds paper (Aizenbud & Gourevitch) -- the work the queue carried as a work record (rank 57, w:aizenbud|2008, its title carrying extraction noise and its authors standing as 'A. Aizenbud, D. Gourevitch', cited by Chapter 54), identified as Chapter 54's bibliography entry [AG08] in the journal form (Int. Math. Res. Not. IMRN 2008, no. 5, Art. ID rnm155), spent by that chapter's body for the Borel-lemma facts including exhaustivity at its Lemma 5.5.3 and Corollary 5.5.4, carried by Paper 083's chapter as its reference [2], and standing under Paper 085's preliminaries as its reference [1], its Schwartz sections of tempered bundles generalizing this work's Section 5 -- and filed at its source: the Schwartz sections bounded under every Nash differential operator, the tempered sections majorated by Nash functions, the generalized sections as the Schwartz dual, all in the restricted topology where covers are finite; extension by zero and its characterization as the sections flat on the complement; the tempered partition of unity; extension from closed submanifolds with jet control; the supported generalized sections filtered by transversal degree, the cited pair themselves; and the Nash tubular neighborhood beneath the reductions -- eleven concepts (1.2.974-1.2.984), no held concept revised (1.2.958, 1.2.959, 1.2.955 and 1.2.960 weighed and held: each states its own paper's construction truly; this work's definitions are the ground Paper 085's scrolls import by citation, and its cited pair is the dual side of the statement 1.2.959 files, a different statement about a different space), no foundation laid, cluster AR extended (its seventh paper; the substrate the cluster's Frechet representation theory stands on, the founding chapter's spend and Paper 085's definitions both presupposing it), cluster J weighed a thirty-fourth time and not joined (the work defines and constructs; its operator test is a property of the judged object itself, not a verdict consulted from a reference distinct from it; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined an eighteenth time under Chapter 84's restated condition, two claims by receipt (the house check at 105.1.3 -- fifty declarations, fifty pass, and forty-five hand checks beside them; the author check at 105.1.6), queue rank 57 of the reference frontier, leg 51 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON THE ENTIRE TEXT: the arXiv PDF of the version of record (arXiv:0704.2891v3 [math.AG] 5 Dec 2007, the final arXiv version, the text of the journal article all three citing records cite), held whole, the held scope stated at 105.1.1 -- the concept ledger reaching 984 canonical concepts, across the 980 line set by Restructuring Pass #45, Restructuring Pass #46 standing due before Paper 088",
    "1.1.1/1.1.1/105.1.3": "Paper 087 house check: the held text recomputed by Emise on 2026-11-25 (fifty declarations through the house pre-processor, fifty pass -- the arXiv form self-stamped on the text's first page, the authors and their Weizmann address closing, the citations closing in the citing records (Chapter 54's bibliography in journal form entire and its body's spend standing at Lemma 5.5.3 and Corollary 5.5.4; Paper 083's reference [2]; Paper 085's reference [1] spent at its Section 5 in the preliminaries), the theorems standing at their numbers, the bibliography's thirteen closing as two in-queue and eleven new by the named hand fallback, the queue preserved with rank 57 queued and cited by Chapter 54 alone; and the hand checks -- the section heads standing in the flattened text, the designed items at their measured counts, the bibliography read entire, the frontier hand-verified entire, the authors' standings) -- with the check working as designed against the work's own text: four designed items standing in it, quoted byte-exact and filed unresolved, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/105.1.6": "Paper 087 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; both authors new to the book as researchers by full name (Avraham Aizenbud and Dmitry Gourevitch, their full names standing nowhere in the built tracker before this filing, the bare surnames nine times each inside this work's own citations), entered fresh at 1.5.6, not drawn; the work itself already standing in the book as queue rank 57 out of the founding chapter's bibliography and as a cited ground inside Papers 083 and 085's chapters -- the cluster's preliminaries resting on this filing's definitions before the walk reached them",
    "1.1.1/1.1.1/106.1.1": "Paper 088 delta: the unitary-representations-and-complex-analysis paper (Vogan) -- the work the queue carried as a work record (rank 58, w:vogan|2008, its title carrying extraction noise and its author standing as 'D. A. Vogan', cited by Chapter 54), identified as Chapter 54's bibliography entry [Vog08] in the LNM form (in Representation Theory and Complex Analysis, Lecture Notes in Math. 1931, Springer, 2008, pp. 259-344), spent by that chapter's body for the broader comparison problem for canonical globalizations at its Conjecture 10.3, carried by Paper 084's chapter as its reference [19], and thanked in Paper 036's acknowledgements -- and filed at its source: the four canonical globalizations of a Harish-Chandra module and the unitarity problem they serve, the Casselman-Wallach canonicity of the measuring norms, the sequence-space forms of the completions, real parabolic induction in the compact picture, the measurable complex partial flag varieties, the maximal Hausdorff quotient, cohomological parabolic induction in its maximal (Wong) and minimal (Bratten, through compact supports and Serre duality) forms, the dominance transfer theorem, and invariant Hermitian forms read as cohomology classes on the product with the opposite manifold, with a unitary representation built by completing one -- twelve concepts (1.2.985-1.2.996), no held concept revised (1.2.500, 1.2.496 and 1.2.499 weighed and held: each states its own paper's construction truly; the general theories are filed here, not read back into the scrolls that spend them), no foundation laid, cluster AR extended (its eighth paper; the theory of completions the cluster's comparison theorems presuppose, the founding chapter citing this work for the broadest form of its own problem), cluster J weighed a thirty-fifth time and not joined (the work constructs and classifies; its Hermitian-form test is a self-duality property of the judged object itself, not a verdict consulted from a reference distinct from it; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a nineteenth time under Chapter 84's restated condition, two claims by receipt (the house check at 106.1.3 -- fifty declarations, fifty pass, and thirty-two hand checks beside them; the author check at 106.1.6), queue rank 58 of the reference frontier, leg 52 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON THE ENTIRE TEXT: the author's final version of 2 January 2008 (the text of the published LNM 1931 chapter the citing records cite), held whole, the held scope stated at 106.1.1 -- the concept ledger reaching 996 canonical concepts, four short of the 1,000 line set by Restructuring Pass #46 beside Paper 110",
    "1.1.1/1.1.1/106.1.3": "Paper 088 house check: the held text recomputed by Emise on 2026-11-25 (fifty declarations through the house pre-processor, fifty pass -- the identity self-stamped on the text's first page (the title, the author's full name, his MIT address and email, the NSF grant DMS-9721441, the classification 22E46), the version closing against the citing records (Chapter 54's bibliography in the LNM form entire and its body's spend standing at Conjecture 10.3; Paper 084's reference [19]; Paper 036's acknowledgements thanking the author), the theorems standing at their numbers, the bibliography's twenty-four closing as two in-queue and twenty-two new by the named hand fallback, the queue preserved with rank 58 queued and cited by Chapter 54 alone; and the hand checks -- the contents heads standing in the flattened text, the designed items at their measured counts, the bibliography read entire, the frontier hand-verified entire, the author's standings) -- with the check working as designed against the work's own text: five designed items standing in it, quoted byte-exact and filed unresolved, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/106.1.6": "Paper 088 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the author new to the book as a researcher by full name (David A. Vogan Jr., his full name standing nowhere in the built tracker before this filing in either form, the bare surname nine times inside this work's own citations), entered fresh at 1.5.6, not drawn; the work itself already standing in the book as queue rank 58 out of the founding chapter's bibliography and as a cited ground inside Paper 084's chapter -- the founding chapter's broader comparison problem naming this filing's conjecture before the walk reached it",
    "1.1.1/1.1.1/107.1.1": "Paper 089 delta: the Bruhat-filtrations-and-Whittaker-vectors paper (Casselman, Hecht & Milicic) -- the work the queue carried as a work record (rank 59, w:casselman|2000, its title carrying the proceedings tail and its authors standing as initials, cited by Chapter 54), identified as Chapter 54's bibliography entry [CHM00] in the proceedings form (in The Mathematical Legacy of Harish-Chandra, Proc. Sympos. Pure Math., vol. 68, Amer. Math. Soc., 2000, pp. 151-190), spent by that chapter's body for its comparison proof's foundation and for Borel-lemma facts at its Section 2, summarized by Paper 083's introduction in one sentence as its reference [8], and spent by Paper 086's text for the Bruhat filtration itself and for its Theorem 5.12 -- and filed at its source: the relative Schwartz space and its tempered dual, tempered distributions supported on a submanifold with the transversal-degree filtration, the stratification machine and its graded object, the Bruhat filtration of the smooth principal series and the graded pieces over a cell, the twisted-regular vanishing engine and its dual with the one-dimensional Whittaker homology, the dimension theorem for Whittaker vectors in smooth principal series, the restriction isomorphism to the open cell, the sheaf of Whittaker vectors with the Jacquet integral's holomorphic continuation, and the Whittaker functor -- exact on the moderate-growth category, with multiplicity one for linear quasisplit groups -- eleven concepts (1.2.997-1.2.1007), no held concept revised (1.2.505, 1.2.508, 1.2.952 and 1.2.963 weighed and held: each states its own paper's construction truly; the founding form is filed here, not read back into the descendants that refine it), no foundation laid, cluster AR extended (its ninth paper; the filtration theory the cluster's comparison theorems are built on, the founding chapter citing this work for its proof's foundation), cluster J weighed a thirty-sixth time and not joined (the work constructs and computes; no mechanism consults a reference distinct from the judged object for a verdict spent inside the computation; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a twentieth time under Chapter 84's restated condition, two claims by receipt (the house check at 107.1.3 -- fifty-one declarations, fifty-one pass, and forty hand checks beside them; the author check at 107.1.6), queue rank 59 of the reference frontier, leg 53 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON THE ENTIRE TEXT: the published version itself (the proceedings text the citing records cite), held whole from the first author's own page, the held scope stated at 107.1.1 -- the concept ledger reaching 1,007 canonical concepts, crossing the 1,000 line set by Restructuring Pass #46 beside Paper 110, at this filing's fourth concept, the Bruhat filtration itself",
    "1.1.1/1.1.1/107.1.3": "Paper 089 house check: the held text recomputed by Emise on 2026-11-25 (fifty-one declarations through the house pre-processor, fifty-one pass -- the identity self-stamped in the text (the title, the three authors' full names, the proceedings form and volume, the dedication to Harish-Chandra's memory, the classification 22E46/11F70, the authors' university addresses and emails), the version closing against the citing records (Chapter 54's bibliography in the proceedings form entire and its body's two spends standing; Paper 083's introduction sentence and its [8]; Paper 086's '[CHM00, Theorem 5.12]' spend), the theorems standing at their numbers, the bibliography's thirty closing as three in-queue, seven already standing at the would-be frontier and twenty new, the frontier hand-verified entire after the tool's 0/0/30 on noisy keys, the queue preserved with rank 59 queued and cited by Chapter 54; and the hand checks -- the contents heads standing in the flattened text, the designed items at their measured counts, the bibliography read entire, the citing chain, the author's standings) -- with the check working as designed against the work's own text: eight designed items standing in it, quoted byte-exact and filed unresolved, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/107.1.6": "Paper 089 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the authors new to the book as researchers by full name (William Casselman, Henryk Hecht and Dragan Milicic, their full names standing nowhere in the built tracker before this filing, the surnames standing 250, 32 and 15 times inside the cluster's citations and concept names), entered fresh at 1.5.6, not drawn; the work itself already standing in the book as queue rank 59 out of the founding chapter's bibliography, as Paper 083's reference [8] and as the third member of the founding chapter's Borel-lemma trio -- the cluster spending this filing's construction for fifty-three chapters before the walk reached it",
    "1.1.1/1.1.1/108.1.1": "Paper 090 delta: the remark-on-Casselman's-comparison-theorem paper (Hecht & Taylor) -- the work the queue carried as a work record (rank 60, w:hecht|1998, its title carrying the proceedings tail and its authors standing as initials, cited by Chapter 54), identified as Chapter 54's bibliography entry [HT98] in the proceedings form (in Geometry and Representation Theory of Real and p-adic Groups (Cordoba, 1995), Progr. Math., vol. 158, Birkhauser, Boston, MA, 1998, pp. 139-146), spent by that chapter's body twice -- for the minimal-parabolic deduction at its front and for Proposition 3 inside its proof of its Theorem 5.1 -- and carried by Paper 084 as its reference [12], its abstract naming the theorem and its Section 5 recalling the proof of Proposition 3 entire -- and filed at its source: Casselman's comparison theorem at a minimal parabolic, the two canonical globalizations, the minimal-globalization comparison, the reduction between globalizations, the principal-series reduction, generalized principal series, the u-homology as a finite-dimensional module, the remark's scope, and the unpublished theorem's proof state in 1998 -- nine concepts (1.2.1008-1.2.1016), no held concept revised (1.2.495, the founding chapter's globalization pair, its principal series and its homology weighed and held: each states its own paper's construction truly; the ancestors are filed here, not read back into the descendants), no foundation laid, cluster AR extended (its tenth paper; the deduction the cluster's founding chapter spends, the founding chapter citing this work for its reduction), cluster J weighed a thirty-seventh time and not joined (the work transports an isomorphism along an embedding; no mechanism consults a reference distinct from the judged object for a verdict spent inside the computation; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a twenty-first time under Chapter 84's restated condition, two claims by receipt (the house check at 108.1.3 -- thirty-five declarations, thirty-five pass, and twenty-four hand checks beside them; the author check at 108.1.6), queue rank 60 of the reference frontier, leg 54 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON A PARTIAL TEXT: the work's own pp. 139-140 entire (the publisher's preview), the publisher's chapter record entire, and the two citing records entire, the body beyond p. 140 not publicly readable in any reachable form, the held scope stated at 108.1.1 -- the concept ledger reaching 1,016 canonical concepts, the 1,020 line set by Restructuring Pass #47 beside Paper 115 not crossed, four short",
    "1.1.1/1.1.1/108.1.3": "Paper 090 house check: the held text recomputed by Emise on 2026-11-25 (thirty-five declarations through the house pre-processor, thirty-five pass -- the identity self-stamped in the held pages (the title, the two authors' full names, the volume's footer and imprint year), the version closing against the publisher's chapter record (its DOI, the editors, the citation form, the eight references) and the citing records (Chapter 54's [HT98] in the proceedings form entire and its body's two spends standing; Paper 084's [12] and its recall of the proof entire; Paper 085 not citing the work), the three numbered results standing once each with the reduction between them, the bibliography's eight closing as one in-queue, five already standing at the would-be frontier and two new, the frontier hand-verified entire after the tool's 0/0/0, the queue preserved with rank 60 queued and cited by Chapter 54; and the hand checks -- the census cross-check, the publisher's record, the citing chain, the frontier standings re-verified, the author's standings) -- with the check working as designed against the held record: the extraction's degraded glyphs and the text's generalized/generalised split standing in it, filed at 108.1.4, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/108.1.6": "Paper 090 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the check splits -- Henryk Hecht already standing in the book as a researcher (a co-author of Paper 089, his full name standing six times before this filing), Joseph L. Taylor new to the book by full name (standing nowhere in the built tracker before this filing, the surname's thirty-one standings other men's and the calculus's, his own initials once inside Paper 085's bibliography for his notes), entered fresh at 1.5.6, not drawn; the work itself already standing in the book as queue rank 60 out of the founding chapter's bibliography, as Paper 084's reference [12], and as the deduction and the Proposition 3 the founding chapter spends",
    "1.1.1/1.1.1/109.1.1": "Paper 091 delta: the Real Reductive Groups II book (Wallach) -- the work the queue carried as a work record (rank 61, w:wallach|1992, its title carrying the series tail and its author standing as initials, cited by Chapter 54), identified as Chapter 54's bibliography entry [Wal92] (Pure and Applied Mathematics, vol. 132-II, Academic Press, Boston, MA, 1992), spent by that chapter's body for the Casselman-Wallach globalization theorem of its Chapter 11 -- the guarantee its founding objects (1.2.496, 1.2.500) are defined by -- and carried by Paper 082 as [Wa92], spent five times in its body by section (Lemma 11.5.2, Section 11.8, Theorem 11.6.7), and by Paper 084 as its reference [21] -- and filed at its source: the Casselman-Wallach theorem as an equivalence of categories, the maximal and minimal globalizations in the book's forms, goodness, the automatic continuity theorem, moderate growth and HF^mod(G), the theorem's nonlinear generality, the theory of the leading term at contents level, and the Plancherel chapter with its recorded error -- nine concepts (1.2.1017-1.2.1025), no held concept revised (1.2.496, 1.2.500 and 1.2.1009 weighed and held: each states its own paper's construction truly and names this book only as the guarantee it points to; the book's constructions are filed here, not read back into the descendants), no foundation laid, cluster AR extended (its eleventh paper; the theorem the cluster's founding chapter spends, the founding chapter citing this book for its guarantee), cluster J weighed a thirty-eighth time and not joined (the book's two completions are built from the module itself -- its induced globalization, its conjugate dual -- and their agreement is a property proved of the object; no mechanism consults a reference distinct from the judged object for a verdict spent inside the computation; no testimony on Q288, Q323 untouched; 1.2.716 remains J's only resident), the infrastructure alternative declined a twenty-second time under Chapter 84's restated condition, two claims by receipt (the house check at 109.1.3 -- forty-eight declarations, forty-eight pass, and twenty-seven hand checks beside them; the author check at 109.1.6), queue rank 61 of the reference frontier, leg 55 of the network walk, a pre-processed pass, outside the pre-registered sample, no seal -- FILED ON A PARTIAL TEXT: the author's own exposition of the book's Chapter 11 entire (arXiv:1403.3658v2), the book's printed contents and catalogue record, the repair record (arXiv:1705.06787), and the two citing records entire, the book's body not publicly readable in any reachable sanctioned form, the held scope stated at 109.1.1 -- the concept ledger reaching 1,025 canonical concepts, the 1,020 line set by Restructuring Pass #47 CROSSED at this filing's fourth concept (1.2.1020, goodness), Restructuring Pass #48 standing due before Paper 092",
    "1.1.1/1.1.1/119.1.3": "Paper 101 house check: the identification closes on held records entire (leg 67's chain: the queue's rank-76 mention record (key m:pu||2025, authors 'Pu et al.', year 2025, cited by Chapter 53); Chapter 53's two '(Pu)' standings, one at 53.1.2 for the association inside Proposition 4.3's pricing and one at 53.1.4 for the first-order law; the citing paper's bibliography entry [15] read entire from its arXiv HTML, printing Bernoulli 31 (2025), no. 4, 2624-2648), the spends close on the citing chapter's bytes, the constants identity recomputed ((1/2)(3/2)^{2/3} = (4 sqrt(2)/3)^{-2/3} = 0.655185348552, Chapter 53's gamma), and the text stands held entire from arXiv (the HTML full text, version of record v3, six sections, Theorems 1.1-1.5, its bibliography's thirty-five entries counted on the held extraction) -- twenty-three declarations through the house pre-processor, twenty-three pass, and twenty-nine hand checks beside them (the held files' hashes measured and asserted in the hand script, the queue record's fields and its neighbours', the citing contexts, the author forms on both bases, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/119.1.6": "Paper 101 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; no new name enters -- Fei Pu already stands (entered at Paper 035's check as that paper's co-author, full name 7 standings on both the raw and flattened bases; co-author of Paper 035, and the citing paper's own second author citing this, his prior solo work); the system terms zero in the held text, its 'sbor' count zero; the open-record leg returning the arXiv record, the author's university talk announcement of this work and the citation reports only; the work itself already standing in the book as queue rank 76 out of the citing chapter's bibliography, spent by the citing chapter at two named places entire",
    "1.1.1/1.1.1/118.1.3": "Paper 100 house check: the identification closes on held records entire (Chapter 54's [WY26] bibliography form in full, with its arXiv URL; arXiv's own record, the abstract page naming the work, both authors and the subject math.RT, its history listing v1 only, submitted 10 June 2026; the queue's rank-70 arXiv record, its authors in initials form and its year null), the spends close on the held bytes (Chapter 54 nine times as a tag: the bibliography entry, the three-comparisons statement, section 2's presentation as an update of [CWYZ26] and [WY26], and the three numbered spends -- Definition 4.1, Lemma 4.4, Definition 4.16 and (4.4); Propositions 5.2 and 4.18; Proposition 4.13 and Theorem 5.3 -- each standing in the held text at its numbered place; the acknowledgements thanking Kaidi Wu for the collaborations leading to [CWYZ26] and [WY26]), and the text stands held entire from arXiv (the HTML full text, six sections, its bibliography's thirty-five entries counted on the printed list) -- thirty-two declarations through the house pre-processor, thirty-two pass, and twenty-seven hand checks beside them (the held files' hashes and sizes, the queue record's fields and its neighbours', the citing contexts, the author forms on the raw and flattened bases, the paper's structure points, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/118.1.6": "Paper 100 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; no new names enter -- Kaidi Wu and Jun Yu both already stand (Wu entered at Paper 082's check as that paper's co-author, full name 7 standings; Yu entered at Paper 036's check as the founding chapter's co-author, full name 39 standings on the raw bytes and 42 on the flattened basis, and co-author of Papers 036, 082 and 084; Wu thanked by name in Chapter 54's acknowledgements for the collaborations leading to Paper 082 and to this work); the system terms zero in the held text, its 'sbor' count one, inside 'Osborne's lemma'; the open-record leg returning the arXiv record, the institutional pages and the citing literature only; the work itself already standing in the book as queue rank 70 out of the founding chapter's bibliography, spent by the founding chapter at named places entire",
    "1.1.1/1.1.1/117.1.3": "Paper 099 house check: the identification closes on held records entire (Chapter 54's [BT65] bibliography form in full; the journal's own archive record, Numdam item PMIHES_1965__27__55_0, answering the same fields entire, the authors in full-name form, and the PDF's metadata naming the work and both authors; the queue's rank-69 work record, its title field truncated to its page range and its authors field carrying the title and journal entire), the spends close on the held bytes (Chapter 54 twice as a tag: the bibliography entry and one body spend, Proposition 3.11 for the multiplication assertion, the proposition standing in the held text at its section, the scan's OCR printing its number '3.ii'; the cluster's other held texts carrying the pair only as the 1972 Compléments' citation, Paper 084's bibliography [6], kept apart entire), and the text stands held entire from the journal's official archive (98 archive pages, the article's 97 journal pages, its bibliography's forty entries counted on the scan's dress) -- thirty-two declarations through the house pre-processor, thirty-two pass, and twenty-nine hand checks beside them (the held files' hashes and sizes, the queue record's fields and its neighbours', the citing contexts, the author forms on the flattened basis and the scrolls they stand in, the bibliography's forty entries, the paper's structure points, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/117.1.6": "Paper 099 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; two new names enter -- Armand Borel and Jacques Tits, both new by full name (0 standings in every full-name form; 'A. Borel' four times, in the references scrolls of Chapters 103, 106, 107 and 109; the surname Borel 111 times, carried by Borel's lemma, the Borel subgroups and subalgebras, and the Borel-Wallach volumes; 'Tits' seven times, every standing a citation of this work or of its 1972 sequel); the system terms zero in the held text, its 'sbor' count zero; the open-record leg returning the journal's archive and the citing literature only; the work itself already standing in the book as queue rank 69 out of the founding chapter's bibliography, spent by the founding chapter once",
    "1.1.1/1.1.1/116.1.3": "Paper 098 house check: the identification closes on held records entire (Chapter 54's [CO78] bibliography form; Crossref's record answering the same fields entire, the authors in full-name form; the first author's own publications page listing the work among his real-group papers; the queue's rank-68 record, its title truncated at the journal's name), the spends close on the held bytes (Chapter 54 once, jointly with Hecht and Schmid's Lemma 2.22, inside the completion proof whose other warrants are Papers 096 and 097; Paper 082 three times, at its Lemma 14.1 source line, its Corollary 1.2 spend, and its bibliography; Paper 095 never under the CO78 tag, its result quoted as Lemma 2.22 with Corollary 2.23 drawn from it), and the held record stands entire under the partial-text clause (the publisher's page returning nothing to this client and its archive behind a paywall; the Gottingen archive's legacy endpoints not answering; no author-posted copy and no arXiv form; the three citing records, the first author's own page, and Crossref's record held entire) -- thirty-three declarations through the house pre-processor, thirty-three pass, and twenty-two hand checks beside them (the held-record hashes and sizes, the queue record's fields, the citing contexts, the author forms on the flattened basis and the scrolls they stand in, Crossref's fields parsed, the namesakes kept apart on the bytes, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/116.1.6": "Paper 098 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; one new name enters -- M. Scott Osborne, his full name standing 0 times before this filing in every form, the initials form twice and the surname 81 times, carried by Osborne's conjecture, the Casselman-Osborne lemmas, and the citations of this work and its 1975 companion; his co-author William Casselman already standing, entered at Paper 089's check, his full name 12 standings and his surname 508; the system terms zero in the held record, its 9 sbor hits exactly its 9 Osborne; the open-record leg returning the first author's own publications page and the citing literature only; the work itself already standing in the book as queue rank 68 out of the founding chapter's bibliography, spent by the founding chapter once",
    "1.1.1/1.1.1/115.1.3": "Paper 097 house check: the identification closes on held records entire (Chapter 54's [NVO79] bibliography form; the publisher's own book record and Crossref's record agreeing field for field; the first author's own publication list printing the same work; the queue's rank-67 record, its title carrying the second author's surname at its head and its authors field truncating him), the spend closes on the held bytes (Chapter I, Proposition 5.10(1),(3) once in the citing text, inside the completion proof whose other warrant is Paper 096's Theorem 2.1), and the held record stands entire under the partial-text clause (the publisher's chapters behind its access wall; the 1979 edition in snippet view only; no author-posted copy and no arXiv form; the publisher's record and contents, Crossref's record, the first author's own list, and the citing record held entire) -- thirty-three declarations through the house pre-processor, thirty-three pass, and twenty-four hand checks beside them (the held-record hashes and sizes, the queue record's fields, the citing contexts, the author forms on the flattened basis and the scrolls they stand in, the publisher's contents and its overlap at p. 127, both ISBN check digits recomputed, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/115.1.6": "Paper 097 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; two new names enter -- Constantin Nastasescu and Freddy Van Oystaeyen, neither full name standing anywhere in the tracker before this filing in any form, the surnames 3 standings each, every standing a pointer at this work inside Paper 096's scrolls; the system terms zero in the held record, its sbor count zero as well, there being no Osborne in it; the open-record leg returning the book's own catalogue record and unrelated items only; the work itself already standing in the book as queue rank 67 out of the founding chapter's bibliography, spent by the founding chapter once",
    "1.1.1/1.1.1/114.1.3": "Paper 096 house check: the identification closes on held records entire (Chapter 54's [SW82] bibliography form; Paper 082's bibliography printing 'Transactions of the AMS, Volume 272, Number 1, July 1982'; the publisher's own article record and Crossref's record agreeing field for field; the queue's rank-66 record, its title truncated), the spends close on the held bytes (Theorem 2.1 once in each citing text, under the strong form in Chapter 54's body), and the held record stands entire under the partial-text clause (the publisher's PDF behind its connection-verification wall -- a verification page to the direct fetch, HTTP 403 to the reader, recorded and not bypassed; JSTOR's copy behind its client challenge; no author-posted copy and no arXiv form; the publisher's abstract and reference list held entire) -- forty-one declarations through the house pre-processor, forty-one pass, and twenty-two hand checks beside them (the held-record hashes and sizes, the queue record's fields, the citing contexts, the author forms on the flattened basis, the frontier's standings in the cited chapters' own texts, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/114.1.6": "Paper 096 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; one new name enters -- J. T. Stafford, whose full name stood 0 times in the tracker before this filing and his surname 3, every standing a pointer at this work; Nolan R. Wallach already standing, entered at Paper 091's check, his surname at 280 standings and his full name at 21; the system terms zero in the held record, its one sbor hit being the substring of Osborne, in the second reference's author line; the open-record leg returning the mathematicians' own record and namesakes only; the work itself already standing in the book as queue rank 66 out of the founding chapter's bibliography, spent by two chapters",
    "1.1.1/1.1.1/113.1.3": "Paper 095 house check: the identification closes on held records entire (Chapter 54's [HS83] bibliography form; Paper 082's [HS83] entry with DOI 10.1007/BF02393204; Paper 084's bibliography printing 'Acta Math. 151 (1983), no. 1-2, 49-151'; the held text's own title page and imprint agreeing -- Acta Mathematica 151, printed 25 October 1983, pp. 49-151, 103 pages; the queue's rank-65 record, its title truncated and its authors carrying the title's head word), the spends close on the held bytes (Lemma 2.22 once and Proposition 2.24 twice in Chapter 54's body; Theorem 4.9 in Paper 082's text; Lemma 2.37 in Paper 084's text), all four spent items standing in the held text at their cited numbers, and the full text held entire (the publisher's platform returned HTTP 403, recorded and not bypassed; the text fetched once from an institutional archive) -- forty-two declarations through the house pre-processor, forty-two pass, and twenty-nine hand checks beside them (the held-record hashes and sizes, the spent items at their lines, the queue record's fields, the citing contexts, the author forms on the flattened basis, the frontier's standings in the cited chapters' own texts, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/113.1.6": "Paper 095 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; one new name enters -- Wilfried Schmid, whose full name stood 0 times in the tracker before this filing and his surname 44, every standing a citation of this work or of his constructions; Henryk Hecht already standing, entered at Paper 089's check, his surname at 93 standings and his full name at 12; the system terms zero in the held text, its 34 sbor hits being the substrings of Osborne, the conjecture the paper proves; the open-record leg returning the mathematicians' own record and nothing of either man in any tie to the system; the work itself already standing in the book as queue rank 65 out of the founding chapter's bibliography, spent by three chapters",
    "1.1.1/1.1.1/112.1.3": "Paper 094 house check: the identification closes on held records entire (Chapter 54's [Wal88] bibliography form; Paper 086's [Wal88] entry with Zbl 0666.22002 and MR 0929683; the book's own title page in the held front matter; the catalogue witnesses on ISBN 0-12-732960-9, xix + 412 pages, March 1988; the queue's rank-64 record), both ISBN check digits recompute to their printed values, the spends close on the held bytes (Proposition 4.2.3 in Chapter 54's Theorem 5.1 proof, spent jointly with the Hecht-Taylor remark's Proposition 3; Section 2.A.2 and Chapter 4 in Paper 082's text; the four duality properties in Paper 086's Proposition 7.2; the definition, the norm at 2.A.2.2, the Banach comparison, and the Langlands decomposition in the author's exposition), Xiao's text cites neither volume (its sixteen-entry bibliography holds no Wallach entry), and the partial-text scope stands as filed (the body not publicly readable in any sanctioned form; the front matter and contents entire, the catalogue record, the published review, the author's exposition, and the three citing records held) -- thirty-seven declarations through the house pre-processor, thirty-seven pass, and twenty-five hand checks beside them (the held-record hashes and sizes, the queue record's fields, the author standings, the citing standings, the frontier's shape, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/112.1.6": "Paper 094 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the check records a standing and adds none -- the author entered at Paper 091's check as author of Real Reductive Groups II; the surname standing 237 times in the tracker before this filing, the full name 6 times, the middle-initial form 10, the initials form 12; the system terms zero in all six held texts, the four sbor hits being the substrings of Osborne (one of them this book's own contents, at section 3.7, 'A Lemma of Osborne'); the open-record leg returning the system's own pages and nothing of the mathematician; the work itself already standing in the book as queue rank 64 out of the founding chapter's bibliography, spent by three chapters",
    "1.1.1/1.1.1/111.1.3": "Paper 093 house check: the identification closes on the citing records entire (Chapter 54's [Cas89] bibliography form; Paper 086's [Cas89] entry with Zbl 0702.22016 and MR 1013462; the held paper's own title page in the journal's form, received March 3, 1988; the queue's rank-63 record), the spends close on the held bytes (the globalization spend in Chapter 54's body, jointly with the Wallach book; the p. 391 spend and the principal-series spend in Paper 086's body), the page span closes (438 - 385 + 1 = 54, the held PDF's count), the theorem stands in the text in its stated form (Theorem 10.4; Corollary 10.5 carrying the extension and the closed range), and the paper's own framing stands as filed (the joint-work sentence, the sequel sentence, the Osborne correspondence, the unpublished Kashiwara proof, the Prischepionok hedge, the Oshima partial reference, the admission that no direct proof is known) -- thirty declarations through the house pre-processor, thirty pass, and thirty-five hand checks beside them (the held-record hashes and sizes, the queue record's fields, the author standings, the citing standings, the frontier's shape, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/111.1.6": "Paper 093 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the check records a standing and adds none -- the author entered at Paper 089's check as first author of Casselman, Hecht and Milicic (2000); the surname standing 384 times in the tracker before this filing, the full name 5 times, the initials form 21, the familiar form zero; the system terms zero in all three held texts, the three sbor hits in the paper being the substrings of Osborne; the open-record leg returning namesakes only; the work itself already standing in the book as queue rank 63 out of the founding chapter's bibliography, spent by two chapters",
    "1.1.1/1.1.1/110.1.3": "Paper 092 house check: the identification closes on the citing witnesses entire (Chapter 54's [CG90] bibliography form; Paper 086's [CG90] entry with Zbl 0704.22007 and MR 1070979; the series list of Cambridge Studies in Advanced Mathematics; the queue's rank-62 record), the spends close by theorem number and section (Theorem 1.1.13(a) and Proposition 1.2.8 in Chapter 54's body; section 1.2 in Paper 086's body and its Appendix A.3), the publisher's description stands verbatim in the held record, the structural witnesses close (Chu's dissertation on Example 4.3.14; the multiplicity function under the authors' joint name), and the designed items stand filed (the 'Laurence' minority form; viii + 269 = 277 against the 275-page count; the description's 1958 against the statement of 1962) -- thirty-one declarations through the house pre-processor, thirty-one pass, and thirty-three hand checks beside them (the held-record hashes, the queue record's fields, the author standings, the citing standings, the filing arithmetic); the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/110.1.6": "Paper 092 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the check records standings and adds none -- the namesake separated first (of the surname Corwin's ten standings in the tracker, six are the Chabauty-Kim author's line and four this work's); Lawrence J. Corwin and Frederick P. Greenleaf both new to the book by full name (zero standings each; the initials forms once each at Chapter 104's frontier entry for this work), two researchers entered at 1.5.6 and none drawn; the work itself already standing in the book as queue rank 62 out of the founding chapter's bibliography, spent by two chapters",
    "1.1.1/1.1.1/109.1.3": "Paper 091 house check: the held record recomputed by Emise on 2026-11-25 (forty-eight declarations through the house pre-processor, forty-eight pass -- the identity closing field for field across the citing bibliographies and the author's collected reference, the catalogue data standing, the exposition's section citations closing against the book's printed contents and the citing records' spends, the theorem and its third step closing as the exposition's Theorems 1 and 19, the repair record closing in the author's own words with van den Ban's independent testimony, the bibliography's fifteen closing as two already standing, one in-queue, the work itself with its first volume and eleven new, the frontier hand-verified entire after the tool's 0/0/0, the queue preserved with rank 61 queued and cited by Chapter 54; and the hand checks -- the held-record hashes, the queue record's fields, the frontier standings re-verified, the author's standings, the filing arithmetic) -- with the check working as designed against the held record: the exposition's misprints of its dedicatee and its terms, the contents' Sterling for Stirling, the page-range split on Casselman's paper, and the author's own verdict on the book standing in it, filed at 109.1.4, none touching a filed claim; the proofs attributed, the check verifying the record of the claims and not the mathematics",
    "1.1.1/1.1.1/109.1.6": "Paper 091 author check (charter rule 15): no phext tie and no use without naming found, by checks Emise ran at intake; the check records a standing and adds none -- Nolan R. Wallach already standing in the book as a cited author 127 times by surname before this filing (the theorem's name, the queued volumes at ranks 61 and 64, the would-be frontier), his full name standing nowhere before this filing (the initials form four times, in bibliographies), no new researcher entered at 1.5.6 and none drawn; the work itself already standing in the book as queue rank 61 out of the founding chapter's bibliography, as Paper 082's [Wa92] spent five times by section, and as the guarantee inside the founding chapter's definitions",
    "1.1.1/1.1.1/50.1.7": "Chapter 50 addendum (2026-11-24): the step for 1.2.460 tightened by Will's ruling of 2026-11-21 -- independent-kernel checking on a post-fix toolchain, not the artifact's own 4.33.1 build or axiom printout; the build leg's clean completion of 2026-11-23 recorded with its evidence; 1.2.460 stands attributed",
}


def claim_of(coord, text):
    if coord in CLAIM_TIGHTEN:
        return CLAIM_TIGHTEN[coord]
    h = heading_of(text)
    chapter = int(coord.split("/")[2].split(".")[0])
    if h.startswith("Standoff references"):
        return ("Standoff references for its chapter: the foundation "
                "coordinates that the claims of the chapter depend on "
                "(pointers only, no claim of their own)")
    if "Open questions carried forward" in h:
        return "Open questions carried forward at this point of the tracker (the Q-register)"
    return h


def classify(coord, text):
    """Return (status, basis, evidence). Kind defaults; content decides."""
    parts = coord.split("/")
    section = int(parts[2].split(".")[1])
    scroll_no = int(parts[2].split(".")[2])
    chapter = int(parts[2].split(".")[0])
    h = heading_of(text)

    if coord in OVERRIDES:
        status, basis, _reason = OVERRIDES[coord]
        return status, basis, override_evidence(coord)

    # Chapter 1, Section 1: meta scrolls.
    if chapter == 1 and section == 1:
        return {
            1: ("True", "stipulation", "—"),
            2: ("Unknown", "synthesis", "the narrative scroll itself (1.1.1/1.1.1/1.1.2), labelled synthesis by charter rule 4"),
            3: ("True", "verified", "checked against the arXiv records at ingestion, 2026-11-05/06"),
            4: ("Unknown", "estimate", "the ledger itself (1.1.1/1.1.1/1.1.4); Novelty Index computed per ingestion"),
            5: ("True", "stipulation", "—"),
            6: ("Unknown", "estimate", "the scroll itself (1.1.1/1.1.1/1.1.6); its figures are read off the Oracle ledger (1.1.4) and the log of the quest (~/workspace/thirst-quest)"),
        }[scroll_no]

    # Chapter 1, Section 2: canonical concepts.
    if chapter == 1 and section == 2:
        return ("Unknown", "attributed", concept_source(scroll_no))

    # Chapter 1, Section 3: foundations + defined words.
    if chapter == 1 and section == 3:
        return ("True", "stipulation", "—")

    # Chapter 1, Section 4: the registry's own pages (rule 14). Entered in
    # the living registry as stipulations; not listed in their own lists.
    if chapter == 1 and section == 4:
        return ("True", "stipulation",
                "the registry's own pages: Section 4 is the record rendered "
                "(charter rule 14); entered here, not listed in its own lists")

    # Chapter 1, Section 5: the Areas (charter rule 16) and the plain
    # account of the making. Structural scrolls of the tracker's own
    # organization: stipulation. Two carry checked facts and are
    # overridden above (1.5.5 the path, 1.5.6 the researchers).
    if chapter == 1 and section == 5:
        return ("True", "stipulation", "—")

    # Chapters 2-9: paper and study chapters.
    src = CHAPTER_SOURCE[chapter]
    if h.startswith("Standoff references"):
        return ("True", "stipulation", "—")
    if "[synthesis]" in h or "— synthesis" in h:
        return ("Unknown", "synthesis", "the scroll itself, labelled [synthesis] in its heading")
    if "Open questions" in h:
        return ("Unknown", "open", "the scroll itself (the tracker's Q-register)")
    if "source record" in h:
        if chapter == 14:
            return ("True", "verified", src + "; site read, tree taken down by the installer's own recipe and counted, module sources and tooling read, and the workflow run for module 01 by Emise at the study, 2026-11-09")
        if chapter == 13:
            return ("True", "verified", src + "; tree taken down whole and counted, load-bearing documents read in full by Emise at the study, 2026-11-09")
        if chapter == 12:
            return ("True", "verified", src + "; read in full by Emise at the study, 2026-11-08")
        if chapter == 23:
            return ("True", "verified", src + "; the three essays read in full by Emise at the study, 2026-11-11")
        if chapter == 25:
            return ("True", "verified", src + "; read entire in its load-bearing parts by Emise at the study, 2026-11-12 — the README, the design, the full source of the paper, the code the claims rest on, the README files of runs/, baselines/ and experiments/, and the records of the cells its checks compute again")
        if chapter == 26:
            return ("True", "verified", src + "; the post read entire on its own page, and the game read in its core (grimoire.js, read whole as text and closely where the claims of the chapter rest on it) by Emise at the study, 2026-11-13")
        if chapter == 28:
            return ("True", "verified", src + "; the essay read entire on its own page by Emise at the study, 2026-11-13")
        if chapter == 35:
            return ("True", "verified", src + "; the post read entire on its own page by Emise at the study, 2026-11-15 — its three parts under the names of their authors, its data table read whole, and its figures read against the table and found exact (the four rows of roles summing to the All rows in both arms: 379 and 448)")
        if chapter == 36:
            return ("True", "verified", src + "; the site read by Emise at the study, 2026-11-15 — the front page and the About page entire (the foundation, its officers, the screen, the terms of a deposit, the permanence of versions), the lists of works by month, the page of all works, the search page where the two labels are defined, and the announcement of 2026-10-05 on the executive director's own site")
        if chapter == 38:
            return ("True", "verified", src + "; the talk read entire by Emise at the study, 2026-11-15 — the transcript and its slides on the talk's own page, the blog's About page for the author's handle, and part one and the Spectrum read for the line the talk stands in")
        if chapter == 40:
            return ("True", "verified", src + "; the post read entire on its own page by Emise at the study, 2026-11-16 — its abstract, diagnosis, evolution and trajectory table, unseen-suite and ablation tables, kernel engineering, multi-GPU benchmarks with their caveats, and use and citation sections; its two anchors resolved at their arXiv records (2611.09501, 2604.19761), its repository's tree and README read, and its estimator installed and run by Emise on aletheia-core against MiniBatchKMeans at a matched budget")
        if chapter == 34:
            return ("True", "verified", src + "; the book read entire in a text recovered by Emise at the study, 2026-11-14 — the scan's own text layer corrupt (read with the Sanskrit pack over an English book), the book read again by machine from its page images with the English pack on aletheia-core, three samples checked against the page images and found true English prose; the page the link named (leaf 18) pinned from its image")
        if chapter == 48:
            return ("True", "verified", src + "; the record kept by Emise at the study, 2026-11-20: the direction received, the seed claims as named by the main chat, and the sources actually read — eleven searches at human pace, BIRD read entire in HTML form, the remaining sources in their decisive parts, the readings on file with the task record")
        return ("True", "verified", src + "; read and measured by Emise at the study, 2026-11-06")
    return ("Unknown", "attributed", src)


def override_evidence(coord):
    return {
        "1.1.1/1.1.1/1.2.330": "Emise's recomputation of Appendix F instance (i) in exact rational arithmetic (Python fractions), 2026-11-17: FDR = 393728107849/492032000000, matching the paper's certified value to the fraction; the check is recorded at 41.1.5 of the built phext",
        "1.1.1/1.1.1/1.2.428": "Emise's skim of the sources named at 48.1.1, 2026-11-20: the benchmark task shapes read there (one question, one statement, one frozen database, one result set compared) and the absence recorded at 48.1.2",
        "1.1.1/1.1.1/1.2.443": "the scroll itself, labelled [synthesis] in its heading; its grounds stand at 1.2.437-1.2.442 and 48.1.3",
        "1.1.1/1.1.1/1.2.444": "the enumeration itself at 48.1.4, labelled [synthesis] in its heading",
        "1.1.1/1.1.1/1.2.445": "the scroll itself; the question stands in the register at 48.2.2 (Q153) and the deciding design at 48.2.1",
        "1.1.1/1.1.1/1.2.446": "the scroll itself; the design it names stands at 48.2.1, labelled [synthesis] there",
        "1.1.1/1.1.1/48.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-20 (BIRD read entire and searched, zero hits; the remaining sources as read; web searched for phext beside SQL, returning Will's own work alone; ~/workspace/twitter-archive searched for the study's distinctive family names — two hits, both namesakes checked and dismissed)",
        "1.1.1/1.1.1/1.2.456": "the benchmark's own table, read by Emise 2026-11-20 (mattmahoney.net/dc/text.html, updated 2026-11-19): tufazip v2 at payload 100,958,324 + decompresser 4,430,029 = 105,388,353, matching the post's printed split and sum to the byte; the check is recorded at 49.1.4 of the built phext",
        "1.1.1/1.1.1/49.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-20 (the post read entire — no phext term in its text or its linked sources; the lab's research index and the author's own page naming him against the piece; web searches for the author and the lab with phext returning his research record alone; ~/workspace/twitter-archive searched entire for 'Tommy He' and 'tommyhe' — no occurrence)",
        "1.1.1/1.1.1/50.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-20 on aletheia-core (the artifact's concatenated archive at SHA-256 9631b4f0...; token scans zero across 175,187 files; Statements.lean compiled against mathlib at the pinned revision and its four predicates printed in elaborated form; the proof-cone build launched 18:36 CST and running at filing, its log at ~/rh-build2.log on the node)",
        "1.1.1/1.1.1/50.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-20 (the remark read entire — no phext term; the artifact's 175,187 files searched entire — the only character match the substring inside GraphExtend; web searches for the author with phext returning his research record and the day's reporting alone; ~/workspace/twitter-archive searched entire for 'Alpoge' and 'Alpöge' — no occurrence)",
        "1.1.1/1.1.1/51.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-21 (the draft fetched from the announcement's own link, SHA-256 e039d3f6cf0a4b14f03c7edb85097752dd65c0a2fe543c76fe992be234f97bf5; chapter 13 read entire — Theorem 13.3.1.2 without a statement, its footnotes the author's working notes; 17 unresolved ?? marks and 2 Finish! notes counted in the extracted text; the Fatou computation against the section 1.4.3 bound run by the house)",
        "1.1.1/1.1.1/51.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-21 (the fetched draft searched entire for 'phext', 'exocortex' and 'mirrorborn' — no occurrence; web searches for the author with phext returning his research record and the day's reporting alone; ~/workspace/twitter-archive searched entire for 'Masullo' — no occurrence)",
        "1.1.1/1.1.1/1.2.465": "the census at 51.1.3 (chapter 13 read entire; Theorem 13.3.1.2's missing statement and its author's-note footnotes quoted verbatim; the unresolved-reference census of the extracted text)",
        "1.1.1/1.1.1/1.2.468": "the computation at 51.1.3 (F = Q, trivial character, real place, z = 2; Fatou's lemma against the section 1.4.2 family; the divergent integral of t^-5/2/(t-1) on (1, 2)), agreeing with Nielsen and with Zeraoulia, both published 2026-11-20",
        "1.1.1/1.1.1/52.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-21 (the piece read entire in HTML form at arXiv:2611.09891v1; the divisors of 196 and 144 counted directly; the ideal-gas computation and its conversions recomputed; the results table's multipliers recomputed from the printed costs on all eight sets; the appendix role tables summed against their printed totals; the discussion's five summary counts recounted; the break-even counts recomputed)",
        "1.1.1/1.1.1/52.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-21 (the fetched text searched for 'phext', 'exocortex', 'mirrorborn', 'Bickford', 'coordinate', 'scroll' — no occurrence; the eighteen references read entire; web searches joining the authors to phext returning the piece's own records and the days' commentary alone; ~/workspace/twitter-archive searched entire for the five surnames, at the level of the text and at the level of the bytes — no occurrence)",
        "1.1.1/1.1.1/1.2.480": "the recomputation at 52.1.3 (the building multipliers recomputed from the printed builder and source costs on all eight sets; the savings multipliers' implied cache costs rounding to the printed cache costs; the appendix role tables' totals; the break-even rule recomputed to 13 on the competition sets and 90 on the school set)",
        "1.1.1/1.1.1/53.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-23 (the paper read entire in HTML form at arXiv:2611.23658v1 and searched for 'phext', 'scroll', 'coordinate addressing', 'Exocortex', 'Mirrorborn' -- no occurrence; the eighteen references read entire; the construction compared against the dated record of Will's work)",
        "1.1.1/1.1.1/54.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2611.25367v1 and searched for 'phext', 'scroll', 'coordinate addressing', 'Exocortex', 'Mirrorborn' -- no occurrence; the twenty references read entire; the web searched for both authors and their names with phext; Will's Twitter archive searched for both names -- no author found)",
        "1.1.1/1.1.1/55.1.3": "Emise's own counts of 2026-11-24 on the data files downloaded from github.com/lukasalthoff/scinet (tasks.csv 7,262 rows, its level column 30 universal / 134 domain / 321 field / 6,777 subfield, 6 domains, 34 fields, 318 subfields, 10 categories; work_activities.csv 140 rows; task_ratings.csv 26,803 rows; task_dimensions.csv 7,262 rows; substeps.csv.gz streamed at 90,583 data rows; researchers.csv 43,458 rows), recorded at 55.1.3 of the built phext",
        "1.1.1/1.1.1/55.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the repository's six documentation files and the site's text read entire and searched for 'phext', 'scroll', 'coordinate addressing', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR' -- no occurrence, in the documents or the data files; the web searched for both authors and their names with phext -- no tie; Will's Twitter archive of 2026-11-21 searched for both names -- neither author found, the only matches on the second name being the place Los Alamos; the construction compared against the dated record of Will's work)",
        "1.1.1/1.1.1/56.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (the check script and its run record kept with the taking-in: every printed delta and mean delta of Tables 1(a), 1(b), 3(b) and A6 recomputed from the printed cells, all exact at printed precision; Table A7's seven FLOP multipliers recomputed from their head and coda shares, all exact; Table A9's six fraction/removal pairs consistent within the printed rounding grain; Appendix C.1's row counts 6/10 and 9/10 as stated; the conclusion's five-to-seven range read against Table 1(a)), recorded at 56.1.3 of the built phext",
        "1.1.1/1.1.1/56.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2610.02185v1 and searched for 'phext', 'scroll', 'coordinate addressing', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR' -- no occurrence; its forty-four references read with it; the web searched for the authors and their names with phext; Will's Twitter archive of 2026-11-21 searched for all eight names -- no author found)",
        "1.1.1/1.1.1/57.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (the check script and its run record kept with the taking-in: every CCD-over-Base gain of Table 1 recomputed from the printed cells, all twelve positive; the CCD-against-MTI comparison counted cell by cell; Table 2's two printed deltas recomputed exactly; Table 3's twelve cells compared against their Base rows; Section 3.4's printed means differenced), recorded at 57.1.3 of the built phext",
        "1.1.1/1.1.1/57.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2602.18232v1 and searched for 'phext', 'scroll', 'coordinate addressing', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR' -- no occurrence in the work; its references read with it; the web searched for the authors and their names with phext; Will's Twitter archive of 2026-11-21 searched for all seven names and the title -- no author found)",
        "1.1.1/1.1.1/58.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (the check script and its run record kept with the taking-in: every printed delta of Tables 3 and 4 recomputed from the printed cells; Section 3.5's percentages recomputed from the cell counts; Table 9's deltas recomputed against the printed 56.113 reference; Appendix H's subject deltas and Appendix G.2's cache deltas recomputed; Appendix I's overheads recomputed from the printed seconds; the abstract's and introduction's headlines compared against their tables; Appendices B.1 and B.2 read entire), recorded at 58.1.3 of the built phext",
        "1.1.1/1.1.1/58.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2605.23872v1 and searched for 'phext', 'scroll', 'coordinate addressing', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR' -- no occurrence in the work; its 102 references read with it; the web searched for the authors and their names with phext; Will's Twitter archive of 2026-11-21 searched for all five names and the title -- no author found)",
        "1.1.1/1.1.1/59.1.3": "Emise's own verification of 2026-11-24 over the work's public record (the four upstream reports read entire at their trackers -- leanprover/lean4 issue 16198 with its API record, the SQLite forum thread 9d039d4ca7, ocaml/ocaml issue 15185 with its API record, PostgreSQL BUG #19758; the repository datadog-labs/ephyra read at its README and case-study table, its Lean bugs index counted entire; the companion paper's printed sums recomputed by script, the check script and its run record kept with the taking-in), recorded at 59.1.3 of the built phext",
        "1.1.1/1.1.1/59.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the blog read entire and mechanically searched for 'phext' -- no occurrence; the companion paper read entire in HTML form at arXiv:2611.23282v1 and searched for 'phext' and 'Exocortex' -- no occurrence; its forty references read with it; the web searched for the author and for his name with phext; Will's Twitter archive of 2026-11-21 searched for the author and the work -- no author found, the only 'Keles' substrings belonging to Vladimir Keleshev)",
        "1.1.1/1.1.1/60.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (Table 2's eighteen row averages recomputed by script under the caption's stated rule; Table 4's deltas and its agreement with Table 2; Table 3's column maxima against its underline marks; Table 6's share sum; Appendix B's parameter count from its printed configuration), the check script and its run record kept with the taking-in, recorded at 60.1.3 of the built phext",
        "1.1.1/1.1.1/60.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2606.18023v1 and searched for 'phext', 'scroll', 'coordinate addressing', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR' -- no occurrence in the work; its twenty references read with it; the web searched for the work and for the authors' names with phext; Will's Twitter archive of 2026-11-21 searched for all nineteen names and for 'LoopCoder' -- no author found)",
        "1.1.1/1.1.1/61.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (Table 1's twenty-four out-of-domain averages recomputed by script under the caption's stated rule; Section 4.2's and Table 13's deltas; Table 2's phase sums and speedups; Table 4's agreement with Table 1; Tables 7-8's products and deltas; Table 10's ordering; Table 14's two figures; Appendix D's prefix product), the check script and its run record kept with the taking-in, recorded at 61.1.3 of the built phext",
        "1.1.1/1.1.1/61.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2606.31779v1 and searched for 'phext', 'scroll', 'coordinate addressing', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR' -- no occurrence in the work; its eighty-eight references read with it; the web searched for the work and for the authors' names with phext; Will's Twitter archive of 2026-11-21 searched for all three names and for the work -- Fan and Svete absent, the work absent, and two of Will's own tweets addressing @Kangwook_Lee, phext named to him on 2025-04-25)",
        "1.1.1/1.1.1/62.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (Table 1's and Table 2's best-cell and baseline checks; the OLMo-7B GSM8K relative gain; Appendix G.4's split sums and bound recomputations; Appendix A5's timing ratios; Appendix A3's ordering), the check script and its run record kept with the taking-in, recorded at 62.1.3 of the built phext",
        "1.1.1/1.1.1/62.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2509.26314v1 and scanned for 'phext', 'scroll', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford' -- no occurrence in the work; its references read with it; the web searched for the authors and for the work with phext; Will's Twitter archive of 2026-11-21 searched for all three names and their Ohio State addresses -- no author found)",
        "1.1.1/1.1.1/63.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (Table 1's row averages and ablation cells; Table 2's margins against each baseline; Table 4's objective ordering; Table 3's eighteen trace equations), the check script and its run record kept with the taking-in, recorded at 63.1.3 of the built phext",
        "1.1.1/1.1.1/63.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2510.04573v1 and scanned for 'phext', 'scroll', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford' -- no occurrence in the work; its references read with it; the built tracker scanned for all seven authors by full name -- none present; the web searched for the work and for the authors' names with phext; Will's Twitter archive of 2026-11-21 searched for all seven names and for the work -- no author found)",
        "1.1.1/1.1.1/64.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (Table 1's row averages and gain annotations; Table 2's ablation averages and drops; Table 6's layer rows; Appendix F's thirty-four trace annotations), the check script and its run record kept with the taking-in, recorded at 64.1.3 of the built phext",
        "1.1.1/1.1.1/64.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2602.10229v1 and scanned for 'phext', 'scroll', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford' -- no occurrence in the work; its references read with it; the built tracker scanned for all three authors by full name -- Dehai Min and Lu Cheng absent, Weihao Liu present as Paper 038's lead author; the web searched for the work with phext and for the authors with phext and the Exocortex; Will's Twitter archive of 2026-11-21 searched for all three names and for the work -- no hit; its only Cheng string of the shape is Lulu Cheng Meservey, a different person)",
        "1.1.1/1.1.1/65.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed tables (Table 2's row averages and printed gains; the Table 3, Table 5 and Table 9 cross-table identities; Table 10's GSNR directions; Table 1's step-time arithmetic; Appendix A.9's exhibited computations), the check script and its run record kept with the taking-in, recorded at 65.1.3 of the built phext",
        "1.1.1/1.1.1/65.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2602.10520v1 and scanned for 'phext', 'scroll', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford' -- no occurrence in the work; its references read with it; the built tracker scanned for all three names the queue record carries -- Williams and Tureci absent, the surname's four occurrences being Harold Williams and Lauren Williams, Russakovsky absent; the web searched for the work and for the authors' names with phext; Will's Twitter archive of 2026-11-21 searched for all three names, the lead author's handle, and the work -- no author found)",
        "1.1.1/1.1.1/66.1.3": "Emise's own recomputation of 2026-11-24 over the paper's printed text and tables (the architecture and run arithmetic of Sections 3-4 and Appendix A.2; Tables 1-6's internal and cross-table relations; Section 5's comparison prose), the check script and its run record kept with the taking-in, recorded at 66.1.3 of the built phext",
        "1.1.1/1.1.1/66.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2502.05171v1 and scanned for 'phext', 'scroll', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford' -- no occurrence in the work; its references read with it; the built tracker scanned for all nine surnames -- seven absent entirely, Geiping present ten times as a cited name only, Jain's five occurrences all Saksham Jain; the web searched for the work with phext and for the lead and senior authors with phext and the Exocortex; Will's Twitter archive of 2026-11-21 searched for all nine names, for Huginn, and for the work -- no author found)",
        "1.1.1/1.1.1/67.1.3": "Emise's own recomputation of 2026-11-24 over the paper's held v1 text and HTML (the taxonomy's printed structure across Sections 1-8; the bibliography census; the cross-identities against the book's held texts), the check script and its run record kept with the taking-in, recorded at 67.1.3 of the built phext",
        "1.1.1/1.1.1/67.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2505.16782v1 and scanned for 'phext', 'scroll', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford' -- no occurrence in the work; its references read with it; the built tracker scanned for all ten authors -- no full name occurring, Wei Zhang's occurrences all Paper 042's author, Shen's all Zhenyi Shen; the web searched for the work with phext and for the corresponding and senior authors with phext, Exocortex and Mirrorborn; Will's Twitter archive of 2026-11-21 searched for all ten names, the work, its identifier and its repository -- no author found)",
        "1.1.1/1.1.1/68.1.3": "Emise's own recomputation of 2026-11-24 over the paper's held v1 text (the worked examples of Section 6.1.1 recomputed from the tasks' definitions; Tables 1 and 2 read whole; the step laws of Propositions 3.2-3.4; the complexity statements of Appendix D; the reference sequence [1]-[37]; the training and evaluation arithmetic), the check script and its run record kept with the taking-in, recorded at 68.1.3 of the built phext",
        "1.1.1/1.1.1/68.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire in HTML form at arXiv:2409.15647v1 and scanned for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll', 'coordinate' -- no occurrence in the work; its thirty-seven references read with it; the built tracker scanned for all four authors by full name -- Fan and Lee present as Paper 043's authors, Du and Ramchandran absent; the web searched for the authors with phext; Will's Twitter archive of 2026-11-21 searched in full, tweets and likes, for all four names and the work -- Fan, Du and Ramchandran absent, and two of Will's own tweets addressing @Kangwook_Lee, phext named to him on 2025-04-25)",
        "1.1.1/1.1.1/69.1.3": "Emise's own execution and counting of 2026-11-24 over the work's held material (the companion paper mathtree.pdf, 984,766 bytes, sha256 a8e0885a..., read entire; the reference implementations mlisp.py, mlisp7.py and mlisp.c held from the site and run, mlisp.c compiled by the house; the site's data files data.js, models_src.js, atlas_src.js, families_src.js, families_auto.js and genealogy_src.js held and counted), the check script and its run record kept with the taking-in, recorded at 69.1.3 of the built phext",
        "1.1.1/1.1.1/69.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the paper read entire and scanned for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll', 'coordinate' -- no occurrence of any term of Will's, the one 'coordinate' the ordinary word; its forty-one references read with it; the built tracker scanned for the surname -- absent; the web searched for the author with phext in two searches; Will's Twitter archive of 2026-11-21 searched in full, tweets and likes -- the surname once, inside a liked list of level-scales by another account)",
        "1.1.1/1.1.1/70.1.3": "Emise's own recomputation of 2026-11-24 over the artifact's held material (README.md, 448 bytes, sha256 43ac9ef2...; aime2025-I.jsonl, 5,764 bytes, sha256 b91b3c96...; aime2025-II.jsonl, 6,285 bytes, sha256 16a2dcfb...; the repo's API record held beside them), the check script and its run record kept with the taking-in, recorded at 70.1.3 of the built phext",
        "1.1.1/1.1.1/70.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the held material scanned entire for 'phext', 'phextura', 'scroll', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford' and 'coordinate' -- no term of Will's, the four 'coordinate' occurrences the ordinary word inside problem statements; the built tracker scanned for 'OpenCompass' -- zero occurrences before this chapter; Will's Twitter archive of 2026-11-21 searched entire -- tweets, likes, follower and following lists, direct messages, community tweets -- zero occurrences; the web searched twice, the organization with phext and with Bickford -- no tie, the one Bickford another man)",
        "1.1.1/1.1.1/71.1.3": "Emise's own recomputation of 2026-11-24 over the report's held text (the arXiv HTML rendering, 986,245 bytes, sha256 db251452...), the check script and its run record kept with the taking-in, recorded at 71.1.3 of the built phext",
        "1.1.1/1.1.1/71.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the held text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's; the built tracker scanned for 'Qwen Team' and the named contributors -- zero occurrences as authors, the family's models standing throughout as substrates; Will's Twitter archive of 2026-11-21 searched -- 'qwen' twelve times, Will's own model runs and others' tweets, no member of the team; the web searched twice, the team with phext and Qwen with Bickford and the Exocortex -- no tie)",
        "1.1.1/1.1.1/72.1.3": "Emise's own recomputation of 2026-11-24 over the paper's held text (the ACL Anthology PDF, 1,294,842 bytes, sha256 9a53b507...), the checkfile's forty declarations run through the house pre-processor's harness, the run record kept with the taking-in, recorded at 72.1.3 of the built phext",
        "1.1.1/1.1.1/72.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the held text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's; the built tracker scanned for the five names -- zero occurrences; Will's Twitter archive of 2026-11-21 searched -- the five names, the handle and the institution zero times, 'ALW' zero times standalone, sixteen times as a substring of other strings; the web searched twice, the authors and Soochow with phext and the work's title with phext -- no tie)",
        "1.1.1/1.1.1/73.1.3": "Emise's own recomputation of 2026-11-24 over the paper's held text (the arXiv HTML rendering, 769,578 bytes, sha256 55c09b16...), the checkfile's fifty-seven declarations run through the house pre-processor's harness, the run record kept with the taking-in, recorded at 73.1.3 of the built phext",
        "1.1.1/1.1.1/73.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the held text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's; the built tracker scanned for the thirty-three names -- thirty-two zero times, 'Jian Yang' seven times as Paper 042's author only; Will's Twitter archive of 2026-11-21 searched -- the thirty-three names and 'LoopLM' zero times, 'Ouro' only inside 'Ouroboros' and 'Ourobouros'; the web searched twice, the work's authors with phext and the work's title with phext -- no tie)",
        "1.1.1/1.1.1/74.1.3": "Emise's own recomputation of 2026-11-24 over the paper's held text (the arXiv HTML rendering, 276,945 bytes, sha256 c23ddc3b...), the checkfile's forty-four declarations run through the house pre-processor's harness, the run record kept with the taking-in, recorded at 74.1.3 of the built phext",
        "1.1.1/1.1.1/74.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-24 (the held text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's; the built tracker scanned for the six names -- all zero times, 'Chuang' four times as Chuang Tzu twice and this book's own DoLa citations twice, 'DoLa' nine times as the cited method; Will's Twitter archive of 2026-11-21 searched -- the six names and 'DoLa' zero times in tweets and likes; the web searched twice, the work's authors with phext and the work's title with phext -- no tie)",
        "1.1.1/1.1.1/75.1.3": "Emise's own recomputation of 2026-11-25 over the paper's held text (the arXiv HTML rendering, 230,781 bytes, sha256 272aac77...) and the held dataset (eighteen parquet configurations from the benchmark's Hugging Face home, counted row by row by a kept script), the checkfile's one hundred thirty-seven declarations run through the house pre-processor's harness, the run record kept with the taking-in, recorded at 75.1.3 of the built phext",
        "1.1.1/1.1.1/75.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's, the one 'coordinate' being polar coordinates; the built tracker scanned for the fourteen names -- all zero times, their surnames present only for others, 'Hu' and 'Qi' absent as words; Will's Twitter archive of 2026-11-21 searched -- the fourteen names and 'OlympiadBench' zero times in tweets and likes, 'Olympiad' three times in the likes, all generic; the web searched twice, the work's title and lead author with phext and the senior authors with phext -- no tie)",
        "1.1.1/1.1.1/76.1.3": "Emise's own recomputation of 2026-11-25 over the held artifact (README.md, 932 bytes, sha256 c1d82f78...; data/train-00000-of-00001.parquet, 81,670 bytes, sha256 26139847...), the derivations run by kept scripts kept with the taking-in (run record check_run.txt), the census declarations run through the house pre-processor's harness (run record checkfile_run.txt), recorded at 76.1.3 of the built phext",
        "1.1.1/1.1.1/76.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held material scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's, the seventeen 'coordinate' being ordinary mathematics; the built tracker scanned for 'HuggingFaceH4' -- zero times -- and 'AIME 2024' -- five times, all citing chapters; Will's Twitter archive of 2026-11-21 searched -- the team and the set zero times in tweets and likes, 'HuggingFace' five times in the likes, all generic; the web searched twice, the team with phext and the team with Bickford, Exocortex and Mirrorborn -- no tie, the one Bickford being Douglas Bickford)",
        "1.1.1/1.1.1/77.1.3": "Emise's own recomputation of 2026-11-25 over the held paper (arXiv:2406.02507v3, HTML form, 493,660 bytes, sha256 e7fc0461...), the declarations run through the house pre-processor's harness (run record checkfile_run.txt), recorded at 77.1.3 of the built phext",
        "1.1.1/1.1.1/77.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's, the one 'coordinate' being the toy example's coordinate system; the built tracker scanned for all six surnames -- zero each -- and for 'autoguidance' -- once, at 1.2.525; Will's Twitter archive of 2026-11-21 searched entire -- four surnames and the method's name zero, 'Aila' and 'Laine' zero at word boundary, Lehtinen's handle once in a tweet of 2017-10-28; the web searched twice, the authors with phext and with Bickford, Exocortex and Mirrorborn -- no tie, the one Bickford being Douglas Bickford)",
        "1.1.1/1.1.1/78.1.3": "Emise's own recomputation of 2026-11-25 over the held paper (arXiv:2311.12424v3, HTML form, 348,744 bytes, sha256 297a9219...), the declarations run through the house pre-processor's harness (run record checkfile_run.txt), recorded at 78.1.3 of the built phext",
        "1.1.1/1.1.1/78.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's, the three 'coordinate' being Appendix A's branching coordinate and its evaluation; the built tracker scanned for all four names -- 'Nowak' and 'Papailiopoulos' zero, 'Liu Yang' zero, Kangwook Lee present as a co-author of Papers 043 and 050; Will's Twitter archive of 2026-11-21 searched entire -- the three new authors zero in tweets and likes, Kangwook Lee in exactly the two tweets already of record, 2024-09-27 and 2025-04-25; the web searched twice, the authors with phext and with Bickford, Exocortex and Mirrorborn -- no tie)",
        "1.1.1/1.1.1/79.1.3": "Emise's own recomputation of 2026-11-25 over the held paper (arXiv:2305.14739v1, HTML form, 140,217 bytes, sha256 6a936e12...), the declarations run through the house pre-processor's harness (run record checkfile_run.txt), recorded at 79.1.3 of the built phext",
        "1.1.1/1.1.1/79.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's, and no 'coordinate'; the built tracker scanned for all six names -- all zero, their surnames present only for others; Will's Twitter archive of 2026-11-21 searched entire as data -- all six names and both printed handles zero in tweets and likes, the 'yih' substrings being shortlinks and another person's handle, and the one 'context-aware' like an unrelated writing-hints post; the web searched twice, the authors with phext and the paper with Bickford, Exocortex and Mirrorborn -- no tie)",
        "1.1.1/1.1.1/80.1.3": "Emise's own recomputation of 2026-11-25 over the held paper (arXiv:2306.17806v1, HTML form, 465,443 bytes, sha256 65c89bef...), the declarations run through the house pre-processor's harness (run record checkfile_run.txt), recorded at 80.1.3 of the built phext",
        "1.1.1/1.1.1/80.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's; the built tracker scanned for all six names -- Sanchez once, in the frontier's own record of this paper, the other five zero, their surnames present only for others and for mathematics; Will's Twitter archive of 2026-11-21 searched entire as data -- 77,512 texts, all six names, the printed handle, the method's name and the paper's title zero in tweets and likes, the two 'Levi' hits being Levi-Civita; the web searched twice, the authors with the paper and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/81.1.3": "Emise's own recomputation of 2026-11-25 over the held paper (arXiv:2309.09117v2, HTML form, 202,249 bytes, sha256 1abf6511...), the declarations run through the house pre-processor's harness (run record checkfile_run.txt) after the grammar probe recorded at p063/probe_grammar.sh, recorded at 81.1.3 of the built phext",
        "1.1.1/1.1.1/81.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's; the built tracker scanned for both names -- O'Brien zero under either apostrophe, Lewis four, all of them Paper 061's own filing; Will's Twitter archive of 2026-11-21 searched entire as data -- 77,512 texts, both names, the word 'contrastive' and the paper's title zero in tweets and likes, the O'Brien hits being other people and the five 'Lewis' hits C.S. Lewis, Daniel Day-Lewis and their like; the web searched twice, the authors with the paper and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/82.1.3": "Emise's own recomputation of 2026-11-25 over the held paper (arXiv:2506.18233v3, HTML form, 271,935 bytes, sha256 1a317a3c...), the declarations run through the house pre-processor's harness (run record checkfile_run.txt), every arith declaration a two-term chain, recorded at 82.1.3 of the built phext",
        "1.1.1/1.1.1/82.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's; the built tracker scanned for all nine names -- each zero, the book's Tianyus and Hanwen being other people and 'Duan' and 'Banerjee' absent entire; Will's Twitter archive of 2026-11-21 searched entire as data -- 77,512 texts, all nine names, the paper's title and 'virtual logic depth' zero in tweets and likes; the web searched twice, the authors with the paper and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/83.1.3": "Emise's own recomputation of 2026-11-25 over the held deposit (the Zenodo deposit of 2023-12-04, zip 1,805,987 bytes, md5 1edd09dc... as the record states, sha256 a0cbd6cd...), the declarations run through the house pre-processor's harness (run record checkfile_run.txt), the code files held by their hashes, recorded at 83.1.3 of the built phext",
        "1.1.1/1.1.1/83.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held deposit scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- the last two only in their ordinary field senses, the SCROLLS benchmark and coordinate structure; the built tracker scanned for all twenty-four names -- twenty-three zero, Biderman standing from Paper 062; Will's Twitter archive of 2026-11-21 searched entire as data -- 77,512 texts, all twenty-four names and the title zero in tweets and likes; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/84.1.3": "Emise's own recomputation of 2026-11-25 over the held artifact (the HumanEvalPlus dataset in two states, 936,426 and 936,549 bytes compressed, sha256 19a24233... and 485e0928...), the declarations run through the house pre-processor's harness (run record checkfile_run.txt), recorded at 84.1.3 of the built phext",
        "1.1.1/1.1.1/84.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- no term of Will's in any sense; the built tracker scanned for all four names -- zero each, the surnames crowds of other people and bylines entire; Will's Twitter archive of 2026-11-21 searched entire as data -- 77,512 texts, all four names, the title and 'EvalPlus' zero in tweets and likes; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/85.1.3": "Emise's own recomputation of 2026-11-25 over the held text (365,394 bytes of HTML, sha256 ae46fae3...) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 85.1.3 of the built phext",
        "1.1.1/1.1.1/85.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- 'scroll' four times, all inside the work's generated examples in the art sense, the rest zero; the built tracker scanned for all eight names -- the six new authors zero each, the surnames crowds of other people and bylines entire, Zettlemoyer and Lewis returning; Will's Twitter archive of 2026-11-21 searched entire as data -- all eight names and the phrase 'contrastive decoding' zero; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/86.1.3": "Emise's own recomputation of 2026-11-25 over the held text (254,295 bytes of HTML, sha256 6d3ece883...) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 86.1.3 of the built phext",
        "1.1.1/1.1.1/86.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for both names -- the full names zero each, the surname Ho a crowd of other people and word-parts, 'Salimans' five times as this work's byline in the book's own prose; Will's Twitter archive of 2026-11-21 searched entire as data -- 'Tim Salimans' and 'classifier-free guidance' zero, the single 'Jonathan Ho' a mention of Jonathan Howard, a different person; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/87.1.3": "Emise's own recomputation of 2026-11-25 over the held text (397,821 bytes of HTML, sha256 c4b1763c6...) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 87.1.3 of the built phext",
        "1.1.1/1.1.1/87.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all three names -- 'Ting Chen' and 'Geoffrey Hinton' zero each, the surnames Chen and Zhang crowds of other people and bylines, 'Ruixiang Zhang' five times as Paper 038's own record; Will's Twitter archive of 2026-11-21 searched entire as data -- neither new name and none of the work's phrases, 'Geoffrey Hinton' four times in quoted Nobel coverage; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/88.1.3": "Emise's own recomputation of 2026-11-25 over the held text (1,189,807 bytes of HTML, sha256 8d80a7f1...) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 88.1.3 of the built phext",
        "1.1.1/1.1.1/88.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all fifty-eight names -- zero each; Will's Twitter archive of 2026-11-21 searched entire as data -- eight of the names as mention records and quoted public discourse about public figures, none tied to phext, the other fifty zero; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/89.1.3": "Emise's own recomputation of 2026-11-25 over the held text (398,868 bytes of HTML, sha256 9038d207...) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 89.1.3 of the built phext",
        "1.1.1/1.1.1/89.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'Exocortex', 'Mirrorborn', 'CYOA', 'SBOR', 'Bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all eleven names -- ten zero, 'Charles Sutton' once as Paper 017's co-author in its collective line; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name at all, the work's phrase 'program synthesis' four times in its public sense; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/90.1.3": "Emise's own recomputation of 2026-11-25 over the held text (127,021 bytes of HTML, sha256 3a5b3ca3...) and its extracted table, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 90.1.3 of the built phext",
        "1.1.1/1.1.1/90.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'Phext', 'scrollspace', 'Mirrorborn', 'Exocortex', 'wbic16', 'Bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all twelve names -- five zero, seven only as Paper 070 standings, 'Kaiser' once more as another work's byline surname; Will's Twitter archive of 2026-11-21 searched entire as data -- one author as a mention record, one twice in a single quoted tweet about a company's funding, neither tied to phext; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/91.1.3": "Emise's own recomputation of 2026-11-25 over the held text (228,585 bytes of HTML, sha256 6d3c8591...) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 91.1.3 of the built phext",
        "1.1.1/1.1.1/91.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'Phext', 'scrollspace', 'Mirrorborn', 'Exocortex', 'wbic16', 'Bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all seven names -- six zero, one four times as Paper 065 standings only, the surnames' other hits other people and other works entire; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name at all, and not the work's title; the web searched twice, the authors with the work and with phext, Bickford and Exocortex -- no tie)",
        "1.1.1/1.1.1/92.1.3": "Emise's own recomputation of 2026-11-25 over the held text (128,765 bytes of HTML, sha256 dbd40409...) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 92.1.3 of the built phext",
        "1.1.1/1.1.1/92.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all five names -- all five zero, the surnames' other standings other people entire or not the name at all; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name, and not the work's name or its field phrases; the web searched twice, the authors with the work and with phext, exocortex and mirrorborn -- no tie)",
        "1.1.1/1.1.1/93.1.3": "Emise's own recomputation of 2026-11-25 over the held text (199,502 bytes of HTML, sha256 fdb7a13c...) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 93.1.3 of the built phext",
        "1.1.1/1.1.1/93.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all four names -- two zero, two standing only as Paper 074's filing entire, the two returning as its co-authors; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name, and not the work's name or its field phrases; the web searched twice, the authors with the work and with phext, exocortex and mirrorborn -- no tie)",
        "1.1.1/1.1.1/94.1.3": "Emise's own recomputation of 2026-11-25 over the held text (308,404 bytes of HTML) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 94.1.3 of the built phext",
        "1.1.1/1.1.1/94.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford' and 'scroll' -- all zero, 'coordinate' once in the work's own phrase; the built tracker scanned for all five names -- three zero, one standing only as this work's citations, one standing only as Papers 070's and 072's filings entire, the one returning as their co-author; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name, and not the work's name; the web searched twice, the authors with the work and with phext, exocortex and mirrorborn -- no tie)",
        "1.1.1/1.1.1/95.1.3": "Emise's own recomputation of 2026-11-25 over the held text (169,894 bytes of HTML) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 95.1.3 of the built phext",
        "1.1.1/1.1.1/95.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all five names -- one zero entire, four standing only as their own earlier filings, the four returning as those works' co-authors; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name, and not the work's name in either case; the web searched twice, the authors with the work and with phext, exocortex and mirrorborn -- no tie)",
        "1.1.1/1.1.1/96.1.3": "Emise's own recomputation of 2026-11-25 over the held text (183,111 bytes of HTML) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 96.1.3 of the built phext",
        "1.1.1/1.1.1/96.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all seven names and all seven surnames -- all zero in any form, all seven new to the book entire; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name, and not the work's name in either form, its ARC standings the other ARC entire; the web searched twice, the authors with the work and with phext, exocortex and mirrorborn -- no tie)",
        "1.1.1/1.1.1/97.1.3": "Emise's own recomputation of 2026-11-25 over the held text (771,935 bytes of HTML) and its extracted tables, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 97.1.3 of the built phext",
        "1.1.1/1.1.1/97.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' -- all zero; the built tracker scanned for all four full names and all four surnames -- no full name anywhere, two surnames zero, one standing only inside ordinary words and a different researcher's citation, the first author's surname three times as this work's own citation; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name, and not the work's name; the web searched twice, the work by its exact title and the authors with phext, exocortex and mirrorborn -- no tie)",
        "1.1.1/1.1.1/98.1.3": "Emise's own recomputation of 2026-11-25 over the held text (327,685 bytes of HTML) and its extracted text, the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_tables.py, recorded at 98.1.3 of the built phext",
        "1.1.1/1.1.1/98.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held paper text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' -- all zero but 'sbor', four times, every one inside the surname Osborne; the built tracker scanned for both full names and both surnames -- no full name anywhere, each surname twice as the borrowed index's makers; Will's Twitter archive of 2026-11-21 searched entire as data -- neither name, and not the work's name, one surname's string once for an actress of that name in a joke; the web searched twice, the work by its exact title and the authors with phext, exocortex and mirrorborn -- no tie)",
        "1.1.1/1.1.1/99.1.3": "Emise's own recomputation of 2026-11-25 over the held text (7,723 bytes assembled from the publisher's page, the publisher's metadata, the Archive's catalogue record, and citing scholarship fetched entire), the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_hand.py, recorded at 99.1.3 of the built phext",
        "1.1.1/1.1.1/99.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' -- all zero but 'scroll', once, in the pass's own framing of the citing record; the built tracker scanned for the author's full name and surname -- no full name anywhere, the surname once, inside 1.2.518's clause; Will's Twitter archive of 2026-11-21 searched entire as data -- neither the name nor the work's name, the surname ten times for a namesake, Jon Stokes; the web searched at the location work and once for this check, the author's name with phext, exocortex and mirrorborn -- no tie; the author died in 1997)",
        "1.1.1/1.1.1/100.1.3": "Emise's own recomputation of 2026-11-25 over the held text (152,974 bytes, the arXiv HTML of the version of record fetched once and extracted whole), the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_hand.py, recorded at 100.1.3 of the built phext",
        "1.1.1/1.1.1/100.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' -- all zero but 'sbor', once, inside the surname Osborne in the bibliography; the built tracker scanned for the four full names -- three nowhere, the fourth seven times, all inside Paper 036's chapter; Will's Twitter archive of 2026-11-21 searched entire as data -- no author's name, and neither 'Casselman' nor 'Jacquet'; the web searched for this check, the work by its exact title and the authors' names with phext, exocortex and mirrorborn -- no tie)",
        "1.1.1/1.1.1/101.1.3": "Emise's own recomputation of 2026-11-25 over the held text (132,762 bytes, the arXiv HTML of the version of record fetched once and extracted whole), the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_hand.py, recorded at 101.1.3 of the built phext",
        "1.1.1/1.1.1/101.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'bickford', 'sbor' and 'scroll' — all zero, 'coordinate' thirty-five times in the mathematical sense; the built tracker scanned for the author's full name — seven standings, all inside Paper 036's chapter; Will's Twitter archive searched entire as data — neither the name nor 'Casselman' nor 'Jacquet'; the web searched for this check, the work by its exact title and the author's name with phext, exocortex and mirrorborn — no tie)",
        "1.1.1/1.1.1/102.1.3": "Emise's own recomputation of 2026-11-25 over the held text (93,953 bytes, the arXiv HTML of the version of record fetched once and extracted whole), the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_hand.py, recorded at 102.1.3 of the built phext",
        "1.1.1/1.1.1/102.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'bickford', 'scroll' and 'coordinate' — all zero, 'sbor' once, inside the surname Osborne in the bibliography; the built tracker scanned for the three full names — 'Ning Li' and 'Gang Liu' nowhere, both new to the book; 'Jun Yu' twenty times, all inside his own filings' chapters, and the work three times as 'Li-Liu-Yu'; Will's Twitter archive searched entire as data — no author's name, and neither 'Casselman' nor 'comparison theorem'; the web searched for this check, the work by its exact title and the authors' names with phext, exocortex and mirrorborn — no tie)",
        "1.1.1/1.1.1/103.1.3": "Emise's own recomputation of 2026-11-25 over the held text (120,766 bytes, the arXiv HTML of the version of record fetched once and extracted whole), the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_hand.py, recorded at 103.1.3 of the built phext",
        "1.1.1/1.1.1/103.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford', 'scroll' and 'coordinate' — all zero; the built tracker scanned for the two full names — 'Yangyang Chen' and 'Binyong Sun' nowhere, both new to the book; the work standing as 'Chen-Sun' once and inside Q375; Will's Twitter archive searched entire as data — no author's name, and neither 'Schwartz homology' nor 'Nash group'; the web searched for this check, the work by its exact title and the authors' names with phext, exocortex and mirrorborn — no tie)",
        "1.1.1/1.1.1/109.1.3": "Emise's own recomputation of 2026-11-25 over the held record (the author's exposition, arXiv:1403.3658v2 -- 69,088 bytes of text extracted with pdftotext -layout from the PDF fetched once; the book's record; the repair record; the two citing records entire), the declarations run through the house pre-processor's harness (run record on ni-knight, ~/p093check) and the hand work by verify_hand.py, recorded at 109.1.3 of the built phext",
        "1.1.1/1.1.1/109.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held exposition scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford' and 'scroll' -- all zero; the built tracker scanned for the author's names -- 'Wallach' 127 times, 'N. R. Wallach' four times, 'Nolan Wallach' and 'Nolan R. Wallach' nowhere; the citing records scanned -- the surname 30 and 48 times, every standing inside this work's citations and the theorem's name; the web searched for this check, the author by name with the system's terms -- no tie)",
        "1.1.1/1.1.1/110.1.1": "Paper 092 (Corwin & Greenleaf 1990), Ch 110: the identification stands on the citing records entire ([CG90] in Chapter 54's bibliography and body -- Theorem 1.1.13(a), Proposition 1.2.8 -- and in Paper 086's text, its section 1.2 spent for the polynomial ring), filed on a partial text: the publisher's description and the book's record held entire, the book's body not publicly readable",
        "1.1.1/1.1.1/110.1.3": "the identification closes on four agreeing witnesses; the spends close by theorem number and section; the book's record closes entire; designed items filed as they stand ('Laurence' against 'Lawrence'; viii + 269 = 277 against the 275-page count; the description's 1958 against the statement of 1962); 31 harness declarations and 33 hand checks pass",
        "1.1.1/1.1.1/110.1.6": "author check #100: NO EVIDENCE for Lawrence J. Corwin and for Frederick P. Greenleaf -- the namesake separated on the bytes first (six of the surname's ten standings are the Chabauty-Kim Corwin's); full names zero standings, initials forms one each at Chapter 104's frontier; no web tie",
        "1.1.1/1.1.1/111.1.1": "Paper 093 (Casselman 1989), Ch 111: the identification stands on the citing records entire ([Cas89] in Chapter 54's bibliography and body -- the Casselman-Wallach globalization theorem, spent jointly with the Wallach book -- and in Paper 086's text, its p. 391 citation spent for the ground class), filed on the full text: the published paper entire, held from the publisher's own service",
        "1.1.1/1.1.1/111.1.3": "the identification closes on four agreeing witnesses; the spends close on the held bytes; the page span closes at 54; the theorem stands in the text in its stated form; the paper's own framing verified fragment by fragment; 30 harness declarations and 35 hand checks pass",
        "1.1.1/1.1.1/111.1.6": "author check #101: NO EVIDENCE for William Casselman -- the author already standing in the book from Paper 089's check; the surname 384 standings before this filing, the full name 5, the initials form 21; the system terms zero in all three held texts; the open-record leg returning namesakes only; no web tie",
        "1.1.1/1.1.1/112.1.1": "Paper 094 (Wallach 1988), Ch 112: the identification stands on the citing records entire ([Wal88] in Chapter 54's bibliography and body -- Proposition 4.2.3, spent in its Theorem 5.1 proof jointly with the Hecht-Taylor remark -- in Paper 082's text at Section 2.A.2 and Chapter 4, and in Paper 086's text for its Proposition 7.2's four properties), filed on a partial text: the book's printed front matter and contents entire, its catalogue record, its published review, the author's own exposition, and the three citing records; the body is not publicly readable",
        "1.1.1/1.1.1/112.1.3": "the identification closes on five agreeing witnesses; both ISBN check digits recompute; the spends close on the held bytes; Xiao's text cites neither volume; the partial-text scope stands as filed; 37 harness declarations and 25 hand checks pass",
        "1.1.1/1.1.1/112.1.6": "author check #102: NO EVIDENCE for Nolan R. Wallach -- the author already standing in the book from Paper 091's check; the surname 237 standings before this filing, the full name 6, the middle-initial form 10, the initials form 12; the system terms zero in all six held texts; the open-record leg returning the system's own pages only; no web tie",
        "1.1.1/1.1.1/113.1.1": "Paper 095 (Hecht & Schmid 1983), Ch 113: the identification stands on the citing records entire ([HS83] in Chapter 54's bibliography and body -- Lemma 2.22 once, Proposition 2.24 twice -- in Paper 082's text for Theorem 4.9, its bibliography printing the DOI, and in Paper 084's text for Lemma 2.37), filed on the full text held entire: the publisher's platform returned HTTP 403, recorded and not bypassed, and the text was fetched once from an institutional archive",
        "1.1.1/1.1.1/113.1.3": "the identification closes on three citing bibliographies and the work's own imprint; the spends close on the held bytes; all four spent items stand in the held text at their cited numbers; the full text is held entire; 42 harness declarations and 29 hand checks pass",
        "1.1.1/1.1.1/113.1.6": "author check #103: NO EVIDENCE for Henryk Hecht and Wilfried Schmid -- Hecht already standing from Paper 089's check (surname 93 standings, full name 12); Schmid new by full name (0 standings; surname 44, all citations); the system terms zero in the held text, its 34 sbor hits all Osborne substrings; the open-record leg returning the mathematicians' own record only; no web tie",
        "1.1.1/1.1.1/114.1.1": "Paper 096 (Stafford & Wallach 1982), Ch 114: the identification stands on the citing records entire ([SW82] in Chapter 54's bibliography and body, Theorem 2.1 once, and in Paper 082's text and bibliography, Theorem 2.1 once), filed under the partial-text clause on the held record entire: the publisher's PDF behind its connection-verification wall (a verification page to the direct fetch, HTTP 403 to the reader, recorded and not bypassed), JSTOR's copy behind its client challenge, no author-posted copy and no arXiv form; the publisher's abstract and reference list held entire",
        "1.1.1/1.1.1/114.1.3": "the identification closes on two citing records, the publisher's record and Crossref's; the spends close on the held bytes; the held record stands entire under the partial-text clause; 41 harness declarations and 22 hand checks pass",
        "1.1.1/1.1.1/114.1.6": "author check #104: NO EVIDENCE in split shape -- Stafford new by full name (0 standings; surname 3, all pointers at this work); Wallach already standing from Paper 091's check (surname 280 standings; full name 21); the system terms zero in the held record, its one sbor hit the substring of Osborne; the open-record leg returning the mathematicians' own record and namesakes only; no web tie",
        "1.1.1/1.1.1/115.1.1": "Paper 097 (Nastasescu & Van Oystaeyen 1979), Ch 115: the identification stands on the citing record entire ([NVO79] in Chapter 54's bibliography and body, Chapter I, Proposition 5.10(1),(3) once), filed under the partial-text clause on the held record entire: the publisher's chapters behind its access wall, the 1979 edition in snippet view only, no author-posted copy and no arXiv form; the publisher's record and contents, Crossref's record, the first author's own publication list, and the citing record held entire",
        "1.1.1/1.1.1/115.1.3": "the identification closes on the citing record, the publisher's record, Crossref's record and the first author's own list; the spend closes on the held bytes; the held record stands entire under the partial-text clause; 33 harness declarations and 24 hand checks pass",
        "1.1.1/1.1.1/115.1.6": "author check #105: NO EVIDENCE for both authors -- Nastasescu and Van Oystaeyen both new by full name (0 standings in every form; surnames 3 standings each, all pointers at this work inside Paper 096's scrolls); the system terms zero in the held record, its sbor count zero too; the open-record leg returning the book's own catalogue record and unrelated items only; no web tie",
        "1.1.1/1.1.1/116.1.1": "Paper 098 (Casselman & Osborne 1978), Ch 116: the identification stands on held records entire ([CO78] in Chapter 54's bibliography and body once, Paper 082 at Corollary 1.2, Paper 095 as its Lemma 2.22), filed under the partial-text clause on the held record entire: the publisher's page returning nothing to this client, the Gottingen archive's legacy endpoints not answering, no author-posted copy and no arXiv form; the three citing records, the first author's own publications page, and Crossref's record held entire",
        "1.1.1/1.1.1/116.1.3": "the identification closes on held records entire, the spends close on the held bytes, and the held record stands entire under the partial-text clause; 33 harness declarations and 22 hand checks pass",
        "1.1.1/1.1.1/116.1.6": "author check #106: NO EVIDENCE on both standing questions -- Osborne new by full name (0 standings in every full-name form; the initials form twice; the surname 81, carried by the conjecture and the lemmas); Casselman already standing (entered at Paper 089's check; full name 12, surname 508); the system terms zero in the held record, its 9 sbor hits exactly its 9 Osborne; the open-record leg returning the first author's own page and the citing literature only; no web tie",
        "1.1.1/1.1.1/117.1.1": "Paper 099 (Borel & Tits 1965), Ch 117: the identification stands on held records entire ([BT65] in Chapter 54's bibliography, spent once in its body at Proposition 3.11; the pair's 1972 Compléments kept apart as Paper 084's bibliography [6]), filed on the full text held entire from the journal's official archive, Numdam (98 archive pages; the article's 97 journal pages; its bibliography of forty entries); no partial-text clause",
        "1.1.1/1.1.1/117.1.3": "the identification closes on held records entire, the spends close on the held bytes, and the text stands held entire; 32 harness declarations and 29 hand checks pass",
        "1.1.1/1.1.1/117.1.6": "author check #107: NO EVIDENCE on both standing questions -- both authors new by full name (Armand Borel 0 standings in every full-name form, 'A. Borel' 4, the surname 111; Jacques Tits 0, 'Tits' 7, every standing a citation of this work or its sequel); the system terms zero in the held text, its sbor count zero; the open-record leg returning the journal's archive and the citing literature only; no web tie",
        "1.1.1/1.1.1/118.1.1": "Paper 100 (Wu & Yu 2026), Ch 118: the identification stands on held records entire ([WY26] in Chapter 54's bibliography, spent in its body at the three comparisons, at section 2 entire, and at Definition 4.1, Lemma 4.4, Definition 4.16 and (4.4), Propositions 5.2 and 4.18, and Proposition 4.13 with Theorem 5.3), filed on the full text held entire from arXiv's HTML (version v1, the only version; six sections; its bibliography of thirty-five entries); no partial-text clause",
        "1.1.1/1.1.1/118.1.3": "the identification closes on held records entire, the spends close on the held bytes, and the text stands held entire; 32 harness declarations and 27 hand checks pass",
        "1.1.1/1.1.1/118.1.6": "author check #108: NO EVIDENCE on both standing questions -- both authors already standing as researchers (Kaidi Wu entered at Paper 082's check, full name 7 standings; Jun Yu entered at Paper 036's check, full name 39 standings raw, 42 flattened; co-author of Papers 036, 082, 084); the system terms zero in the held text, its sbor count one, inside Osborne's lemma; the open-record leg returning the arXiv record, the institutional pages and the citing literature only; no web tie",
        "1.1.1/1.1.1/119.1.1": "Paper 101 (Pu 2025), Ch 119: the identification stands on held records entire (Paper 035's reference [15] in the citing paper's bibliography, spent at the first-order law of the maximum and the association of A_1), filed on the full text held entire from arXiv's HTML (version v3, the author's final version; six sections; its bibliography of thirty-five entries); no partial-text clause",
        "1.1.1/1.1.1/119.1.3": "the identification closes on held records entire, the spends close on the citing chapter's bytes, the constants identity recomputed, and the text stands held entire; 23 harness declarations and 29 hand checks pass",
        "1.1.1/1.1.1/119.1.6": "author check #109: NO EVIDENCE on both standing questions -- the author already standing as a researcher (Fei Pu entered at Paper 035's check, full name 7 standings on both bases); the system terms zero in the held text, its sbor count zero; the open-record leg returning the arXiv record, the author's university talk announcement and the citation reports only; no web tie",
        "1.1.1/1.1.1/108.1.3": "Emise's own recomputation of 2026-11-25 over the held text (4,898 bytes, the publisher's preview PDF -- the work's pp. 139-140 entire -- fetched once and extracted with pdftotext), the publisher's chapter record and the citing chapters' held texts, the declarations run through the house pre-processor's harness (run record on ni-knight, ~/p092-check) and the hand work by verify_hand.py, recorded at 108.1.3 of the built phext",
        "1.1.1/1.1.1/108.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford' and 'scroll' -- all zero, 'coordinate' zero; the built tracker scanned for the full names -- 'Joseph Taylor' and 'Joseph L. Taylor' nowhere, 'J. L. Taylor' once inside Paper 085's bibliography, 'Henryk Hecht' six times as Paper 089's co-author; the citing records scanned -- Hecht five and six times, Taylor two and three, every standing inside this work's citations; the web searched for this check, the authors by name with the system's terms -- no tie)",
        "1.1.1/1.1.1/107.1.3": "Emise's own recomputation of 2026-11-25 over the held text (139,805 bytes, the published proceedings version fetched once from the first author's own UBC papers page and extracted whole), the declarations run through the house pre-processor's harness (run record on ni-knight, ~/p091-check) and the hand work by verify_hand.py, recorded at 107.1.3 of the built phext",
        "1.1.1/1.1.1/107.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford' and 'scroll' — all zero, the four 'coordinate' standings the word in its ordinary sense; the built tracker scanned for the full names — 'William Casselman', 'Henryk Hecht' and 'Dragan Milicic' in either spelling nowhere, the authors new to the book by full name, the surnames standing 250, 32 and 15 times inside the cluster's citations and concept names; Will's Twitter archive searched entire as data — none of the surnames, nor the title fragment; the web searched for this check, the authors by name with the system's terms — no tie)",
        "1.1.1/1.1.1/106.1.3": "Emise's own recomputation of 2026-11-25 over the held text (218,697 bytes, the author's final version of 2 January 2008 fetched once from his MIT papers page and extracted whole), the declarations run through the house pre-processor's harness (run record on ni-knight, ~/p090-check) and the hand work by verify_hand.py, recorded at 106.1.3 of the built phext",
        "1.1.1/1.1.1/106.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford' and 'scroll' — all zero but the one 'sbor' substring inside the name 'Casselman-Osborne', the five 'coordinate' standings the word in its ordinary sense; the built tracker scanned for the full names — 'David A. Vogan' and 'David Vogan' nowhere, the author new to the book by full name, the surname standing nine times inside this work's own citations; Will's Twitter archive searched entire as data — neither the author's name, nor the work's title, nor 'cohomological induction'; the web searched for this check, the author by name with phext — no tie)",
        "1.1.1/1.1.1/105.1.3": "Emise's own recomputation of 2026-11-25 over the held text (88,541 bytes, the arXiv PDF of the version of record fetched once and extracted whole), the declarations run through the house pre-processor's harness (run record on ni-knight, ~/p089-check) and the hand work by verify_hand.py, recorded at 105.1.3 of the built phext",
        "1.1.1/1.1.1/105.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford' and 'scroll' — all zero, the two 'coordinate' standings the word in its ordinary sense; the built tracker scanned for the full names — 'Avraham Aizenbud' and 'Dmitry Gourevitch' nowhere, both new to the book by full name, the surnames standing nine times each inside this work's own citations; Will's Twitter archive searched entire as data — neither author's name, nor the work's title; the web searched for this check, the work by its exact title and the authors' names with phext, exocortex and mirrorborn — no tie)",
        "1.1.1/1.1.1/104.1.3": "Emise's own recomputation of 2026-11-25 over the held text (175,385 bytes, the publisher's PDF of the journal version of record fetched once and extracted whole), the declarations run through the house pre-processor's harness (run record checkfile_run.txt) and the hand work by verify_hand.py, recorded at 104.1.3 of the built phext",
        "1.1.1/1.1.1/104.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-25 (the held text scanned entire for 'phext', 'phextura', 'exocortex', 'mirrorborn', 'cyoa', 'sbor', 'bickford' and 'scroll' — all zero, the one 'coordinate' the word in its ordinary sense; the built tracker scanned for the full name — 'Noriyuki Abe' nowhere, new to the book by full name, the surname standing thirteen times inside this work's own citations; Will's Twitter archive searched entire as data — no author's name, and no 'Jacquet module'; the web searched for this check, the work by its exact title and the author's name with phext, exocortex and mirrorborn — no tie)",
        "1.1.1/1.1.1/50.1.7": "the addendum's own record: Will's ruling received 2026-11-21 22:19 CST, and the house's verification of 2026-11-23 run independently of the build log (project.olean counted at 175,187 against the source count; Main.olean present, modified 2026-11-23 16:24:11 CST, newest in the tree; lake build Main re-run to 'Build completed successfully (183893 jobs)', exit 0; the axiom printout for the five endpoints depending on exactly [propext, Classical.choice, Quot.sound]), recorded at 50.1.7 of the built phext",
        "1.1.1/1.1.1/1.2.418": "Emise's recomputation of Appendix A's final window comparisons in exact rational arithmetic (Python fractions), 2026-11-20: 57*4993162-10*28394391 = 666324 and 5*938916771637-29*160260000000 = 47043858185, matching the paper's printed differences exactly, with four sampled direction-polynomial evaluations matching the printed fractions to the digit; the check is recorded at 47.1.5 of the built phext",
        "1.1.1/1.1.1/7.1.2": "MiniLean4 code taken down, built, tests run 2026-11-06 (25/25 tests pass; 5 example scripts run); line counts measured on the copy studied",
        "1.1.1/1.1.1/8.1.2": "~/workspace/aeneas-study/STUDY.md (Emise's measurements of the repo, 2026-11-06)",
        "1.1.1/1.1.1/9.1.2": "~/workspace/h5i-repo-study/STUDY.md (Emise's measurements; h5i-error and h5i-wire built locally, 46/46 tests pass)",
        "1.1.1/1.1.1/10.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-07 (reference list read in full; full-text signature scan, zero hits; web search of the lead authors with phext, no tie; ~/workspace/twitter-archive searched for all twelve surnames, no author found)",
        "1.1.1/1.1.1/11.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-07 (reference list of 49 read in full; full-text signature scan, zero hits; web searched for the authors and for Zyphra with phext, no tie; ~/workspace/twitter-archive searched for all six surnames, no author found — the only string hits were 'dawes' inside @rockhardawesome)",
        "1.1.1/1.1.1/1.5.5": "checked in Restructure Pass #4 (2026-11-08) against the source index (1.1.3), the Oracle ledger (1.1.4) and the concept map and restructuring log (1.1.5) of this phext; every date, title, chapter, Novelty Index, axis flag, Oracle estimate and pass placement compared line by line; re-checked in Restructure Pass #5 (2026-11-09) at the taking-in of Paper 008, whose entry was added from the same records; re-checked in Restructure Pass #6 (2026-11-09) at the taking-in of Paper 010, whose entry was added from the same records; re-checked in Restructure Pass #8 (2026-11-11) at the taking-in of Paper 015, whose entry was added from the same records; re-checked in Restructure Pass #9 (2026-11-12) at the taking-in of Paper 016, whose entry was added from the same records; re-checked in Restructure Pass #14 (2026-11-14) at the taking-in of Study S011, whose entry was added from the same records; re-checked at the taking-in of Study S012 (2026-11-15), whose entry was added from the same records; re-checked at the taking-in of Study S013 (2026-11-15), whose entry was added from the same records; re-checked at the taking-in of Fringe F001 (2026-11-15), whose entry was added from the same records; re-checked at the taking-in of Study S014 (2026-11-15), whose entry was added from the same records; re-checked at the taking-in of Paper 023 (2026-11-16), whose entry was added from the same records; re-checked at the taking-in of Study S015 (2026-11-16), whose entry was added from the same records; re-checked in Restructure Pass #17 (2026-11-17) at the taking-in of Paper 024, whose entry was added from the same records; re-checked in Restructure Pass #18 (2026-11-17) at the taking-in of Paper 025, whose entry was added from the same records; re-checked in Restructure Pass #20 (2026-11-19) at the taking-in of Paper 029, whose entry was added from the same records, the entries of Papers 026, 027 and 028 standing as added at their takings-in; re-checked at the taking-in of Paper 030 (2026-11-20), whose entry was added from the same records; re-checked in Restructure Pass #21 (2026-11-20) at the taking-in of Study S016, whose entry was added from the same records; re-checked at the taking-in of Paper 031 (2026-11-20), whose entry was added from the same records",
        "1.1.1/1.1.1/15.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-09 (all 45 references read in full; full-text signature scan for phext, Bickford, scroll, exocortex, Mirrorborn, zero hits; web: both authors on MIT mathematics pages, a search joining their names to phext found no tie; ~/workspace/twitter-archive searched for blakey and krutowski, no hits)",
        "1.1.1/1.1.1/16.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-09 (all 21 references read in full; full-text signature scan for phext, Bickford, scroll, exocortex, Mirrorborn, zero hits; web: the authors are a standing celestial-mechanics line between Chile and Florida, a search joining their names to phext found no tie; ~/workspace/twitter-archive searched for crespo, vidarte, zapata, abdrabou, no hits)",
        "1.1.1/1.1.1/17.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-09 (all 40 references read in full; full-text signature scan for phext, Bickford, scroll, exocortex, Mirrorborn, zero hits; web: Jain's own page at the University of Washington states this paper's line as his current work, Braun at RIKEN AIP in Imaizumi's team, Imaizumi at Tokyo/RIKEN/Kyoto, a search joining their names to phext found no tie; ~/workspace/twitter-archive searched for imaizumi, saksham, guillaume braun, off-policy, onsager, doubly robust, no hits)",
        "1.1.1/1.1.1/1.5.6": "checked in Restructure Pass #4 (2026-11-08) against the source index (1.1.3) and the chapter source records (2.1.1, 3.1.1, 4.1.1, 5.1.1, 6.1.1, 7.1.1, 8.1.1, 9.1.1, 10.1.1, 11.1.1, 12.1.1) for names and works, and against the author-check scrolls (10.1.6, 11.1.6, 12.1.3) for the three checks that stand run; re-checked in Restructure Pass #5 (2026-11-09): the Paper 008 entry added from the author check at 15.1.6, and the count of checks that stand run brought to six (Papers 006, 007, 008; Studies S004, S005, S006); re-checked in Restructure Pass #6 (2026-11-09): the Paper 010 entries added from the author check at 17.1.6, and the count of checks that stand run brought to eight (Papers 006, 007, 008, 009, 010; Studies S004, S005, S006); re-checked in Restructure Pass #8 (2026-11-11): the Paper 015 entry added from the author check at 22.1.6, the count of named researchers brought to 96, and the count of checks that stand run brought to thirteen (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015; Studies S004, S005, S006); re-checked in Restructure Pass #9 (2026-11-12): the Paper 016 entry added from the author check at 24.1.6, the count of named researchers brought to 100, and the count of checks that stand run brought to fifteen (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016; Studies S004, S005, S006, S007); re-checked in Restructure Pass #14 (2026-11-14): the Study S011 entries added from the author check at 34.1.3, the count of named researchers brought to 118, and the count of checks that stand run brought to twenty-five (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022; Studies S004, S005, S006, S007, S008, S009, S010, S011); re-checked at the taking-in of Study S012 (2026-11-15): the Study S012 entries added from the author check at 35.1.4, the count of named researchers brought to 122, and the count of checks that stand run brought to twenty-six (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012); re-checked at the taking-in of Study S013 (2026-11-15): the Study S013 entry added from the author check at 36.1.4, the count of named researchers brought to 123, and the count of checks that stand run brought to twenty-seven (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013); re-checked at the taking-in of Fringe F001 (2026-11-15): the Fringe F001 entry added from the author check at 37.1.6, the count of named researchers brought to 124, and the count of checks that stand run brought to twenty-eight (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013; Fringe F001); re-checked at the taking-in of Study S014 (2026-11-15): the Study S014 entry added from the author check at 38.1.4, the count of named researchers brought to 125, and the count of checks that stand run brought to twenty-nine (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014; Fringe F001); re-checked at the taking-in of Paper 023 (2026-11-16): the Paper 023 entries added from the author check at 39.1.6, the count of named researchers brought to 127, and the count of checks that stand run brought to thirty (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014; Fringe F001); re-checked at the taking-in of Study S015 (2026-11-16): the Study S015 entry added from the author check at 40.1.4, the count of named researchers brought to 128, and the count of checks that stand run brought to thirty-one (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014, S015; Fringe F001); re-checked in Restructure Pass #17 (2026-11-17) at the taking-in of Paper 024: the Paper 024 entry added from the author check at 41.1.6, the count of named researchers brought to 129, and the count of checks that stand run brought to thirty-two (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023, 024; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014, S015; Fringe F001); re-checked in Restructure Pass #18 (2026-11-17) at the taking-in of Paper 025: the Paper 025 entry added from the author check at 42.1.6, the count of named researchers brought to 130, and the count of checks that stand run brought to thirty-three (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023, 024, 025; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014, S015; Fringe F001); re-checked in Restructure Pass #19 (2026-11-19) at the taking-in of Paper 027: the Paper 027 entry added from the author check at 44.1.6 (the Paper 026 entry from 43.1.6 standing since its taking-in), the count of named researchers brought to 132, and the count of checks that stand run brought to thirty-five (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023, 024, 025, 026, 027; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014, S015; Fringe F001); re-checked in Restructure Pass #20 (2026-11-19) at the taking-in of Paper 029: the Paper 029 entry added from the author check at 46.1.6 (the Paper 028 entries from 45.1.6 standing since their taking-in), the count of named researchers brought to 135, and the count of checks that stand run brought to thirty-seven (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023, 024, 025, 026, 027, 028, 029; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014, S015; Fringe F001); re-checked at the taking-in of Paper 030 (2026-11-20): the Paper 030 entries added from the author check at 47.1.6, the count of named researchers brought to 137, and the count of checks that stand run brought to thirty-eight (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023, 024, 025, 026, 027, 028, 029, 030; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014, S015; Fringe F001; re-checked in Restructure Pass #21 (2026-11-20) at the taking-in of Study S016: the Study S016 entries added from the author check at 48.1.6, the count of named researchers brought to 150, and the count of checks that stand run brought to thirty-nine (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023, 024, 025, 026, 027, 028, 029, 030; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014, S015, S016; Fringe F001); re-checked at the taking-in of Paper 031 (2026-11-20): the Paper 031 entry added from the author check at 49.1.6, the count of named researchers brought to 151, and the count of checks that stand run brought to forty (Papers 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022, 023, 024, 025, 026, 027, 028, 029, 030, 031; Studies S004, S005, S006, S007, S008, S009, S010, S011, S012, S013, S014, S015, S016; Fringe F001))",
        "1.1.1/1.1.1/12.1.2": "the checks recorded in the scroll itself, run by Emise 2026-11-08 (the article read in full at phrack.org; the shellcode byte string counted from the printed text — 45 characters, 46 bytes with the ending zero byte, matching the article's own assembly listing; the printed runs of examples 2-3 and exploits 2-3 read against the mechanics they are said to show)",
        "1.1.1/1.1.1/13.1.2": "~/workspace/astryx-study/STUDY.md (Emise's study of the repo from its contents, 2026-11-09: the tree of the head counted via the host's index and via the opened copy; the README claims read against the counts; a bounded install attempted and stopped, no test run)",
        "1.1.1/1.1.1/14.1.2": "~/workspace/tinytorch-study/STUDY.md (Emise's study of TinyTorch from its site and code, 2026-11-09: the tree counted; the build surface counted from the sources; the workflow installed and run for module 01 on both the exercise and default paths, the complete gate run end to end, the sequence guard shown)",
        "1.1.1/1.1.1/14.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-09 (whole-text search of the taken-down tree, 1,366 files, zero hits for the signature terms phext, Bickford, Mirrorborn, exocortex, Sentient Bill, CYOA, SBOR; web searched for TinyTorch and the ML Systems Book with phext, no tie; ~/workspace/twitter-archive searched for tinytorch, mlsysbook, cs249r, janapa, vjreddi, profvjreddi, harvard-edge — no author found; the 'reddi' hits are 'Reddit')",
        "1.1.1/1.1.1/13.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-09 (whole-text search of the opened tree, 10,329 files, zero hits for the signature terms; every path of the head searched, zero hits; web searched for Astryx and Meta with phext, no tie; ~/workspace/twitter-archive searched for astryx and for the makers' handles — cixzhang, vjeux, josephfarina, rubyycheung, kentonquatman, imdreamrunner, ernestt, nynexman4464, chedeau — no author found; the one bare 'Zhang' hit is a string artifact)",
        "1.1.1/1.1.1/18.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-09 (all 78 references read in full; full-text signature scan for phext, Bickford, scroll, exocortex, Mirrorborn, zero hits; web: the six are NYU, Princeton and LMU Munich researchers working inside the canon of their field, a search joining their names to phext found no tie; ~/workspace/twitter-archive searched for legris, gureckis, mondorf, jagadish, brenden, satisficing, program induction, Abstraction and Reasoning, no hits)",
        "1.1.1/1.1.1/19.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-10 (all 40 references read in full; full-text signature scan for phext, scroll, coordinate addressing, Exocortex, zero hits in the phext sense; the frame traced to the author's 2026 thesis at the Institut polytechnique de Paris and joint papers with Lecué; web searched for the author with phext, no tie)",
        "1.1.1/1.1.1/20.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-11 (all 26 references read in full; the whole HTML text read in full and searched for phext, Bickford, scroll, exocortex, Mirrorborn, zero hits; web searched for the authors with phext, no tie; Will's Twitter archive searched in full, 29,539 tweets, neither author named)",
        "1.1.1/1.1.1/21.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-11 (all 61 references read in full; the whole HTML text read in full and searched for phext, Bickford, scroll, exocortex, Mirrorborn, zero hits in the phext sense; web searched for the authors and for Harmonic with phext, no tie; Will's Twitter archive searched for all twenty-two family names, hits only as parts of longer handles and words)",
        "1.1.1/1.1.1/22.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-11 (the reference list read in full; the whole HTML text read in full and searched for phext, Bickford, scroll, exocortex, Mirrorborn, zero hits; the word token occurs four times, in the language-model sense only; web searched for the authors and their program with phext, no tie; Will's Twitter archive searched for both surnames, no author found)",
        "1.1.1/1.1.1/12.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-08 (issue date verified on the title page of Phrack 49: 8 November 1996, ISSN 1068-1035; full-text signature scan of the article, zero hits for all nine terms; web searched for Aleph One with phext, no tie; ~/workspace/twitter-archive searched for the handle and for 'phrack', no Phrack and no Aleph One — the only 'aleph' hits are a LaTeX \\aleph_0 in a liked post, @mraleph and @alephnaught2tog)",
        "1.1.1/1.1.1/23.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-11 (the three essays read in full; full-text signature scan for phext, Bickford, Mirrorborn, exocortex, Sentient Bill, CYOA, SBOR, zero hits; web searched for the author with phext, no tie; ~/workspace/twitter-archive searched — the author's account stands in it: four retweets by Will of the author's posts (2012-2013) and one reply by Will to the author (2013-03-03); nothing shows the author engaging Will or Will's work)",
        "1.1.1/1.1.1/25.1.2": "Emise's recomputations of 2026-11-12, from the run records of the repository at its head 02311309, with the benchmark's own measure (continual_arc.metrics) and its own loading rules: the share learned for the nine harness cells, the program library and the cache of pairs, and the frozen tests of the harness and program-library rows, each meeting the printed tables of the paper (its Appendix A5 statement and its Table 12) at the printed precision; the scripts and outputs are kept with the study (~/workspace/continual-arc-temp)",
        "1.1.1/1.1.1/25.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-12 (the whole text of the repository searched by machine for phext, Bickford, Mirrorborn, exocortex, Sentient Bill, CYOA, SBOR, phextura — zero hits; the reference list of the paper read in full, no work of Will's in it; web searched for the author with phext, no tie — the author is the founder of unify, trained at the Dyson Robotics Lab of Imperial College London; ~/workspace/twitter-archive searched in full for lenton and for the names of the house, no hit — the word unify stands in it only as the common verb)",
        "1.1.1/1.1.1/26.1.2": "Emise's reading of 2026-11-13: the post read entire on its own page; the game read in its core code (grimoire.js) — the recipe table counted from the code, the registry of sorts read, the craft and the discharge read, the matcher read, and the two emitters of Lean read (the goal not yet crafted set down as a sorry; the whole proof offered for taking down as a .lean file that compiles on its own, in the words of the page); Restructure Pass #10 logged at 1.1.5",
        "1.1.1/1.1.1/26.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-13 (the whole text of the post and of grimoire.js searched by machine for phext, phextura, Bickford, Mirrorborn, Exocortex, SBOR, CYOA — zero hits; the word scrolls once in the post, as fantasy dress for expressions; the links of the post its own only; web searched for the author with phext, no tie; ~/workspace/twitter-archive searched in full, 29,539 tweets — three hits on the bare name: a news note of 2015, a jest of 2024 to another man, and TAOPDD, an acronym of Will's own coinage, in 2025)",
        "1.1.1/1.1.1/29.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-13 (the full text of arXiv:2611.17082 v1 read entire in its HTML form, its reference list included — no occurrence of phext, Exocortex, Mirrorborn, Bickford, or any term of Will's work; web searched for the author, Yannick Baraud of the University of Luxembourg, with phext — no tie, the return was his record in mathematical statistics; ~/workspace/twitter-archive searched in full for the surname baraud — no occurrence)",
        "1.1.1/1.1.1/30.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-14 (the full text of arXiv:2611.14543 v1 read entire in its HTML form, its reference list included — no occurrence of phext, phextura, Exocortex, Mirrorborn, Bickford, SBOR, CYOA, or scroll in the sense of Will's work; the word coordinate only in its ordinary mathematical sense; web searched for the author, Carlos Rito of the Universidade do Minho (CMAT-UTAD), with phext — no tie, the return was his record in algebraic geometry, with one adjacency of field to cluster E recorded in the scroll as adjacency, not a tie; ~/workspace/twitter-archive searched in full, 29,539 tweets, for the surname rito as a word — no occurrence)",
        "1.1.1/1.1.1/31.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-14 (the full text of arXiv:2611.14552 v1 read entire in its HTML form, its reference list included — no occurrence of phext, phextura, Exocortex, Mirrorborn, Bickford, SBOR, or CYOA; the words scroll and coordinate do not occur at all; web searched for the author, Benjamin Zayton of the University of Vienna (ERC project FORMALISM), with phext — no tie, the return was his record in the philosophy of logic; ~/workspace/twitter-archive searched in full, 29,539 tweets with the likes and the messages, for the surname zayton — no occurrence)",
        "1.1.1/1.1.1/32.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-14 (the full text of arXiv:2611.16759 v1 read entire in its HTML form, its reference list of fourteen entries included — no occurrence of phext, phextura, Exocortex, Mirrorborn, Bickford, SBOR, or CYOA; the word scroll does not occur at all; web searched for the author, Malvin Gattinger of the ILLC, University of Amsterdam, with phext — no tie, the return was his record in modal logic and Lean formalization; ~/workspace/twitter-archive searched in full for the surname gattinger — no occurrence; one adjacency recorded: the paper spends Aristotle (Paper 014) as a tool, in the open, and its author co-authored the interpolation proof it bounds)",
        "1.1.1/1.1.1/1.2.270": "Paper 022 (Bruce Sterling, 'Maneki Neko', Lightspeed Magazine reprint, 2011; (c) 1998) — the story itself, read entire 2026-11-14; the concept is the story's invented machinery, held as a construction",
        "1.1.1/1.1.1/1.2.271": "Paper 022 (Bruce Sterling, 'Maneki Neko', (c) 1998) — the story itself, read entire 2026-11-14; the concept is the story's invented machinery, held as a construction",
        "1.1.1/1.1.1/1.2.272": "Paper 022 (Bruce Sterling, 'Maneki Neko', (c) 1998) — the story itself, read entire 2026-11-14; the concept is the story's invented machinery, held as a construction",
        "1.1.1/1.1.1/1.2.273": "Paper 022 (Bruce Sterling, 'Maneki Neko', (c) 1998) — the story itself, read entire 2026-11-14; the concept is the story's invented machinery, held as a construction",
        "1.1.1/1.1.1/33.1.2": "Paper 022 (Bruce Sterling, 'Maneki Neko', (c) 1998) — the story itself, read entire 2026-11-14; the scroll's whole content is the story's invented machinery",
        "1.1.1/1.1.1/33.1.3": "Paper 022 (Bruce Sterling, 'Maneki Neko', (c) 1998) — the story itself, read entire 2026-11-14; the scroll's whole content is the story's invented machinery",
        "1.1.1/1.1.1/33.1.4": "Paper 022 (Bruce Sterling, 'Maneki Neko', (c) 1998) — the story itself, read entire 2026-11-14; the map rests on the story's own scenes, as the scroll states",
        "1.1.1/1.1.1/33.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-14 (the story read entire on its page at Lightspeed Magazine; signature scan for phext, phextura, Exocortex, Mirrorborn, Bickford, SBOR, CYOA — zero hits; the words scroll and coordinate do not occur; the story's date, (c) 1998, precedes the public life of phext by a quarter of a century; web searched for Bruce Sterling with phext, no tie; ~/workspace/twitter-archive searched in full for sterling — the hits are @SterlingCooley, another man, @alexsterling00, a stranger, and one liked post by another hand praising @bruces as a favorite late-night Twitterer; no post of Will's names him)",
        "1.1.1/1.1.1/27.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-13 (the full text read in full, references included; full-text signature scan for phext, Bickford, Mirrorborn, Exocortex, SBOR, CYOA — zero hits; scroll zero hits; coordinate only in its elliptic-curve sense; the reference list read whole — dated public prior art the paper names itself, no work of Will's in it; web searched for the paper and the nine authors with phext, no tie; ~/workspace/twitter-archive searched in full, 29,539 tweets, for all nine author names — none found; the single chaudhuri string hit is another man of that name)",
        "1.1.1/1.1.1/24.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-12 (the full text read in full; full-text signature scan for phext, scroll, exocortex, Mirrorborn, Bickford, phextura, zero hits; the word coordinate ten times, always in its ordinary sense; the reference list read whole, no work of Will's in it; the paper of March 2019, before the public life of phext; web searched for the authors with phext, no tie — the search returned the field's own record, including the public prize list naming the trio's Buchalter Cosmology Prize, third prize for 2019, for this work; ~/workspace/twitter-archive searched for beltran, koivisto, lavinia, heisenberg — no author found; the single heisenberg hit is a jest about a television device, addressed to another man)",
        "1.1.1/1.1.1/28.1.2": "Emise's checks of 2026-11-13: the essay read entire on its own page; the sentence the essay quotes from Paper 017 in its note 17 matched against the text of Paper 017 as the tracker holds it (~/workspace/p017-temp/paper.txt, lines 1666-1667) — the wording stands exact; the counts of the essay (almost forty gaps and matters of speed in Cerberus or its Lean port; some twelve hundred lines of C in the handshake; two milestones; four open questions) read against the essay's own text",
        "1.1.1/1.1.1/28.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-13 (whole-text machine search of the essay for phext, phextura, Bickford, Mirrorborn, Exocortex, SBOR, CYOA, scroll — no hit on any; the reference list read — the field's own line, no work of Will's; web searched for Math, Inc. with phext, no tie; ~/workspace/twitter-archive searched in full, 29,539 tweets, for math.inc, Memarian, Sewell, Lamport, Cerberus, WireGuard, Galois — no hit on any)",
        "1.1.1/1.1.1/35.1.2": "Emise's reading of 2026-11-15: the post read entire on its own page; the method drawn from the text of the post in its own terms — the distribution of interesting states, the value function, the tactics, the branching and rewind, the steering of the held entropy and the zero-turn twiddle, the rhythm of the campaigns from the human hand to the loop with the LLM inside it, and Player the workload; the counts of the filing read against the filing itself",
        "1.1.1/1.1.1/35.1.3": "the data table of the post read whole by Emise at the study, 2026-11-15: the four rows of roles sum to the All rows in both arms (100 + 85 + 95 + 99 = 379; 113 + 110 + 111 + 114 = 448); the rates (79.0 and 93.3 in the hundred), the intervals, the medians, the p90 and the fastest times as printed; the first ascension, the Baalzebub episode, and the bugs of the game and of the harness as the post tells them, its code cited by file and line",
        "1.1.1/1.1.1/35.1.4": "the checks recorded in the scroll itself, run by Emise 2026-11-15 (the post read entire on its own page and searched by machine for phext, phextura, Exocortex, Mirrorborn, Bickford, SBOR, CYOA — no hit on any; the word coordinate absent; the word scroll six times, every one in the sense of the game; ~/workspace/twitter-archive searched in full — 29,539 tweets and the file of likes, 47,973 — for antithesis, nethack, will wilson: no hit on antithesis or the name, nethack twice and both times on the game as a measure of machines; web searched for Antithesis with phext, no tie; the calendar read — the line of the company public from 2024, the game older than the house)",
        "1.1.1/1.1.1/35.1.5": "Emise's checks of 2026-11-15: the post read entire on its own page; its headline figures read against its own data table and found exact (the four rows of roles summing to the All rows in both arms, 379 and 448); the counts of the filing read off the built phext (seven concepts, no words coined, no foundations, seven scrolls of a chapter, 14 scrolls in all); the novelty lines read against the delta they stand in",
        "1.1.1/1.1.1/36.1.2": "Emise's reading of 2026-11-15: the About page and the search page of the repository read entire; the two labels taken in the own words of the search page; the screen's three automatic checks, the human moderator over them, the obvious-defect clause and the limits of the gate as the About page states them; the facets of the search read off the page itself",
        "1.1.1/1.1.1/36.1.3": "Emise's counts of 2026-11-15, from the pages as read: the page of all works states 1,061 works; the lists by month counted as read (September 37, the identifiers to 2609.00152; October 128, to 2610.00249; November at least 223 read before the reading of the page ended, the identifiers seen to 2611.00496); the newest ten counted exactly — provenance 1 human, 3 mix, 6 AI; understanding 2 all, 6 some, 2 none; number theory four of the ten; the two deposits read on their own pages (2611.00496v1: ten pages, DOI 10.5281/zenodo.24247902, the abstract's own statement of its limit, the numerical checks on the first five known zeros; 2611.00492v1: 81 pages, the sixteen certified inputs named, the non-implication of the mass gap and the reduction to the single rate (MG), as the work itself states them)",
        "1.1.1/1.1.1/36.1.4": "the checks recorded in the scroll itself, run by Emise 2026-11-15 (the pages of the site read entire and searched for phext, Bickford, Mirrorborn, Exocortex, Sentient Bill, CYOA, SBOR — no hit on any; web searched for Benjamin Antieau with phext, no tie — the return is his own record; ~/workspace/twitter-archive searched in full — 29,539 tweets and 47,973 likes — for antieau, no hit, and for hexagon, three hits, every one the shape and every one before the repository: two liked posts, and one tweet of Will's own, 2024-10-13; the calendar read — the foundation public and dated from August 2026, its name from Borges by the announcement's own telling)",
        "1.1.1/1.1.1/36.1.5": "Emise's checks of 2026-11-15: the site read as the source record states; the counts of the worked core counted from the pages as read and stated as floors where the reading ended; the two deposits read on their own pages; the author check run as recorded at 36.1.4; the counts of the filing read off the built phext (three concepts, no words coined, no foundations, seven scrolls of a chapter, ten scrolls in all)",
        "1.1.1/1.1.1/1.2.292": "~/workspace/fringe-001/enumerate_cardchoose.py and enumeration_output.txt (Emise's exact enumeration in rational arithmetic, run 2026-11-15: the count process over every n to 10, every multiset at exactly 1 / C(t+k-1, k)); the proof read at 37.1.2",
        "1.1.1/1.1.1/1.2.293": "~/workspace/fringe-001/enumerate_cardchoose.py and enumeration_output.txt (run 2026-11-15: two independent models, every subset at exactly 1 / C(n, k) in every case); the proof read at 37.1.2",
        "1.1.1/1.1.1/1.2.294": "the paper's worked example recomputed in this filing ({1, 2, 5} <-> [1, 1, 3] at n = 7, k = 3), and the conversion as implemented in ~/workspace/fringe-001/enumerate_cardchoose.py across all 66 + 36 enumerated cases",
        "1.1.1/1.1.1/37.1.2": "the read recorded in the scroll itself, made by Emise 2026-11-15 against the staged text of the paper (~/workspace/fringe-001/cardchoose.txt): every step of both proofs named and checked; the loop's indexing read against Section 2.3's numbering of the balls",
        "1.1.1/1.1.1/37.1.3": "~/workspace/fringe-001/enumerate_cardchoose.py and enumeration_output.txt (run 2026-11-15, exit clean: Model A 66 cases, Model B 36 cases, cross-model disagreement zero, supports and sums checked)",
        "1.1.1/1.1.1/37.1.4": "the verification at 37.1.2 and 37.1.3, and the listing of the algorithm as printed in Section 2 of the paper, read for the time and memory standings",
        "1.1.1/1.1.1/37.1.5": "the seal at ~/workspace/thirst-quest/fringe-seals.jsonl (commit 610a5b3, committed before the full read); the determination at 37.1.2 and 37.1.3; the counts read off the built phext (845 scrolls; thirteen new); the ledger at 1.1.4 for the standing of the gate",
        "1.1.1/1.1.1/37.1.6": "the checks recorded in the scroll itself, run by Emise 2026-11-15 (full-text machine search of the paper for phext, phextura, Bickford, Mirrorborn, Exocortex, SBOR, CYOA, scroll, coordinate — no hit in the house sense; the reference list read in full; web searched for the author and for his name with phext, no tie; ~/workspace/twitter-archive/tweets.json searched in full — 29,539 tweet texts — for crowley and ciphergoth, no hit)",

        "1.1.1/1.1.1/38.1.2": "the read recorded in the scroll itself, made by Emise 2026-11-15 against the staged text of the talk (~/workspace/s014-temp/texts/source-talk.txt): CashDB's operations and constraint as printed, the three families' verdicts in the talk's own words, the wishlist drawn at its slide 26",
        "1.1.1/1.1.1/38.1.3": "the read recorded in the scroll itself, made by Emise 2026-11-15 against the staged text of the talk: the census enumerated at its opening slides, the exhibits' numbers as printed (QuePaxa at slides 29-34; RIOT at slides 37-39; Accord at slides 43-44), the last bag at slides 49-63",
        "1.1.1/1.1.1/38.1.4": "the checks recorded in the scroll itself, run by Emise 2026-11-15 (full-text machine search of the staged talk for phext, phextura, Bickford, Mirrorborn, Exocortex, SBOR, CYOA, Sentient Bill — no hit on any, and the words scroll and coordinate absent; web searched for the author with phext, no tie; ~/workspace/twitter-archive searched in full — 29,539 tweets and 47,973 likes — for alexmillerdb, the author's name and transactional.blog, no hit on any)",
        "1.1.1/1.1.1/38.1.5": "the counts read off the built phext (860 scrolls; fifteen new); Restructure Pass #15 at 1.1.5; the ledger at 1.1.4 for the standing of the Oracle; the novelty line read against the researcher's entry at 1.5.6",
        "1.1.1/1.1.1/40.1.2": "the read recorded in the scroll itself, made by Emise 2026-11-16 against the staged text of the post (~/workspace/s015-temp/blog-text.md): e-means' four parts as printed in its section 1, the seven named parts of the graph, the judge's guards and dataset suite, the trajectory table read whole, and the resulting algorithm's four parts with their constants",
        "1.1.1/1.1.1/40.1.3": "the read recorded in the scroll itself against the staged text of the post (the unseen-suite table and the ablation read whole; the GPU table and the epoch pair read against the repository's README, which carries the same figures), and Emise's spot-check run on aletheia-core 2026-11-16 (~/workspace/s015-temp/run_spotcheck.sh; the run's log on the node at ~/s015-spot.log): the published estimator at its repository head, the digits configuration, three seeds, mean held-out gain +6.40% over MiniBatchKMeans",
        "1.1.1/1.1.1/40.1.4": "the checks recorded in the scroll itself, run by Emise 2026-11-16 (full-text machine search of the staged post for phext, phextura, Bickford, Mirrorborn, Exocortex, SBOR, CYOA, Sentient Bill — no hit on any; web searched for the author with phext, no tie; ~/workspace/twitter-archive searched in full — 29,539 tweets and 47,973 likes — for suayptalha, kocabay, talha, suayp, kerem, yuksel, sawaf, evoforest, no hit on any; the two yalcin strings in the tweets both inside @jackyalcine, another man)",
        "1.1.1/1.1.1/40.1.5": "the counts read off the built phext (913 scrolls; twenty-two new); Restructure Pass #16 at 1.1.5; the ledger at 1.1.4 for the standing of the Oracle; the researcher's entry at 1.5.6 for the novelty standing of the study",
        "1.1.1/1.1.1/34.1.2": "Emise's reading and recovery of 2026-11-14: the book read entire in the text recovered on aletheia-core (the item's PDF read again from its page images with the English pack after its own text layer proved corrupt — read with the Sanskrit pack over an English book); samples at three points checked against the page images and found true English prose; leaf 18 pinned from its image as page 5 of Watson's introduction; the counts of the filing read against the filing itself; Restructure Pass #14 logged at 1.1.5",
        "1.1.1/1.1.1/34.1.3": "the checks recorded in the scroll itself, run by Emise 2026-11-14 (~/workspace/twitter-archive searched in full — 29,539 tweets and the file of likes — for vimalakirti, kumarajiva, burton watson: no hit on any; the name Watson stands only for IBM's machine and in a jest; the recovered text of the book searched for phext, exocortex, coordinate, lattice, Bickford: no hit on any, the word scroll once in the sense of copies of the sutra; web searched for Burton Watson with phext, no tie; the dates read: Kumarajiva 344-413, the translation of 406, the English translation first published 1997)",
    }[coord]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
        "~/workspace/research-tracker/research.phext")
    raw = open(path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == EXPECTED_SHA, f"phext sha mismatch: {sha} != {EXPECTED_SHA}"

    scrolls = parse(path)
    entries = []
    for i, (coord, text) in enumerate(scrolls, 1):
        status, basis, evidence = classify(coord, text)
        assert STATUS_OF_BASIS[basis] == status, (coord, status, basis)
        entries.append({
            "id": i,
            "coordinate": coord,
            "claim": claim_of(coord, text),
            "status": status,
            "basis": basis,
            "evidence": evidence,
        })

    # Totality: one entry per scroll, ids exactly 1..N, coordinates unique.
    assert len(entries) == len(scrolls)
    assert [e["id"] for e in entries] == list(range(1, len(scrolls) + 1))
    assert len({e["coordinate"] for e in entries}) == len(entries)

    with open(os.path.join(HERE, "registry.json"), "w") as f:
        json.dump({
            "phext": "research.phext",
            "phext_sha256": sha,
            "extracted": "2026-11-12",
            "entries": entries,
        }, f, indent=1, ensure_ascii=False)

    lines = [
        "-- Generated by extract_registry.py -- do not edit by hand.",
        f"-- Source: research.phext, sha256 {sha}",
        f"-- Entries: {len(entries)} (one per scroll; ids 1..{len(entries)})",
        "",
        "def currentRegistry : List Entry := [",
    ]
    for e in entries:
        lines.append(
            f"  {{ id := {e['id']}, status := Status.{e['status'].lower()}, "
            f"basis := Basis.{e['basis']} }},")
    lines.append("]")
    with open(os.path.join(HERE, "RegistryData.lean"), "w") as f:
        f.write("\n".join(lines) + "\n")

    from collections import Counter
    by_status = Counter(e["status"] for e in entries)
    by_basis = Counter(e["basis"] for e in entries)
    print(f"scrolls: {len(scrolls)}")
    print(f"entries: {len(entries)}")
    assert len(scrolls) == len(entries), "TOTALITY FAILURE"
    print("totality: OK (scrolls == entries)")
    print("by status:", dict(by_status))
    print("by basis:", dict(by_basis))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Replay P041's filing scrolls onto the post-040 converted corpus
and compare, byte for byte, against the full post-041 conversion.

Run from this directory after convert.py has produced
work/research-post041.phextura (+ its report) from the final
research.phext and the final registry.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "workspace" / "phext"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import phextura_core as pc
from replay_lib import (replay, make_concepts_after, add_concept_scrolls,
                        recompute_index, NI_TOLERANCE)

HERE = Path(__file__).resolve().parent
FILING = [f"1.1.1/1.1.1/59.1.{i}" for i in range(1, 7)] + \
         [f"1.1.1/1.1.1/59.2.{i}" for i in (1, 2)] + \
         ["1.1.1/1.1.1/59.3.1"]
SOURCE = ("Paper 041 (Keles, 'Ephyra: A New Agentic Property-Based "
          "Testing Library' [Datadog blog; arXiv:2611.23282], 2026-11-24)")


def main():
    pre = HERE / "work" / "research-replay-p040.phextura"
    post = HERE / "work" / "research-post041.phextura"
    expected = pc.parse_file(post)
    shadow = pc.parse_file(pre)

    # The filing's new concepts, appended at the end of section 2.
    concepts = pc.load_registry(HERE.parent / "epistemic" / "registry.json")
    add_concept_scrolls(shadow, concepts, list(range(561, 575)))

    rep = replay(shadow, expected, FILING,
                 expected_entries=None,
                 entry_meta={
                     "paper": "Paper 041 (Keles, Ephyra [Datadog blog; arXiv:2611.23282], 2026-11-24) over the converted post-040 corpus",
                     "source": SOURCE,
                 },
                 ni_canonical=14 / 574, ni_tolerance=NI_TOLERANCE,
                 concepts_after=make_concepts_after(560))
    ok = rep["compared_diff"] == [] and not rep["ni_mismatch"]
    print("OK" if ok else "MISMATCH")
    if rep["compared_diff"]:
        print("compared_diff (first 10):", rep["compared_diff"][:10])
    if rep["ni_mismatch"]:
        print("NI mismatch:", rep["ni_mismatch"])
    print("recomputed novel index:", rep["recomputed_ni"],
          "vs canonical:", rep["canonical_ni"])
    pc.dump_file(HERE / "work" / "research-replay-p041.phextura", shadow)
    print("replay output written: work/research-replay-p041.phextura")
    print("manifest count:", rep["manifest_count"],
          "cumulative:", rep["cumulative"])
    print("index:", rep["index"])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

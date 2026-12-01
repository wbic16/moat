#!/usr/bin/env python3
"""Pass 3 of Singular fixes for Paper 010 ingestion."""
PATH = "/home/hatch/workspace/research-tracker/build_research_phext.py"

R = [
    ("The WEIGHTED way reweighs each logged", "The WEIGHTED way weighs again each logged", 1),
    ("all, the narrowest nets — ten-fold splitting ranks its fold", "all, the nets of least width — ten-fold splitting ranks its fold", 1),
    ("does not shrink as the dimension grows. Smaller holdouts", "does not shrink as the dimension grows. Smaller holdout runs", 1),
    ("the paper shows the wiggliness demand failing", "the paper shows the wiggle demand failing", 1),
    ("the narrowest net — the naive same-record", "the net of least width — the naive same-record", 2),
    ("it can be subtracted. Here the particle is a round of", "it can be taken away. Here the particle is a round of", 1),
    ("nearness of the choice follows: the true risk of the chosen step stands within a", "the choice itself is near: the true risk of the chosen\nstep stands within a", 1),
    ("Two spendings of the same judge matter. The criterion is", "The same judge is spent two ways. The criterion is", 1),
    ("repricing a record by the ratio of two rules", "pricing a record again by the ratio of two rules", 2),
    ("conditions, and the error of the uncorrected price (H),", "conditions, and the error of the price with no correction (H),", 1),
    ("training leftovers about 0.59. Against single holdouts", "training leftovers about 0.59. Against single holdout runs", 1),
    ("The record outgrows the dimension (§5; J.10): normalized", "The record grows past the dimension (§5; J.10): normalized", 1),
    ("at 0.0004 to 0.0025 where the bias of the uncorrected price", "at 0.0004 to 0.0025 where the bias of the price with no correction", 1),
    ("vanishing-fraction holdouts is named open by the paper", "vanishing-fraction holdout runs is named open by the paper", 1),
    ("the third weighing in a row to foretell a", "the third weighing in a row to have foretold a", 1),
    ("working inside attention — the same repricing move in", "working inside attention — the same move, pricing again, in", 1),
    ("weighing stands in the log of the quest, commit 329dbb3;", "weighing stands in the log of the quest, under its seal;", 1),
    ("early importance-weighted readings of logged bandits;", "early importance-weighted readings of logged bandit records;", 1),
    ("high-dimensional walks; Han's theory of gradient", "high-dimensional walks; the theory of Han on gradient", 1),
    ("postdoctoral researcher at RIKEN AIP since 2024, in\nImaizumi's team, with a standing line on the dynamics", "researcher at RIKEN AIP since 2024, in\nthe team of Imaizumi, with a standing line on the dynamics", 1),
    ("shared walk, and those leanings are left open by the", "shared walk, and that leaning is left open by the", 1),
    ("outgrowing the dimension, recover the oracle floor as", "growing past the dimension, recover the oracle floor as", 1),
    ("context law with the moments tamed, or does the roundness\nof the bell law carry weight", "context law with the moments tamed, or does the bell law,\nin being round, carry weight", 1),
    ("RIKEN AIP since 2024, after his doctorate, in the team", "RIKEN AIP since 2024, in the team", 1),
]

text = open(PATH, encoding="utf-8").read()
misses = []
for old, new, want in R:
    got = text.count(old)
    if got != want:
        misses.append((want, got, old[:70]))
        continue
    text = text.replace(old, new)
open(PATH, "w", encoding="utf-8").write(text)
print(f"applied {len(R) - len(misses)}/{len(R)}")
for want, got, old in misses:
    print(f"MISS want={want} got={got}: {old!r}")

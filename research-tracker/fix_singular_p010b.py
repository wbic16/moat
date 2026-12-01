#!/usr/bin/env python3
"""Pass 2 of Singular fixes for Paper 010 ingestion."""
PATH = "/home/hatch/workspace/research-tracker/build_research_phext.py"

R = [
    # narrative / map / pass log
    ("is refitted on all the data. In its place the paper", "is fitted again on all the data. In its place the paper", 1),
    ("grade on it, refit on all — prices a smaller model than", "grade on it, fit again on all — prices a smaller model than", 1),
    ("and its rankings can turn over on\nrefitting (1.2.111)", "and its rankings can turn over when\nthe model is fitted again (1.2.111)", 1),
    ("The correction subtracts the echo,", "The correction takes away the echo,", 1),
    ("is this\ncluster's question with the roles turned", "is the question\nof this cluster with the roles turned", 1),
    ("the same move as the weight that reprices a logged\nrecord", "the same move as the weight that prices a logged\nrecord for another rule", 1),
    ("no standing moved — Paper 010 refutes two", "no standing moved — Paper 010 finds against two", 1),
    ("there was no standing to lose; the refutations stand\nin the new concepts", "there was no standing to lose; the findings stand\nin the new concepts", 1),
    ("gained its seventeenth entry; the researchers gained", "gained its next entry; the researchers gained", 1),
    # concepts 1.2.110-116
    ("The logged risk prices squared error on the record, weighed\nby the importance weights;", "The logged risk prices error on the record by its\nsquare, weighed by the importance weights;", 1),
    ("under the rule's own\nweighing. Everything else", "under the own weighing of the rule itself.\nEverything else", 1),
    ("then refit on the whole record and ship", "then fit again on the whole record and ship", 1),
    ("— nine\ntenths of the record, for ten-fold splitting —", "— nine parts in\nten of the record, for ten-fold splitting —", 1),
    ("and the refit then ships the worse model with the\njudge's blessing.", "and the model fitted again then ships the worse\nmodel, with the blessing of the judge.", 1),
    ("candidate stopping steps, noiseless rewards, the\nnarrowest nets", "candidate stopping steps, rewards with no noise at\nall, the narrowest nets", 1),
    ("pricing a model fitted on less, noisier for its\nsmallness — in the runs", "pricing a model fitted on less, and the\nweaker for it — in the runs", 1),
    ("part of what it says is the round's own\necho — its reward is already inside", "part of what it says is the own echo of that round\n— its reward is already inside", 1),
    ("Evenness of small\nerrors is not enough; the supremum remembers what the", "Small errors, spread evenly, are not\nthe supremum remembers what the", 0),  # placeholder guard, fixed below
    ("proportional to the squared length of its context", "proportional to the square of the length of its context", 1),
    ("(that is the leave-one-out refit, priced at one walk per\nround)", "(that is the leave-one-out fitting again, priced at\none walk per round)", 1),
    ("step's state answers to each earlier step's pushes,\ngathered into blocks that are triangular — each step\nanswers only to steps before it — with determinant one,", "state answers to the pushes of each earlier step,\ngathered into blocks — each step answers only to steps\nbefore it — with determinant one,", 1),
    ("Onsager's reaction term — the part of a field", "the reaction term of Onsager — the part of a field", 1),
    ("The paper's check of exactly that: refit the nets with\none round left out, and the corrected prediction's\ndistance to the refit falls", "The paper's check of exactly that: fit the nets again\nwith one round left out, and the distance of the\ncorrected prediction to that second fit falls", 1),
    ("prediction's distance stands near 1.17, unmoved.", "distance stands near 1.17, unchanged.", 1),
    ("of squared leftovers at the corrected predictions", "of the squares of leftovers at the corrected predictions", 2),
    ("the residuals of rounds priced by predictions", "the leftovers of rounds priced by predictions", 1),
    ("the chosen step's true\nrisk stands within a vanishing term of the best step on", "the true risk of the chosen step stands within a\nvanishing term of the best step on", 1),
    ("against the same criterion\nunweighed, for every target rule tried.", "against the same criterion with\nthe weighing left off, for every target rule tried.", 1),
    ("One walk per arm, no refits: the runs price it", "One walk per arm, no second walks: the runs price it", 1),
    ("and ADR's bias intervals hold zero", "and the bias intervals of ADR hold zero", 1),
    ("what is not proved is how ADR's error is shaped around its", "what is not proved is how the error of ADR is shaped around its", 1),
    ("the shape of ADR's own\nwander around the truth", "the shape of the own wander\nof ADR around the truth", 1),
    ("chosen model has variance no more than the floor's\nvariance plus a term", "chosen model has variance no more than the variance\nof the floor plus a term", 1),
    ("In the paper's runs where the record\noutgrows the dimension, ADR's error, measured in units", "In the paper's runs where the record grows\npast the dimension, the error of ADR, measured in units", 1),
    ("covariances among its corrected scores, the bell law it\nmight obey", "how its corrected scores lean on each other, the bell\nlaw it might obey", 1),
    ("The classical limit (the record outgrowing the\ndimension without bound)", "The classical limit (the record growing past the\ndimension without bound)", 1),
    # foundations
    ("the measure of that unsettledness: a number between 0", "the measure of how unsettled a thing is: a number\nbetween 0", 1),
    ("the\nsquared gap between a guess and the truth is the loss", "the square\nof the gap between a guess and the truth is the loss", 1),
    ("The RISK of\na guesser is the expectation of its loss", "The RISK of\na guessing model is the expectation of its loss", 1),
    ("the same promise read on draws the guesser never saw", "the same promise read on draws the model never saw", 1),
    ("A risk always belongs to a guesser and a\ndistribution together", "A risk always belongs to a model and a\ndistribution together", 1),
    ("A record made by one rule can be repriced for another by", "A record made by one rule can be priced again for another by", 1),
    ("every average settles: errors wash out, and the old", "every average comes to rest: errors wash out, and the old", 1),
    ("theorems are proved on — and the cloud's roundness is", "theorems are proved on — and that the cloud is round is", 1),
    # machines area 1.5.2
    ("the model refitted on\nthe whole record and shipped", "the model fitted again on\nthe whole record and shipped", 2),
    ("need not survive\nthe refit, because the risk itself moves with the share", "need not survive\nthe fitting again, because the risk itself moves with the share", 1),
    ("growing table of covariances — how the walk's states at\neach pair of steps lean on each other, on the truth's\ndirection, and on the target rule's index. Moves: the\nrecursion — each next state carried as a Gaussian draw\nwith the table's covariances, the table updated from the\ndraw.", "growing table of how the states of the walk at each\npair of steps lean on each other, on the direction of\nthe truth, and on the index of the target rule. Moves:\nthe recursion — each next state carried as a Gaussian\ndraw leaning as the table says, the table updated from\nthe draw.", 1),
    # chapter 17.1.1
    ("named probability and statistics the sharpest\ngap: 18 of 109 concepts", "named probability and statistics the area the map\nlacked most: 18 of 109 concepts", 1),
    ("its rankings can turn over when the model is refitted\non all the data (1.2.111)", "its rankings can turn over when the model is fitted\nagain on all the data (1.2.111)", 1),
    # chapter 17.1.2
    ("descent on the the loss of squares, arm by arm over a fixed finite\ngrid of steps", "descent on the loss of squares, arm by arm, over a\nfixed finite grid of steps", 1),
    ("the corrected state subtracts, step\nby step, the weighted sum of the own past loss gradients of the walk\ngradients at that round, with response coefficients", "the corrected state takes away, step\nby step, the weighted sum of the own past loss gradients\nof the walk at that round, with response coefficients", 1),
    ("over\ntriangular blocks — post-processing", "over blocks\nthat answer only backward — post-processing", 1),
    ("The adjusted predictions use the corrected state on a\nown arm of that round", "The adjusted predictions use the corrected state on the\nown arm of that round", 1),
    ("the correction is owed: constant rewards, one gradient step,", "the correction must be paid: constant rewards, one gradient step,", 1),
    ("the failure of even stochastic settling over\nthe paper's own net class", "the failure of even stochastic coming to rest over\nthe paper's own net class", 1),
    ("the gap between ADR and ADM pricing the model's own\nshortfall (Corollary H.2, at 1.2.115)", "the gap between ADR and ADM, pricing how far the\nfitted model stands from the truth (Corollary H.2, at 1.2.115)", 1),
    ("are tracked by expectations over a jointly Gaussian\nsequence whose covariances are the walk's summary.", "are tracked by expectations over a Gaussian sequence\nwhose parts lean together, the leaning table the summary\nof the walk.", 1),
    ("would price the weighting wrong.", "would price the weights wrong.", 1),
    ("fit, judge, refit. Gap, stated by the paper: the last", "fit, judge, fit again. Gap, stated by the paper: the last", 1),
    ("growing table of covariances — how the walk's states at\neach pair of steps lean on each other, on the truth's\ndirection, and (this paper's addition) on the target\nrule's index. Moves: the recursion — each next state is\ncarried as a Gaussian draw with the table's covariances,\nand the table is updated from the draw.", "growing table of how the states of the walk at each\npair of steps lean on each other, on the direction of\nthe truth, and (the addition of this paper) on the index\nof the target rule. Moves: the recursion — each next\nstate is carried as a Gaussian draw leaning as the table\nsays, and the table is updated from the draw.", 1),
    # chapter 17.1.3
    ("All runs as the paper reports them: synthetic bandits,", "All runs as the paper reports them: synthetic bandit games,", 1),
    ("training residuals about 0.59", "training leftovers about 0.59", 1),
    ("the holdouts' risk\nerror at 2048 is 0.553 and 0.302", "the risk error of the holdout\nruns at 2048 is 0.553 and 0.302", 1),
    ("the\nholdouts are cheaper; the correction is righter.", "the\nholdout runs are cheaper; the correction is more nearly right.", 1),
    ("against the\nunweighed corrected criterion, and by 0.027 to 0.029", "against the corrected\ncriterion with the weighing left off, and by 0.027 to 0.029", 1),
    ("the corrected rule's\nregret is the lower in every rule-and-dimension setting.", "the regret of the corrected rule\nis the lower in every rule-and-dimension setting.", 1),
    ("ADR's price and\nthe corrected cross-fitted price stand near each other\n(0.0183 against 0.0185 root mean squared error at 2048)", "the price of ADR and\nthe corrected cross-fitted price stand near each other\n(0.0183 against 0.0185 root-mean-square error at 2048)", 1),
    ("ADR's error falls toward\nthe floor as the ratio grows", "the error of ADR falls toward\nthe floor as the ratio grows", 1),
    ("and ADR's bias stands\nat 0.0004 to 0.0025 where the bias of the uncorrected price", "and the bias of ADR stands\nat 0.0004 to 0.0025 where the bias of the uncorrected price", 1),
    ("a heavy-tailed\nlaw), the corrected error still falls", "a law with heavy\ntails), the corrected error still falls", 1),
    ("corrected predictions track the refitted-without-\nthe-round predictions closer as the dimension grows", "corrected predictions track the predictions of walks\nfitted again without that round, closer as the\ndimension grows", 1),
    ("the error and regret of the corrected criterion\nregret still fall with dimension", "the error and regret of the corrected criterion\nstill fall with dimension", 1),
    # chapter 17.1.4
    ("the shape of ADR's own fluctuations in the regime it\nworks in (Q48)", "the shape of the own fluctuations of ADR in the regime\nit works in (Q48)", 1),
    ("widths or depths\nthat grow; steps taken by sampling", "a width or depth\nthat grows; steps taken by sampling", 1),
    ("not the wander of one\nrecord's price.", "not the wander of the price of one record.", 1),
    # chapter 17.1.5
    ("and those\nleanings are unpriced (Q48)", "and that leaning\nis unpriced (Q48)", 1),
]

text = open(PATH, encoding="utf-8").read()
misses = []
for old, new, want in R:
    if want == 0:
        continue
    got = text.count(old)
    if got != want:
        misses.append((want, got, old[:70]))
        continue
    text = text.replace(old, new)
open(PATH, "w", encoding="utf-8").write(text)
print(f"applied {len([r for r in R if r[2] > 0]) - len(misses)}/{len([r for r in R if r[2] > 0])}")
for want, got, old in misses:
    print(f"MISS want={want} got={got}: {old!r}")

#!/usr/bin/env python3
"""Singular fix pass for Paper 013 texts (pattern of fix_singular_p010.py).
Each entry: (old, new, expected_count). Reports misses; applies hits."""
import sys

PATH = "/home/hatch/workspace/research-tracker/build_research_phext.py"

R = [
    # --- narrative ---
    ("cluster O in three days: the cluster's triptych is\ncomplete.", "cluster O in three days: the cluster stands\npriced three ways, and the piece is complete.", 1),
    ("Paper 010 priced a judgment's bias, Paper", "Paper 010 priced the bias of a judgment, Paper", 1),
    ("012 an estimator's error at the case in hand; this", "012 the error of an estimator at the case in hand; this", 1),
    ("paper prices the judging's own spread.", "paper prices the own spread of the judging.", 1),
    ("it trains the scorers —", "it trains the fits that score —", 1),
    ("which balanced dealing, K-fold's,\ndoes not add", "which balanced dealing — the dealing of K-fold —\ndoes not add", 1),
    ("And the grade settles to the\nbell law carrying the identity's full variance —", "And the grade ends at the\nbell law carrying the full variance of the identity —", 1),
    ("against which the field's standing ways of reading\nthat variance are audited", "against which the standing ways of the field of reading\nthat variance are audited", 1),
    ("read only the validation term and miss what\nrefitting adds.", "read only the validation term and miss what\nfitting again adds.", 1),
    # --- ledger ---
    ("the pricing of a judging's spread — and every", "the pricing of the spread of a judging — and every", 1),
    ("and its spread — and the spread's reading is", "and its spread — and the reading of the spread is", 1),
    ("practical reading of the identity's parts stands\nunbuilt (Q57)", "practical reading of the parts of the identity stands\nnot yet built (Q57)", 1),
    # --- concept map ---
    ("the pricing of a judging's spread, beside the", "the pricing of the spread of a judging, beside the", 1),
    ("and the classifier's\nreport card (1.3.38)", "and the report card of the classifier\n(1.3.38)", 1),
    ("the paper's terms are the field's plain\nwords", "the paper's terms are the plain words of the field", 1),
    ("stands inside the cluster's own\nbridges", "stands inside the own bridges of the cluster", 1),
    ("and the audit of a grade's\nreading reaches cluster A", "and the audit of the reading of a grade\nreaches cluster A", 1),
    # --- detection list ---
    ("its optimality law, weighed as one design remark,\nand the pairwise storey, weighed as a case of the", "its law of being best, weighed as one design remark,\nand the part for pairs, weighed as a case of the", 1),
    ("reading stands corrected in the skim's favor", "reading stands corrected in favor of the skim", 1),
    ("is now the skim's named\nfailure", "is now the named failure of the skim", 1),
    # --- concept 131 ---
    ("the split's own share of the\nestimate times its share of that split's training\nset.", "the own share of the split in the\nestimate times its share of the training set of that split.", 1),
    # --- concept 132 ---
    ("that deals uneven weights pays for the unevenness in\nvariance", "that deals uneven weights pays for the uneven dealing in\nvariance", 1),
    ("their covariance is the third constant", "their co-movement is the third constant", 1),
    ("governs much of the field's older\npractice", "governs much of the older practice of the field", 1),
    ("where a walk's reading of a case is bent by the case", "where the reading of a case by a walk is bent by the case", 1),
    # --- concept 133 ---
    ("sigma_V^2 times the sum of the squared validation weights", "sigma_V^2 times the sum of the squares of the validation weights", 1),
    ("sigma_T^2 times the sum of the squared training\nweights", "sigma_T^2 times the sum of the squares of the training\nweights", 1),
    ("nonnegative, so every stopping point of the series is", "never below zero, so every stopping point of the series is", 1),
    ("read partway and never overstates what it has read.", "read partway and never states more than what it has read.", 1),
    ("by squared error, each held-out score is a square in", "by square error, each held-out score is a square in", 1),
    ("The identity is this cluster's second floor.", "The identity is the second floor of this cluster.", 1),
    ("bounds what a judge's answer can be worth", "bounds what the answer of a judge can be worth", 1),
    ("the identity prices what a judge's answer costs to", "the identity prices what the answer of a judge costs to", 1),
    ("fixes the splits and varies", "fixes the splits and changes", 1),
    # --- concept 135 ---
    ("read at the orders where K-fold's\nsplit noise lives", "read at the orders where the split noise of K-fold\nlives", 1),
    ("in the departures with the covariance of the two", "in the departures with the co-movement of the two", 1),
    ("is the IMBALANCE PENALTY, Q_D. It is nonnegative for", "is the IMBALANCE PENALTY, Q_D. It is never below zero for", 1),
    ("validation counts by draw, and their penalties fall", "validation counts by draw, and the penalty falls for each", 1),
    # --- concept 136 ---
    ("The field's standing worry about K-fold is that more", "The standing worry of the field about K-fold is that more", 1),
    ("1.2.133 shows the worry misreads where overlap acts.", "1.2.133 shows the worry reads the action of overlap wrong.", 1),
    ("Overlap makes held-out scores covary, through", "Overlap makes held-out scores move together, through", 1),
    ("covariances total (sigma_T^2 + 2 gamma_0)/n at first", "co-movements total (sigma_T^2 + 2 gamma_0)/n at first", 1),
    ("because every observation's\ntraining effect enters", "because the training effect of every observation\nenters", 1),
    ("when the combined influence of 1.2.132 settles to\na limit", "when the combined influence of 1.2.132 comes to rest at\na limit", 1),
    ("and not only on its training set — a ridge\npenalty set at c times n, dealt to a training set of\nsize pn, bites", "and not only on its training set — a penalty\nset at c times n, of the kind that pulls the fit in,\ndealt to a training set of size pn, bites", 1),
    ("pair covariance xi is not positive", "pair co-movement xi is not positive", 1),
    ("read through 1.2.134, converges to K-fold's own\nsampling variance — never to leave-one-out's.", "read through 1.2.134, converges to the own\nsampling variance of K-fold — never to that of leave-one-out.", 1),
    ("the first and third of its terms nonnegative and", "the first and third of its terms never below zero and", 1),
    # --- concept 137 ---
    ("# Pairwise metrics — when the unit of judging is a pair", "# Pair metrics — when the unit of judging is a pair", 1),
    ("shows standing negative. For pairwise metrics the", "shows standing negative. For metrics of pairs the", 1),
    ("pairwise case is Theorem 3 of the paper", "case of pairs is Theorem 3 of the paper", 1),
    ("the part of a pair's score that stands", "the part of the score of a pair that stands", 1),
    ("pairwise metric then behaves as a case metric with", "metric of pairs then behaves as a case metric with", 1),
    ("interaction's spread divided by the product of the", "the spread of the interaction divided by the product of the", 1),
    ("than ordinary class-stratified K-fold at the same", "than ordinary K-fold dealt class by class at the same", 1),
    ("LEAVE-PAIR-OUT — the pairwise leave-one-out, which", "LEAVE-PAIR-OUT — the leave-one-out for pairs, which", 1),
    ("only the cases: the dealing of 1.2.131 has a second\nstorey.", "only the cases: the dealing of 1.2.131 has a second\npart, for the pairs.", 1),
    # --- concept 138 ---
    ("# Normality and the audit of variance estimators — what an interval must carry", "# The bell limit and the audit of variance estimators — what an interval must carry", 1),
    ("theorem says what shape the estimate's own spread", "theorem says what shape the own spread of the estimate", 1),
    ("and one observation's effect leans on the", "and the effect of one observation leans on the", 1),
    ("estimate, scaled by the root of n, settles to the bell", "estimate, scaled by the root of n, ends at the bell", 1),
    ("field's standing estimators. The standard estimate —", "standing estimators of the field. The standard estimate —", 1),
    ("C_ell = (sigma_T^2 + 2 gamma_0)/n, the covariance", "C_ell = (sigma_T^2 + 2 gamma_0)/n, the co-movement", 1),
    ("that holds each fold's fit fixed, miss the same", "that holds the fit of each fold fixed, miss the same", 1),
    ("the sharpness of its price at the case in hand", "how sharp its price is at the case in hand", 1),
    # --- foundation 158 ---
    ("the influence is the part of the number's\nexpected value that the one case accounts for.", "the influence is the part of the expected value\nof the number that the one case accounts for.", 1),
    ("when it helps train\nthe scorer.", "when it helps train\nthe fit that does the scoring.", 1),
    ("which\ntheir covariance keeps.", "which\ntheir co-movement keeps.", 1),
    # --- foundation 159 ---
    ("over all nonempty subsets of the cases", "over all the subsets of the cases that are not empty", 1),
    # --- foundation 161 ---
    ("# Foundation: the bell limit — an average settles to the bell law", "# Foundation: the bell limit — an average ends at the bell law", 1),
    ("Add many small, independent movings of a number, none", "Add many small, independent moves of a number, none", 1),
    ("law (1.3.138), centered at the number's expected\nvalue", "law (1.3.138), centered at the expected\nvalue of the number", 1),
    ("settling is the bell limit — the central limit\ntheorem, in the field's words.", "coming to rest is the bell limit — the central limit\ntheorem, in the words of the field.", 1),
    ("value about nineteen times in twenty", "value about 19 times in 20", 1),
    ("that outweighs the rest, or movings that lean hard on", "that outweighs the rest, or moves that lean hard on", 1),
    ("can keep the shape from settling, and a", "can keep the shape from coming to rest, and a", 1),
    # --- areas 1.5.2 ---
    ("statistics: the pricing of a judging's spread):", "statistics: the pricing of the spread of a judging):", 1),
    ("Intended: repetition steadies the\ngrade. Actual: it steadies only the dealing's part", "Intended: repetition makes the grade\nsteady. Actual: it makes only the part of the dealing\nsteady", 1),
    ("make-up of every fit matches the ordinary design's.", "make-up of every fit matches that of the ordinary design.", 1),
    ("Intended: no pair left unjudged by the accident of", "Intended: no pair left without a judging by the accident of", 1),
    ("the bookkeeping that lets the variance be read to", "the keeping of the record that lets the variance be read to", 1),
    # --- areas 1.5.5 ---
    ("its own field, the pricing of a judging's spread.", "its own field, the pricing of the spread of a judging.", 1),
    ("imbalance penalty and the optimality of balanced\ndesigns; the fold-count laws and leave-one-out's\nfloor;", "imbalance penalty and balanced designs standing best;\nthe fold-count laws and the floor of leave-one-out;", 1),
    ("paired repair; normality with the full variance,", "paired repair; the bell limit with the full variance,", 1),
    ("and the audit of the field's variance estimators.", "and the audit of the variance estimators of the field.", 1),
    # --- chapter 20.1.1 ---
    ("the empirical checks, and the supplement's\nproofs and further results.", "the empirical checks, and the proofs of the supplement\nand its further results.", 1),
    ("pairwise scores the fold-count law turns, and a", "pair scores the fold-count law turns, and a", 1),
    ("settles to the bell law with the identity's full\nvariance, which the field's standing variance\nestimators are audited against", "ends at the bell law with the full\nvariance of the identity, against which the standing variance\nestimators of the field are audited", 1),
    # --- formal core 20.1.2 ---
    ("split's share of the estimate times 1/|T_r|.", "share of the split in the estimate times 1/|T_r|.", 1),
    ("the training share uses the case's count in\nthe resample over n.", "the training share uses the case's count in\nthe sample drawn again, over n.", 1),
    ("dealing independent of the data (for pairwise\nscores, of the covariates given the labels); the", "dealing independent of the data (for pair\nscores, of what each case carries, given the labels); the", 1),
    ("A3: the bootstrap's fit\nanswers to a case's count in the resample as the", "A3: the fit of the bootstrap\nanswers to a case's count in the sample drawn again as the", 1),
    ("A4: the pairwise form of\nA2(i), with the composition-indexed constants\nsettling as m grows. A5: the two influences settle in", "A4: the form of\nA2(i) for pairs, with the composition-indexed constants\ncoming to rest as m grows. A5: the two influences come to rest in", 1),
    ("set S of k >= 2 cases is a sum of that order's\nweights times that order's kernels", "set S of k >= 2 cases is a sum of the weights of that order\ntimes the kernels of that order", 1),
    ("of that order's\nconstants times that order's role moments", "of the constants of that order\ntimes the role moments of that order", 1),
    ("v_i^2, w_i^2, v_i w_i. Each term is nonnegative.", "v_i^2, w_i^2, v_i w_i. Each term is never below zero.", 1),
    ("THEOREM 3 + COROLLARY 1 (pairwise; 1.2.137). Given", "THEOREM 3 + COROLLARY 1 (for pairs; 1.2.137). Given", 1),
    ("pairwise metric reads as a case metric with constants", "metric of pairs reads as a case metric with constants", 1),
    ("sigma_A^2, sigma_T^2, gamma_A, and stratified K-fold", "sigma_A^2, sigma_T^2, gamma_A, and K-fold dealt by kind", 1),
    ("and under A2 at order k optimality up to o(n^{-k})", "and under A2 at order k the law of being best, up to o(n^{-k}),", 1),
    ("(Corollary 4). For pairwise scores the pair-coverage", "(Corollary 4). For pair scores the pair-coverage", 1),
    ("THEOREM 5 (normality; 1.2.138). Under A1, when", "THEOREM 5 (the bell limit; 1.2.138). Under A1, when", 1),
    ("n Var(R-hat_D | I) settles to V and the difference", "n Var(R-hat_D | I) comes to rest at V and the difference", 1),
    ("centered estimate settles to the bell law with", "centered estimate ends at the bell law with", 1),
    ("with V = V_infinity +\nlim n Q_D.", "with V = V_infinity +\nthe limit of n Q_D.", 1),
    ("R. M3 — the paired design (stated, for pairwise", "R. M3 — the paired design (stated, for pair", 1),
    ("order, each order's part dealt its own weights; the", "order, the part of each order dealt its own weights; the", 1),
    # --- worked cases 20.1.3 ---
    ("set; judge by squared error (for a two-kind outcome,", "set; judge by square error (for a two-kind outcome,", 1),
    ("form the field holds for leave-one-out's variance,", "form the field holds for the variance of leave-one-out,", 1),
    ("identity's own value to four digits.", "own value of the identity to four digits.", 1),
    ("squared error, the Brier score, and the within-fold", "square error, the Brier score, and the within-fold", 1),
    ("30 redraws: between 0.899 and 1.051", "30 fresh dealings: between 0.899 and 1.051", 1),
    ("finite-training correction added, the totals stand at", "finite-training correction added, the total variances stand at", 1),
    ("0.994-1.004 for squared error and 0.986-1.002 for the", "0.994-1.004 for square error and 0.986-1.002 for the", 1),
    ("a fixed-model formula omits, sigma_T^2 + 2 gamma_0,", "a fixed-model formula leaves out, sigma_T^2 + 2 gamma_0,", 1),
    ("fold counts order as the paper's laws say: totals\nfall from two folds", "fold counts order as the laws of the paper say: the total variances\nfall from two folds", 1),
    ("an independent dealing's 6.07e-5, on a sampling", "6.07e-5 for an independent dealing, on a sampling", 1),
    ("fitting it removes six sevenths of the split noise,", "fitting it removes six parts in seven of the split noise,", 1),
    ("sampling variances agree to 0.1%", "sampling variance agrees to 0.1%", 1),
    ("CASE 4 — NORMALITY WHERE THE DOMINANCE CONDITION", "CASE 4 — THE BELL LIMIT WHERE THE DOMINANCE CONDITION", 1),
    ("fitting under squared error: the joint effects carry", "fitting under square error: the joint effects carry", 1),
    ("a share of the variance that does not fall below the\nfirst order's — n rho_n", "a share of the variance that does not fall below\nthat of the first order — n rho_n", 1),
    ("is the identity's value within 1%, the pair share", "is the value of the identity within 1%, the pair share", 1),
    ("stands at 0.405 at every n, skewness falls from 0.31", "stands at 0.405 at every n, its lean falls from 0.31", 1),
    ("interval that omits the pair block covers at", "interval that leaves out the pair block covers at", 1),
    ("0.870-0.871, the shortfall the audit of 1.2.138", "0.870-0.871, the gap the audit of 1.2.138", 1),
    # --- results 20.1.4 ---
    ("penalty and the optimality of balanced designs order\nby order (Theorem 4)", "penalty and balanced designs standing best, order\nby order (Theorem 4)", 1),
    ("and normality with the full variance (Theorem 5) —", "and the bell limit with the full variance (Theorem 5) —", 1),
    ("and need a treatment of their own. Second, pairwise\nscores are covered only when", "and need a treatment of their own. Second, pair\nscores are covered only when", 1),
    ("design and the labels: the concordance index under\ncensoring, whose pairs the data themselves choose,", "design and the labels: the agreement index under\ncensoring, whose pairs the data themselves choose,", 1),
    ("xi, the covariance of the two kinds of pair", "xi, the co-movement of the two kinds of pair", 1),
    ("influence's spread settles as training grows, stands\nnonnegative for the sample mean and negative for a\nbuilt fixed-shrinkage family.", "spread of the combined influence comes to rest as training grows, stands\nnever below zero for the sample mean and negative for a\nbuilt family shrunk by a fixed pull.", 1),
    ("that neither sign follows from convexity or from the", "that neither sign follows from the loss being convex or from the", 1),
    ("setup in general: leave-one-out's floor is a", "setup in general: the floor of leave-one-out is a", 1),
    ("variance from one run's held-out scores exists", "variance from the held-out scores of one run exists", 1),
    ("the audit's floor). What consistent readings of the", "the floor of the audit). What consistent readings of the", 1),
    # --- revisions 20.1.5 ---
    ("influences are the identity's constants); 1.2.133 to", "influences are the constants of the identity); 1.2.133 to", 1),
    ("turns at pairs); 1.2.137 to 1.2.133 (the pairwise\nidentity is the identity, class by class)", "turns at pairs); 1.2.137 to 1.2.133 (the identity for pairs\nis the identity, class by class)", 1),
    ("1.2.133 (the audit reads the identity's terms);", "1.2.133 (the audit reads the terms of the identity);", 1),
    ("1.2.133 to 1.2.116 (the identity's sampling floor", "1.2.133 to 1.2.116 (the sampling floor of the identity", 1),
    ("estimators of the identity's parts for complex fits),", "estimators of the parts of the identity for complex fits),", 1),
    ("out (the penalty and its optimality law, weighed by", "out (the penalty and its law of being best, weighed by", 1),
    ("their own at 1.2.135; and the pairwise storey,", "their own at 1.2.135; and the part for pairs,", 1),
    # --- author check 20.1.6 ---
    ("Charter rule 15: (1) phext-friendliness — do the", "Charter rule 15: (1) the phext tie — do the", 1),
    ("and the supplement's proofs and further results —", "and the proofs and further results of the supplement —", 1),
    # --- synthesis 20.2.1 ---
    ("[synthesis] Cluster O now holds a triptych of\npricing", "[synthesis] Cluster O now holds three panels of\npricing", 1),
    ("Paper 010 priced a judgment's BIAS: what a rule is", "Paper 010 priced the BIAS of a judgment: what a rule is", 1),
    ("the reading's own echo corrected out. Paper 012", "the own echo of the reading corrected out. Paper 012", 1),
    ("priced an estimator's ERROR AT THE CASE: what the", "priced the ERROR of an estimator AT THE CASE: what the", 1),
    ("Paper 013 prices a judgment's\nSPREAD: what the grade itself wobbles by, split into", "Paper 013 prices the\nSPREAD of a judgment: what the grade itself moves by, split into", 1),
    ("[synthesis] The reflexive panel of Paper 010's\nsynthesis stands completed by this paper.", "[synthesis] The panel of Paper 010's\nsynthesis that turns back on the tracker stands completed by this paper.", 1),
    ("quest's own errors in its own terms. The skim's\nmisses across six weighings have not been split", "own errors of the quest in its own terms. The\nmisses of the skim across six papers weighed have not been split", 1),
    ("draw, and the draw's spread is the floor no design", "draw, and the spread of the draw is the floor no design", 1),
    ("equal weight — so the calibration's remaining error", "equal weight — so the remaining error of the calibration", 1),
    ("is the honest floor, and the rolling mean's slow fall", "is the honest floor, and the slow fall of the rolling mean", 1),
    ("asked whether the tracker's regime is the", "asked whether the regime of the tracker is the", 1),
    ("and its Wald interval — the Oracle's range — is", "and its Wald interval — the range of the Oracle — is", 1),
    ("trap (1.2.72) in the other is what an unpriced\nunevenness costs when nobody writes its penalty.", "trap (1.2.72) in the other is what uneven dealing\ncosts, unpriced, when nobody writes its penalty.", 1),
    # --- open questions 20.2.2 ---
    ("partly by judgment — the tracker's own Oracle range", "partly by judgment — the own Oracle range of the tracker", 1),
    ("Time order, kinship, place — the data of the field's\nworking problems lean", "Time order, kinship, place — the data of the working problems of the field\nlean", 1),
    ("pairwise identity needs the pairs fixed by the", "identity for pairs needs the pairs fixed by the", 1),
    ("design and the labels. The concordance index under\ncensoring — which pairs may be compared is decided", "design and the labels. The agreement index under\ncensoring — which pairs may be compared is decided", 1),
    ("influence's spread not rising as training grows).", "spread of the combined influence not rising as training grows).", 1),
    ("convexity of the loss, or smoothness of the fit, or", "the loss being convex, or smoothness of the fit, or", 1),
    ("and on it hangs whether leave-one-out's floor is a", "and on it hangs whether the floor of leave-one-out is a", 1),
    # --- standoff 20.3.1 ---
    ("Foundations this chapter's claims build on, in", "Foundations the claims of this chapter build on, in", 1),
    ("promises (the target R_{p,n}; the influences'\naveragings-out)", "promises (the target R_{p,n}; the averaging-out\nthat gives the influences)", 1),
    ("1.3.161 — the bell limit — an average settles to the", "1.3.161 — the bell limit — an average ends at the", 1),
]
R = [r for r in R if r[2] > 0]

src = open(PATH).read()
misses = []
for old, new, n in R:
    c = src.count(old)
    if c != n:
        misses.append((c, n, old[:70]))
    else:
        src = src.replace(old, new)
open(PATH, "w").write(src)
print(f"applied {len(R) - len(misses)}/{len(R)}")
for c, n, o in misses:
    print(f"MISS count={c} want={n}: {o!r}")

import pathlib, re
p = pathlib.Path("build_research_phext.py")
s = p.read_text()

PHRASES = [
    ("reorganization", "re-organization"),
    ("Reorganization", "Re-organization"),
    ("levels of sameness", "levels of being the same"),
    ("chain complexes", "chain systems"),
    ("mean squared error", "mean square error"),
    ("total MSE", "total mean square error"),
    ("MSE", "mean square error"),
    ("GNN", "graph network"),
    ("HLS", "high level synthesis"),
    ("Thm ", "Theorem "),
    ("(Thm", "(Theorem"),
    ("resp.", "in that order"),
    ("null-homotopic", "shrunk to nothing"),
    ("hairbrush", "brush"),
    ("A hairbrush: base = the handle, fiber = each bristle.", "A brush: base = the back of the brush, fiber = each hair of it."),
    ("multi-storey", "many floored"),
    ("surro gates", "surrogates"),
]
for a, b in PHRASES:
    s = s.replace(a, b)

WORDS = {
    "restated": "stated again", "ingested": "taken in", "ingest": "take in",
    "coordinators": "coordinators", "subcritical": "below the line",
    "gradual": "step by step", "assigns": "gives", "rationals": "fractions",
    "inspectable": "open to looking inside", "explicitness": "being stated out loud",
    "pragmas": "pragma instructions", "decompositions": "decompositions",
    "endogenously": "from inside itself", "pairwise": "two by two",
    "revises": "changes", "compaction": "pressing together", "finer": "more fine",
    "idiosyncrasies": "odd habits", "stream's": "of the stream",
    "supercooperative": "above the line in working together",
    "interpretable": "that can be read with sense", "regularizer": "balance penalty",
    "warmup": "warm up", "gated": "chosen by a gate", "retirements": "endings",
    "rarer": "more rare", "reverent": "full of respect", "uncounted": "not counted",
    "resonances": "likenesses that ring", "proposer": "one who puts a change forward",
    "envelopes": "outer reaches", "reproducibility": "being able to be copied again",
    "inf": "the smallest value", "concentrates": "piles up", "illustrative": "for showing",
    "supercompetent": "beyond the best single profile", "flatter": "less tall",
    "homoiconicity": "being written in the same stuff it works on",
    "executor": "the worker part", "amortization": "spreading of the cost",
    "allusion": "a pointing at other works without naming them",
    "uncommonness": "being uncommon", "repeatability": "being the same on a second run",
    "countermeasures": "steps taken against it", "ablation": "taking one part away to test it",
    "unbranched": "with no merging of sheets", "cyclically": "in a cycle",
    "integrally": "in whole numbers", "rationalization": "the move to fractions",
    "asphericity": "being aspherical", "bookkeeping": "record keeping",
    "bristle": "hair of the brush", "subplots": "side plots", "surrogates": "stand ins",
    "uncoordinated": "with no working together", "occupations": "kinds of work",
    "varies": "changes", "exogenous": "set from outside", "separability": "being able to be split",
    "datum": "single fact", "classifiable": "that can be sorted", "unmodelled": "not put into the model",
    "weaves": "ties together", "bibliographic": "paper", "inlined": "written into the text",
    "overgrown": "grown too large", "superseded": "replaced", "stub": "marker", "stubs": "markers",
    "housekeeping": "upkeep", "flattens": "makes less tall", "resizes": "changes the size of",
    "amortizes": "spreads the cost of", "survivable": "that can be lived through",
    "temporality": "time structure", "tidily": "in a tidy way", "gossipy": "full of gossip",
    "complexes": "systems", "reorganizes": "organizes again", "narrower": "more narrow",
    "inspected": "looked at", "recur": "come back", "productively": "to good effect",
    "widens": "gets wider", "conflation": "mixing up", "situate": "place",
    "unobserved": "not yet seen", "thinness": "thin reach", "examined": "looked at",
    "compressions": "compression passes", "elasticity": "stretch measure",
    "mediating": "standing between", "usefully": "in a useful way",
    "pipelining": "running in a pipeline", "endowments": "starting gifts",
    "jointly": "together", "dissolving": "melting away", "stylization": "styling",
    "dampen": "soften", "dearer": "costing more", "discontinuously": "in jumps",
    "shortfall": "gap", "tripled": "grew to three times the size",
    "decomposes": "breaks into parts", "employing": "using", "monotonically": "in one direction only",
    "sectional": "of a section", "mislead": "give the wrong idea", "confounded": "mixed up",
    "erases": "wipes out", "stratum": "layer", "executions": "runs", "improver": "part that improves",
    "manipulates": "works on", "precondition": "thing needed first", "disables": "turns off",
    "overwritten": "written over", "reversible": "that can be run backward",
    "authorize": "give the right to", "crossovers": "crossing points", "qualifiers": "added conditions",
    "forkable": "that can be forked", "ownable": "that can be owned", "portability": "how well a thing carries",
    "authorship": "who wrote a thing", "rewording": "putting in new words", "tidiness": "being tidy",
    "linearity": "straight line behavior", "narratorial": "of the narrator",
    "moralizing": "stating the moral", "intertextual": "between texts", "epilogues": "ending chapters",
    "tidiest": "most tidy", "denouements": "final endings", "bleakest": "most bleak",
    "operationalized": "turned into a working measure", "dedup": "merging of copies",
    "ordinal": "ordered", "unioned": "joined together", "featurization": "turning into features",
    "pooled": "gathered", "aggregating": "adding up", "stably": "in a stable way",
    "penalizing": "punishing", "lopsided": "one sided", "equator": "middle circle",
    "surjective": "onto every target", "connectedness": "being connected", "surjectivity": "being onto",
    "permutes": "cycles", "disjoint": "separate", "annular": "ring shaped",
    "trivializations": "choices of plain coordinates", "injective": "one to one",
    "homotopic": "able to be shrunk", "finely": "closely", "remainders": "what is left over",
    "smooths": "makes smooth", "locates": "places", "pretzel": "three handled shape",
    "finitely": "with a finite count", "wraparound": "wrapping around", "unrolled": "opened out",
    "superscript": "small raised mark", "invertible": "that can be undone", "chis": "chi values",
    "intersect": "cross", "additivity": "the adding rule", "handedness": "which hand it favors",
    "thickened": "made thick", "perpendicular": "at right angles", "thickening": "thick layer",
    "permute": "cycle", "sheeted": "with sheets", "permuted": "cycled",
    "parallelograms": "tiny flat shapes", "rigidly": "with no give",
    "equivalently": "which is the same as saying", "insisting": "holding that",
    "homologies": "homology groups", "wavefronts": "wave fronts", "legendrian": "special",
    "unilaterally": "on its own side alone", "uncopiable": "that can not be copied",
    "copiable": "that can be copied", "fenced": "inside a fence", "recomputed": "computed again",
    "uncached": "not cached", "stricter": "more strict", "falsely": "wrongly",
    "confusingly": "in a confusing way", "lopsidedness": "being one sided",
    "overconfidence": "being too sure", "regularizes": "adds a balance pressure",
    "totalling": "adding up to", "triples": "sets of three alike ones",
    "complementarity": "fitting together", "relaxes": "loosens", "misalignment": "being out of line",
    "forecasts": "predictions", "coincides": "agrees", "reallocate": "move to new uses",
    "undercuts": "cuts below", "mailboxes": "mail boxes", "sharpen": "make finer",
    "omits": "leaves out", "diagnostic": "fault finding", "improvable": "that can be improved",
    "uncomfortably": "in a way that is hard to wave away", "richness": "width",
    "buildable": "that can be built", "baselines": "comparison points",
    "unedited": "not edited", "ambivalent": "of two minds", "longitudinal": "over time",
    "readout": "reading", "improvers": "parts that improve", "generalizability": "how far it carries",
    "heterogeneity": "being of mixed kinds", "queueing": "lining up", "throttles": "slows itself",
    "analogues": "matches", "reuses": "uses again", "annexes": "adds as a new wing",
    "nonhomeomorphic": "not the same shape", "deferred": "put off", "checkable": "that can be checked",
    "erasable": "that can be erased", "weighting": "the giving of weights", "followable": "that can be followed",
    "regimes": "patterns", "minimality": "being minimal", "decompositions": "recipes in parts",
}
# possessives of common nouns: "the X's Y" -> "the Y of the X"; "a X's Y" -> "the Y of a X"
def poss(m):
    art, stem, nxt = m.group(1), m.group(2), m.group(3)
    if art.lower() == "the":
        return f"the {nxt} of the {stem}"
    return f"the {nxt} of {art} {stem}"
s = re.sub(r"\b(the|a|an) (\w+)'s (\w+)", poss, s, flags=re.I)

def sub_word(text, word, repl):
    pat = re.compile(r"\b" + re.escape(word) + r"\b", re.I)
    def f(m):
        o = m.group(0)
        return repl[0].upper() + repl[1:] if o[0].isupper() else repl
    return pat.sub(f, text)

for w, r in WORDS.items():
    if w == "coordinators":
        continue
    s = sub_word(s, w, r)

p.write_text(s)
print("rewrite v1 applied")

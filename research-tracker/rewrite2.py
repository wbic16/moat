import pathlib, re
p = pathlib.Path("build_research_phext.py")
s = p.read_text()
names = set(open("singular-names.txt").read().split()) | {"will"}

# restore collateral from HLS replacement inside the benchmark name
s = s.replace("high level synthesisyn", "HLSyn")

PHRASES = [
    ("extend its chapter's standoff list accordingly", "extend the standoff list of its chapter accordingly"),
    ("Each chapter's Section 3 (its standoff references) lists", "Section 3 of each chapter (its standoff references) lists"),
    ("any one firm's market share", "the market share of any one firm"),
    ("an AI-only firm's average product", "the average product of an AI-only firm"),
    ("the using firm's", "of the firm that uses it, the"),
    ("dw/dtheta = technology effect", "the change in the wage as AI improves = technology effect"),
    ("exo's", "of Exo"), ("Exo's", "Of Exo"),
    ("wave fronts and of thermodynamics' special curves", "waves moving out from a source, and of the heat science curves"),
    ("in a cycle cycled", "cycled in a cycle"),
    ("sheets are cycled", "sheets are moved in a cycle"),
]
for a, b in PHRASES:
    s = s.replace(a, b)

# determiner possessives, newline-tolerant
def poss(m):
    art, stem, nxt = m.group(1), m.group(2), m.group(3)
    if stem.lower() in names: return m.group(0)
    if art.lower() in ("the",):
        return f"the {nxt} of the {stem}"
    return f"the {nxt} of {art} {stem}"
s = re.sub(r"\b(the|a|an|every|any|each|one|no|its|this|that|their)\s+(\w+)'s\s+(\w+)", poss, s, flags=re.I)

# bare possessive fallback for common stems: "X's Y" -> "Y of the X"
COMMON = {"firm","chapter","member","human","item","node","benchmark","hospital","specialist","revision","format","form","scale","surface","ball","part","recipe","algebra","topology","homology","scroll","copy","coordinator","coordination","copyright","moe","fpga"}
def bare(m):
    stem, nxt = m.group(1), m.group(2)
    if stem.lower() not in COMMON: return m.group(0)
    return f"{nxt} of the {stem}"
s = re.sub(r"\b(\w+)'s\s+(\w+)", bare, s)

WORDS = {
    "sameness": "being the same", "likenesses": "echoes", "loosens": "eases",
    "fillings": "filling spaces", "empirics": "field evidence", "understates": "states too low",
    "verifies": "checks", "mlp": "prediction network", "mlps": "prediction networks",
    "moes": "MoE models", "fronts": "waves", "argmax": "the input that gives the largest value",
}
def sub_word(text, word, repl):
    pat = re.compile(r"\b" + re.escape(word) + r"\b", re.I)
    def f(m):
        o = m.group(0)
        return repl[0].upper() + repl[1:] if o[0].isupper() else repl
    return pat.sub(f, text)
for w, r in WORDS.items():
    s = sub_word(s, w, r)
p.write_text(s)
print("rewrite2 applied")

#!/usr/bin/env python3
"""Project 29, session 3: the registered count (SESSION3.md). Every search of a person as one line of four words: the answer the person gave
(eighteen phrases of the census list, or none), the word the officer wrote, what was looked for, what came of it. Usage:
  count3.py <folder of force/YYYY-MM.csv> <values2.json> <session3.json> <work's data.json>
A line that fewer than 10 searches share is not given. So that it cannot be had by subtraction either, what is held back under one answer and one
written word is always two lines or more and ten searches or more (or all there is, where all there is is less). Stdlib only."""
import sys, os, csv, glob, json
from collections import Counter, defaultdict
from multiprocessing import Pool

ANSWERS = [("White", "British", ("White - English", "White - White British")), ("White", "Irish", ("White - Irish", "White - White Irish")),
    ("White", "Gypsy or Irish Traveller", ("White - Gypsy",)), ("White", "any other White background", ("White - Any other",)),
    ("Mixed", "White and Black Caribbean", ("Mixed/Multiple ethnic groups - White and Black Caribbean", "Mixed - White and Black Caribbean")),
    ("Mixed", "White and Black African", ("Mixed/Multiple ethnic groups - White and Black African", "Mixed - White and Black African")),
    ("Mixed", "White and Asian", ("Mixed/Multiple ethnic groups - White and Asian", "Mixed - White and Asian")),
    ("Mixed", "any other Mixed background", ("Mixed/Multiple ethnic groups - Any other", "Mixed - Any other")),
    ("Asian", "Indian", ("Asian/Asian British - Indian", "Asian or Asian British - Indian")),
    ("Asian", "Pakistani", ("Asian/Asian British - Pakistani", "Asian or Asian British - Pakistani")),
    ("Asian", "Bangladeshi", ("Asian/Asian British - Bangladeshi", "Asian or Asian British - Bangladeshi")),
    ("Asian", "Chinese", ("Asian/Asian British - Chinese", "Chinese or other ethnic group - Chinese")),
    ("Asian", "any other Asian background", ("Asian/Asian British - Any other", "Asian or Asian British - Any other")),
    ("Black", "African", ("Black/African/Caribbean/Black British - African", "Black or Black British - African")),
    ("Black", "Caribbean", ("Black/African/Caribbean/Black British - Caribbean", "Black or Black British - Caribbean")),
    ("Black", "any other Black background", ("Black/African/Caribbean/Black British - Any other", "Black or Black British - Any other")),
    ("Other", "Arab", ("Other ethnic group - Arab",)), ("Other", "any other ethnic group", ("Other ethnic group - Any other", "Chinese or other ethnic group - Any other"))]
WRITTEN = ("White", "Black", "Asian", "Other", "Mixed", "none")
REASON = ("drugs", "weapons", "theft", "other", "none")
OUTCOME = ("nothing", "arrest", "other", "none")
NONE = len(ANSWERS)                             # the answer that is not there: an empty field, or "Not stated"

def answer(s):
    s = s.strip()
    if not s or "not stated" in s.lower(): return NONE
    for i, (_, _, st) in enumerate(ANSWERS):
        if s.startswith(st): return i
    raise SystemExit("an answer without a place: %r" % s)

def one(a):
    path, V = a; c = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not r["Type"].startswith("Person"): continue
            w = r["Officer-defined ethnicity"].strip() or "none"
            c[(answer(r["Self-defined ethnicity"]), WRITTEN.index(w), REASON.index(V["object"][r["Object of search"].strip()]), OUTCOME.index(V["outcome"][r["Outcome"].strip()]))] += 1
    return c

def hold_back(lines):
    """lines: {(reason, outcome): n} under one answer and one written word. Returns those held back."""
    order = sorted(lines, key=lambda k: (lines[k], k)); held = [k for k in order if lines[k] < 10]
    while held and (len(held) < 2 or sum(lines[k] for k in held) < 10) and len(held) < len(order): held.append(order[len(held)])
    return held

def main():
    src, vals, out, work = sys.argv[1:5]
    V = json.load(open(vals))["categories"]; T = Counter()
    with Pool() as p:
        for c in p.imap_unordered(one, [(q, V) for q in sorted(glob.glob(os.path.join(src, "*", "*.csv")))], chunksize=8): T.update(c)
    by = defaultdict(dict)
    for (a, w, o, r), n in T.items(): by[(a, w)][(o, r)] = n
    held = {(a, w) + k for (a, w), d in by.items() for k in hold_back(d)}
    kept = sorted(((k, n) for k, n in T.items() if k not in held), key=lambda x: (-x[1], x[0]))
    N = sum(T.values()); tot = lambda f: sum(n for k, n in T.items() if f(k))
    share = lambda f, g: (lambda b: tot(lambda k: f(k) and g(k)) / b if b else None)(tot(f))
    name = lambda k: [" - ".join(ANSWERS[k[0]][:2]) if k[0] < NONE else "none", WRITTEN[k[1]], REASON[k[2]], OUTCOME[k[3]]]
    res = {"searches_of_a_person": N, "lines": len(T), "lines_given": len(kept), "lines_held_back": len(held), "searches_held_back": sum(T[k] for k in held),
           "commonest": [name(k) + [n] for k, n in kept[:12]], "commonest_without_an_answer": next(name(k) + [n] for k, n in kept if k[0] == NONE),
           "share_of_the_hundred_commonest": sum(n for _, n in kept[:100]) / N,
           "same_word": tot(lambda k: k[0] < NONE and ANSWERS[k[0]][0] == WRITTEN[k[1]]), "answers": {}, "mixed_raw": {}}
    for a in range(NONE + 1):
        f = lambda k: k[0] == a
        res["answers"][" - ".join(ANSWERS[a][:2]) if a < NONE else "none"] = {"searches": tot(f),
            "nothing_of_known_outcomes": share(lambda k: f(k) and k[3] < 3, lambda k: k[3] == 0), "arrest_of_known_outcomes": share(lambda k: f(k) and k[3] < 3, lambda k: k[3] == 1),
            "reasons_of_known": {REASON[i]: share(lambda k: f(k) and k[2] < 4, lambda k: k[2] == i) for i in range(4)}}
    for a in range(4, 8):
        res["mixed_raw"][ANSWERS[a][1]] = {WRITTEN[w]: {q: share(lambda k: k[0] == a and k[1] == w and k[2] < 4, lambda k: k[2] == i) for q, i in (("weapons", 1), ("theft", 2))} for w in (0, 1)}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    json.dump({"answers": [list(a[:2]) for a in ANSWERS] + [["", ""]], "written": list(WRITTEN), "reason": list(REASON), "outcome": list(OUTCOME), "searches": N,
               "held_back": {"lines": len(held), "searches": sum(T[k] for k in held)}, "lines": [list(k) + [n] for k, n in kept]}, open(work, "w"), separators=(",", ":"), ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))

if __name__ == "__main__": main()

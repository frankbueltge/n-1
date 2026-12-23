#!/usr/bin/env python3
"""SELECTION.md, criterion 3: no cell under 10 is shown as a number. Applied to a results file after the check has compared it, so the
count stays as it was run and the committed file keeps the rule. Usage: mask.py <file.json> <top-level key> [...]. Stdlib only.
A share printed beside its base gives the cell away, so `mask.py shares` also closes the shares of explore1.json (force_years) and
explore1b.json (looked_at): "<10 of n" where the cell is under 10; in looked_at such a line keeps its largest share only."""
import json, sys

def save(p, d): json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)

if sys.argv[1] == "shares":
    X, B = json.load(open("explore1.json")), json.load(open("explore1b.json"))
    n, base = 0, {}
    for r in X["force_years"]:
        base[r[0], str(r[1]), "White"], base[r[0], str(r[1]), "Black"] = r[2], r[4]
        for i in (2, 4):
            if not isinstance(r[i + 1], str) and 0 < r[i] * r[i + 1] < 9.5: r[i + 1] = "<10 of %d" % r[i]; n += 1
    for k, v in B["looked_at"].items():
        force, year, _, word = k.rsplit(" ", 3)
        b = base.get((force, year, word))
        if b and any(0 < s * b < 9.5 for s in v.values() if not isinstance(s, str)):      # the rest would give the small cell away by subtraction
            top = max(v, key=lambda a: v[a])
            for a in v:
                if a != top: v[a] = "not given: a cell under 10 of %d" % b
            n += 1
    save("explore1.json", X); save("explore1b.json", B)
    print(n, "shares closed")
else:
    p, keys = sys.argv[1], sys.argv[2:]
    d = json.load(open(p)); n = 0
    def m(x):
        global n
        if isinstance(x, dict): return {k: m(v) for k, v in x.items()}
        if isinstance(x, int) and not isinstance(x, bool) and 0 < x < 10: n += 1; return "<10"
        return x
    for k in keys: d[k] = m(d[k])
    save(p, d)
    print(p, n, "cells masked")

#!/usr/bin/env python3
"""Project 29, session 1: the registered count (SELECTION.md). Usage: count1.py <folder of force/YYYY-MM.csv> <out.json>. Stdlib only."""
import sys, os, csv, json, glob
from collections import Counter, defaultdict
from multiprocessing import Pool

C_TYPE, C_DATE, C_OWN, C_OFF = "Type", "Date", "Self-defined ethnicity", "Officer-defined ethnicity"
PERSON = ("Person search", "Person and Vehicle search")
OWN = ("White", "Mixed", "Asian", "Black", "Other")
SHARED = ("White", "Black", "Asian", "Other")

def own_word(s):
    s = s.strip()
    if not s or "not stated" in s.lower(): return "none"
    for w in OWN:
        if s.startswith(w): return w
    return "unknown"

def one(path):
    force = os.path.basename(os.path.dirname(path))
    c = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            c[(force, r[C_DATE][:4], r[C_TYPE], r[C_OWN].strip(), r[C_OFF].strip())] += 1
    return c

def main(src, out):
    paths = sorted(glob.glob(os.path.join(src, "*", "*.csv")))
    tot = Counter()
    with Pool() as p:
        for c in p.imap_unordered(one, paths, chunksize=8): tot.update(c)
    types, phrase, offw = Counter(), Counter(), Counter()
    m, my, mf, ph = Counter(), defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    chinese = Counter()
    for (force, y, t, own, off), n in tot.items():
        types[t] += n
        if t not in PERSON: continue
        w, o = own_word(own), off or "none"
        phrase[own or "(empty)"] += n; offw[o] += n
        m[(w, o)] += n; my[y][(w, o)] += n; mf[force][(w, o)] += n; ph[own or "(empty)"][o] += n
        if "Chinese" in own: chinese[o] += n
    persons = sum(m.values())
    def comp(mm, minus=None):
        both = {k: v for k, v in mm.items() if k[0] in SHARED and k[1] in SHARED}
        n = sum(both.values()); d = sum(v for k, v in both.items() if k[0] != k[1])
        return n, d
    n, d = comp(m)
    # Chinese is counted apart (SELECTION.md): own word Asian or Other according to the phrase as found
    ch_n = ch_d = 0
    for own, cc in ph.items():
        if "Chinese" in own:
            for o, v in cc.items():
                if own_word(own) in SHARED and o in SHARED:
                    ch_n += v; ch_d += v if o != own_word(own) else 0
    n -= ch_n; d -= ch_d
    row = lambda w: {o: v for (a, o), v in sorted(m.items()) if a == w}
    def share(dct, k):
        s = sum(v for a, v in dct.items() if a != "none")
        return round(dct.get(k, 0) / s, 6) if s else None
    none_own = sum(v for (w, o), v in m.items() if w == "none")
    off_given = {o: sum(v for (w, a), v in m.items() if w not in ("none", "unknown") and a == o) for o in offw}
    res = {
        "files": len(paths), "forces": len({os.path.dirname(p) for p in paths}), "rows": sum(types.values()), "types": dict(types),
        "searches_of_a_person": persons,
        "own_none": none_own, "own_none_share": none_own / persons,
        "own_phrases": dict(phrase.most_common()), "officer_words": dict(offw.most_common()),
        "matrix_own_by_officer": {w: row(w) for w in OWN + ("none", "unknown")},
        "officer_present_where_own_given": 1 - off_given.get("none", 0) / sum(off_given.values()),
        "chinese_apart": dict(chinese),
        "comparable": n, "differ": d, "D": d / n,
        "written_as_something_else": {w: 1 - row(w).get(w, 0) / sum(row(w).get(o, 0) for o in SHARED) for w in ("White", "Black", "Other")},
        "by_phrase": {p: dict(c.most_common()) for p, c in sorted(ph.items())},
        "officer_black_share_where_own_none": share(row("none"), "Black"),
        "officer_black_share_where_own_given": share(off_given, "Black"),
        "by_year": {y: {"persons": sum(c.values()), "own_none": sum(v for (w, o), v in c.items() if w == "none"),
                        "comparable_incl_chinese": comp(c)[0], "differ_incl_chinese": comp(c)[1],
                        "mixed": {o: v for (w, o), v in sorted(c.items()) if w == "Mixed"}} for y, c in sorted(my.items())},
        "by_force": {f: ({"persons": sum(c.values()), "own_none": sum(v for (w, o), v in c.items() if w == "none"),
                         "officer_none": sum(v for (w, o), v in c.items() if o == "none"),
                         "comparable_incl_chinese": comp(c)[0], "differ_incl_chinese": comp(c)[1]}
                        if sum(c.values()) >= 100 else {"persons": "<100"}) for f, c in sorted(mf.items())},
    }
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("files", "forces", "rows", "types", "searches_of_a_person", "own_none", "comparable", "differ", "D")}, indent=1))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

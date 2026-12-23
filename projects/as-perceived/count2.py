#!/usr/bin/env python3
"""Project 29, session 2: the registered count (SESSION2.md). Stdlib only.
  count2.py values <folder> <values2.json>            lists every value of the four columns, all searches of a person, no ethnicity read
  count2.py count  <folder> <values2.json> <out.json> the count; stops if a value has no place in the list"""
import sys, os, csv, json, glob, math
from collections import Counter, defaultdict
from multiprocessing import Pool

COLS = {"object": "Object of search", "legislation": "Legislation", "outcome": "Outcome", "clothes": "Removal of more than just outer clothing",
        "gender": "Gender", "age": "Age range"}
# feature: (column, the category that counts as yes)
FEAT = {"drugs": ("object", "drugs"), "weapons": ("object", "weapons"), "theft": ("object", "theft"), "section60": ("legislation", "section60"),
        "nothing": ("outcome", "nothing"), "arrest": ("outcome", "arrest"), "clothes": ("clothes", "yes")}
POLE = 10                                       # a stratum needs this many searches in each pole
CELL = (0.02, 0.03)                             # place: degrees of latitude and longitude, about 2 km either way
SETS = {"black": ("Black", ("White and Black Caribbean", "White and Black African")), "asian": ("Asian", ("White and Asian",))}

def person(r): return r["Type"].startswith("Person")

def values_one(path):
    c = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if person(r):
                for k, col in COLS.items(): c[(k, r[col].strip())] += 1
    return c

def group(own, off, X, phrases):
    """BB, WW: both words the same; MB, MW: a phrase with 'and' in it, written X or White."""
    if off not in (X, "White"): return None
    if own.startswith("Mixed"):
        if own.split(" - ", 1)[-1].startswith(phrases): return "MX" if off == X else "MW"
        return None
    if " - Chinese" in own or "not stated" in own.lower(): return None
    w = own.replace("/", " ").split()[0] if own else ""
    return {("White", "White"): "WW", (X, X): "XX"}.get((w, off))

def one(a):
    path, V = a
    force = os.path.basename(os.path.dirname(path)); c = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not person(r): continue
            own, off = r["Self-defined ethnicity"].strip(), r["Officer-defined ethnicity"].strip()
            gs = [(s, g) for s, (X, ph) in SETS.items() for g in [group(own, off, X, ph)] if g]
            if not gs: continue
            v = tuple(V[k][r[col].strip()] for k, col in COLS.items())
            la, lo = r["Latitude"].strip(), r["Longitude"].strip()
            place = (math.floor(float(la) / CELL[0]), math.floor(float(lo) / CELL[1])) if la and lo else None
            for s, g in gs:
                # the poles need no place
                c[(s, g, force, r["Date"][:4], place if g in ("MX", "MW") else None) + v] += 1
    return c

def compare(T, s, with_place):
    """Within strata: standardised rate per group, weights n1*n0/(n1+n0) of the two middle groups; Cochran-Mantel-Haenszel z."""
    names = list(COLS); out = {}
    for feat, (col, yes) in FEAT.items():
        i = 5 + names.index(col); gi, ai = 5 + names.index("gender"), 5 + names.index("age")
        st = defaultdict(lambda: defaultdict(lambda: [0, 0]))
        lost = Counter()
        for k, n in T.items():
            if k[0] != s: continue
            g, val = k[1], k[i]
            if k[gi] == "none" or k[ai] == "none" or val == "none": lost[g] += n; continue
            if with_place and g in ("MX", "MW") and k[4] is None: lost[g] += n; continue
            if with_place and g in ("XX", "WW"): continue
            key = (k[2], k[3], k[gi], k[ai]) + ((k[4],) if with_place else ())
            x = st[key][g]; x[0] += n; x[1] += n if val == yes else 0
        W = 0.0; R = Counter(); N = Counter(); Y = Counter(); o = e = v = 0.0; ns = 0
        for key, c in st.items():
            (n1, a), (n0, b) = c["MX"], c["MW"]
            if not n1 or not n0: continue
            if not with_place and (c["XX"][0] < POLE or c["WW"][0] < POLE): continue
            w = n1 * n0 / (n1 + n0); W += w; ns += 1
            for g, (n, y) in c.items():
                if n: R[g] += w * y / n; N[g] += n; Y[g] += y
            t, m = n1 + n0, a + b
            o += a; e += n1 * m / t
            if t > 1: v += n1 * n0 * m * (t - m) / (t * t * (t - 1))
        if not W: out[feat] = {"strata": 0}; continue
        rate = {g: R[g] / W for g in (("MX", "MW") if with_place else ("XX", "MX", "MW", "WW"))}
        d = {"strata": ns, "searches": {g: N[g] for g in rate}, "yes": {g: Y[g] for g in rate}, "rate": rate, "left_out": {g: lost[g] for g in rate},
             "gap": rate["MX"] - rate["MW"], "z": (o - e) / math.sqrt(v) if v else None}
        if not with_place:
            p = rate["XX"] - rate["WW"]; d["poles"] = p
            if abs(p) >= 0.01: d["carried"] = d["gap"] / p; d["position"] = {g: (rate[g] - rate["WW"]) / p for g in ("MX", "MW")}
        out[feat] = d
    return out

def main():
    mode, src, vals = sys.argv[1:4]
    paths = sorted(glob.glob(os.path.join(src, "*", "*.csv"))); T = Counter()
    with Pool() as p:
        if mode == "values":
            for c in p.imap_unordered(values_one, paths, chunksize=8): T.update(c)
            d = defaultdict(dict)
            for (k, v), n in sorted(T.items(), key=lambda x: (x[0][0], -x[1])): d[k][v] = n
            json.dump(d, open(vals, "w"), indent=1, ensure_ascii=False); print(json.dumps(d, indent=1, ensure_ascii=False)); return
        V = json.load(open(vals))["categories"]
        for c in p.imap_unordered(one, [(q, V) for q in paths], chunksize=8): T.update(c)
    tot = Counter()
    for k, n in T.items(): tot[(k[0], k[1])] += n
    res = {"files": len(paths), "groups": {s: {g: tot[(s, g)] for g in ("XX", "MX", "MW", "WW")} for s in SETS},
           "same_force_year_gender_age": {s: compare(T, s, False) for s in SETS}, "and_same_place": {s: compare(T, s, True) for s in SETS}}
    json.dump(res, open(sys.argv[4], "w"), indent=1)
    for s in SETS:
        print(s, res["groups"][s])
        for f in FEAT:
            a, b = res["same_force_year_gender_age"][s][f], res["and_same_place"][s][f]
            if not a["strata"] or not b["strata"]: print("  %-10s no stratum" % f); continue
            print("  %-10s" % f, {g: round(100 * r, 2) for g, r in a["rate"].items()}, "gap %.2f z %s carried %s | place gap %.2f z %s n %s" % (
                100 * a["gap"], a["z"] and round(a["z"], 2), a.get("carried") and round(a["carried"], 2), 100 * b["gap"], b["z"] and round(b["z"], 2), b["searches"]))

if __name__ == "__main__": main()

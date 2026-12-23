#!/usr/bin/env python3
"""Project 29, session 2: exploratory, written after the registered count and not registered. Usage: explore2.py <folder>. Writes explore2.json.
(1) Is a gap made by one force, one year, one phrase, or by rows that repeat? (2) Arrest and clothing once more with the reason held still. (3) The other
way round: the officer's word held still and the person's differing. (4) The reason first: of people who say the same phrase, how often is Black
written when the search is for a weapon, for stolen goods, for drugs? (5) The empty clothing field, and the month the Metropolitan Police's files begin to fill it. (6) Why are people who say mixed arrested more often than
either pole? Is the person's own word missing less often where a search ends in arrest? Stdlib only."""
import sys, os, csv, glob, json, math
from collections import Counter, defaultdict
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(H, "values2.json")))["categories"]
F = ("g", "phrase", "force", "year", "gender", "age", "place", "object", "outcome", "clothes", "first")

def one(path):
    force = os.path.basename(os.path.dirname(path)); c, a, seen = Counter(), Counter(), set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not r["Type"].startswith("Person"): continue
            own, off, y = r["Self-defined ethnicity"].strip(), r["Officer-defined ethnicity"].strip(), r["Date"][:4]
            ob, ou, cl = V["object"][r["Object of search"].strip()], V["outcome"][r["Outcome"].strip()], V["clothes"][r["Removal of more than just outer clothing"].strip()]
            if off not in ("Black", "White"): continue
            none = not own or "not stated" in own.lower()
            a[(force, y, off, "none" if none else "mixed" if own.startswith("Mixed") else "other", ou, cl)] += 1
            if none: continue
            if own.startswith("Mixed"):
                p = own.split(" - ", 1)[-1]
                p = "Caribbean" if p.startswith("White and Black Car") else "African" if p.startswith("White and Black Afr") else "any" if p.lower().startswith("any other") else None
                if not p: continue
                g = "M" + off[0]
            elif own.startswith(off): g, p = off[0] * 2, ""
            else: continue
            k = tuple(r.values()); first = k not in seen; seen.add(k)
            la, lo = r["Latitude"].strip(), r["Longitude"].strip()
            place = (math.floor(float(la) / .02), math.floor(float(lo) / .03)) if la and lo and g[0] == "M" else None
            c[(g, p, force, y, V["gender"][r["Gender"].strip()], V["age"][r["Age range"].strip()], place, ob, ou, cl, first)] += 1
    return c, a

T, A = Counter(), Counter()
with Pool() as p:
    for c, a in p.imap_unordered(one, sorted(glob.glob(os.path.join(sys.argv[1], "*", "*.csv"))), chunksize=8): T.update(c); A.update(a)
R = [(dict(zip(F, k)), n) for k, n in T.items()]
R = [(r, n) for r, n in R if r["gender"] != "none" and r["age"] != "none"]
YES = {"drugs": ("object", "drugs"), "weapons": ("object", "weapons"), "theft": ("object", "theft"), "nothing": ("outcome", "nothing"), "arrest": ("outcome", "arrest"), "clothes": ("clothes", "yes")}
BASE = ("force", "year", "gender", "age")

def gap(a, b, yes, strata=BASE, keep=lambda r: r["phrase"] != "any", side=lambda r: r["g"]):
    """side a against side b within strata: rates with weights n1*n0/(n1+n0), gap and Cochran-Mantel-Haenszel z."""
    col, val = yes; st = defaultdict(lambda: [0, 0, 0, 0])
    for r, n in R:
        s = side(r)
        if s not in (a, b) or r[col] == "none" or not keep(r): continue
        x = st[tuple(r[k] for k in strata)]; i = 0 if s == a else 2; x[i] += n; x[i + 1] += n if r[col] == val else 0
    W = ra = rb = o = e = v = 0.0; na = nb = 0
    for n1, y1, n0, y0 in st.values():
        if not n1 or not n0: continue
        w = n1 * n0 / (n1 + n0); W += w; ra += w * y1 / n1; rb += w * y0 / n0; na += n1; nb += n0
        t, m = n1 + n0, y1 + y0; o += y1; e += n1 * m / t; v += n1 * n0 * m * (t - m) / (t * t * (t - 1)) if t > 1 else 0
    if not W: return None
    return {"searches": [na, nb], "rate": [round(ra / W, 5), round(rb / W, 5)], "gap": round((ra - rb) / W, 5), "z": round((o - e) / math.sqrt(v), 2) if v else None}

MAIN = ("weapons", "theft", "arrest", "clothes")
mix = lambda r: r["phrase"] != "any"
out = {"columns": "side a = written Black (or as named), side b = written White; searches, rate, gap in that order"}
out["one_phrase_at_a_time"] = {ph: {q: gap("MB", "MW", YES[q], keep=lambda r, ph=ph: r["phrase"] == ph) for q in YES} for ph in ("Caribbean", "African", "any")}
out["repeats_counted_once"] = {q: gap("MB", "MW", YES[q], keep=lambda r: mix(r) and r["first"]) for q in MAIN}
out["without_the_metropolitan_police"] = {q: gap("MB", "MW", YES[q], keep=lambda r: mix(r) and r["force"] != "metropolitan") for q in YES}
out["metropolitan_police_alone"] = {q: gap("MB", "MW", YES[q], keep=lambda r: mix(r) and r["force"] == "metropolitan") for q in YES}
nmw = Counter()
for r, n in R:
    if r["g"] == "MW" and mix(r): nmw[r["force"]] += n
big = [f for f, n in nmw.items() if n >= 100]
def signs(field, vals):
    d = {}
    for q in ("weapons", "theft", "arrest"):
        g = [gap("MB", "MW", YES[q], keep=lambda r, v=v: mix(r) and r[field] == v) for v in vals]
        d[q] = {"above_0": sum(x["gap"] > 0 for x in g if x), "below_0": sum(x["gap"] < 0 for x in g if x), "of": sum(x is not None for x in g)}
    return d
out["by_force_100_or_more_written_White"] = signs("force", big)
out["by_year"] = signs("year", [str(y) for y in range(2015, 2027)])
out["reason_held_still"] = {q: gap("MB", "MW", YES[q], strata=BASE + ("object",)) for q in ("nothing", "arrest", "clothes")}
out["reason_and_place_held_still"] = {q: gap("MB", "MW", YES[q], strata=BASE + ("object", "place"), keep=lambda r: mix(r) and r["place"]) for q in ("nothing", "arrest", "clothes")}
out["clothes_reason_and_arrest_held_still"] = gap("MB", "MW", YES["clothes"], strata=BASE + ("object", "outcome"))
out["officers_word_held_still"] = {"written Black: says Black (a), says White and Black (b)": {q: gap("BB", "MB", YES[q]) for q in YES},
                                   "written White: says White and Black (a), says White (b)": {q: gap("MW", "WW", YES[q]) for q in YES}}
wb = ("g", "MB")
out["reason_first_share_written_Black"] = {"%s (a), %s (b)" % (x, y): gap(x, y, wb, side=lambda r: r["object"], keep=lambda r: r["g"] in ("MB", "MW") and mix(r)) for x, y in (("weapons", "theft"), ("weapons", "drugs"), ("drugs", "theft"))}
raw = Counter()
for r, n in R:
    if r["g"] in ("MB", "MW") and mix(r): raw[(r["object"], r["g"])] += n
out["reason_first_counts"] = {o: {g: raw[(o, g)] for g in ("MB", "MW")} for o in ("drugs", "weapons", "theft", "other")}
# the clothing field
E = Counter()
for (f, y, off, own, ou, cl), n in A.items():
    for w in (off, "all"):
        E[(w, "searches")] += n; E[(w, "empty")] += n if cl == "none" else 0
        if f == "metropolitan": E[(w, "met")] += n; E[(w, "met empty")] += n if cl == "none" else 0
        else: E[(w, "others")] += n; E[(w, "others empty")] += n if cl == "none" else 0
out["clothing_field"] = {w: {"empty": round(E[(w, "empty")] / E[(w, "searches")], 4), "metropolitan": round(E[(w, "met empty")] / E[(w, "met")], 4), "all_other_forces": round(E[(w, "others empty")] / E[(w, "others")], 4), "searches": E[(w, "searches")]} for w in ("Black", "White")}
my = Counter()
for (f, y, off, own, ou, cl), n in A.items():
    if f == "metropolitan": my[(y, cl)] += n
out["metropolitan_clothing_by_year"] = {y: {c: my[(y, c)] for c in ("yes", "no", "none")} for y in sorted({k[0] for k in my})}
def met_month(path):
    c = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["Type"].startswith("Person"): c["empty" if not r["Removal of more than just outer clothing"].strip() else "filled"] += 1
    return os.path.basename(path)[:7], c
mm = sorted(met_month(p) for p in glob.glob(os.path.join(sys.argv[1], "metropolitan", "*.csv")))
first = next(m for m, c in mm if c["filled"])
out["metropolitan_clothing_field"] = {"files": [mm[0][0], mm[-1][0]], "first_month_filled": first, "searches_before_all_empty": sum(c["empty"] for m, c in mm if m < first), "empty_from_then_on": sum(c["empty"] for m, c in mm if m >= first)}
# own word missing, arrest against nothing found, same force, year and officer's word; and the share saying mixed among those who gave a word
def simple(yes, base):
    st = defaultdict(lambda: [0, 0, 0, 0])
    for (f, y, off, own, ou, cl), n in A.items():
        if ou not in ("arrest", "nothing") or not base(own): continue
        x = st[(f, y, off)]; i = 0 if ou == "arrest" else 2; x[i] += n; x[i + 1] += n if own == yes else 0
    W = a = b = 0
    for n1, y1, n0, y0 in st.values():
        if n1 and n0: w = n1 * n0 / (n1 + n0); W += w; a += w * y1 / n1; b += w * y0 / n0
    return {"arrest": round(a / W, 4), "nothing": round(b / W, 4)}
out["own_word_missing_by_outcome"] = simple("none", lambda o: True)
out["says_mixed_among_own_words_given_by_outcome"] = simple("mixed", lambda o: o != "none")
json.dump(out, open(os.path.join(H, "explore2.json"), "w"), indent=1)
print(json.dumps(out))

#!/usr/bin/env python3
"""Project 29, session 1: exploratory counts, written after the registered count and not registered. Usage: explore1.py <folder>.
Writes explore1.json. (1) The correction: count1.py read "Chinese or other ethnic group - Any other ethnic group (O9)" as unknown;
here it is Other. (2) Where the person's own word is missing, by the officer's word, pooled and within force and year. (3) The
officer's "Mixed". (4) Searches per financial year, to set beside the Home Office. (5) The person's phrases, the two census wordings
merged, by the officer's word. (6) The main figures once more with exact repeats of a row inside one file counted once. Stdlib only."""
import sys, os, csv, glob, json
from collections import Counter, defaultdict
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))
SHARED = ("White", "Black", "Asian", "Other")

def own(s):
    s = s.strip()
    if not s or "not stated" in s.lower(): return "none"
    if s.startswith("Chinese or other"): return "Other"
    return s.replace("/", " ").split()[0]

PHRASES = [("White", "British", ("White - English", "White - White British")), ("White", "Irish", ("White - Irish", "White - White Irish")),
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
def phrase(s):
    for g, n, st in PHRASES:
        if s.strip().startswith(st): return g + " | " + n
    return ""

def sub(s):
    s = s.replace("Mixed/Multiple ethnic groups - ", "").replace("Mixed - ", "")
    for k in ("White and Black Caribbean", "White and Black African", "White and Asian"):
        if s.startswith(k): return k
    return "Any other mixed background"

def one(path):
    force = os.path.basename(os.path.dirname(path)); month = os.path.basename(path)[:7]
    c, dup, n = Counter(), 0, 0
    seen = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not r["Type"].startswith("Person"): continue
            k = tuple(r.values()); seen[k] += 1; first = seen[k] == 1
            s = r["Self-defined ethnicity"]; w = own(s)
            blank = "blank" if not s.strip() else ("not stated" if w == "none" else "")
            c[(force, r["Date"][:7], w, "Chinese" in s and " - Chinese" in s, sub(s) if w == "Mixed" else "", r["Officer-defined ethnicity"].strip() or "none", blank, phrase(s), first)] += 1
    return c, sum(v - 1 for v in seen.values())

def main(src):
    T, dups = Counter(), 0
    with Pool() as p:
        for c, d in p.imap_unordered(one, sorted(glob.glob(os.path.join(src, "*", "*.csv"))), chunksize=8):
            T.update(c); dups += d
    persons = sum(T.values())
    comp = Counter(); mixed = defaultdict(Counter); mixed_year = defaultdict(Counter); offmix = Counter(); offmix_year = Counter()
    none = Counter(); given = Counter(); fy = Counter(); blank = Counter(); fm = defaultdict(Counter)
    cell = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    P = defaultdict(Counter); once = Counter()
    for (force, ym, w, ch, sb, o, b, ph, first), n in T.items():
        if ph: P[ph][o] += n
        if first:
            once["searches"] += n
            if w == "none":
                once["own_none"] += n
            if w in SHARED and o in SHARED and not ch:
                once["comparable"] += n; once["differ"] += n if w != o else 0
            if w == "Mixed" and o != "none":
                once["mixed_with_officer_word"] += n; once["mixed_Black"] += n if o == "Black" else 0
            if o in ("Black", "White"):
                once["written_" + o] += n; once["written_" + o + "_own_none"] += n if w == "none" else 0
        y = ym[:4]
        fy["%d/%02d" % ((int(y), int(y) % 100 + 1) if int(ym[5:7]) >= 4 else (int(y) - 1, int(y) % 100))] += n
        if w in SHARED and o in SHARED and not ch: comp[(w, o)] += n
        if w == "Mixed": mixed[sb][o] += n; mixed_year[y][o] += n; fm[force][o] += n
        if o == "Mixed": offmix[force] += n; offmix_year[y] += n
        if b: blank[b] += n
        (none if w == "none" else given)[o] += n
        k = cell[(force, y)][o]; k[0] += n; k[1] += n if w == "none" else 0
    n = sum(comp.values()); d = sum(v for (a, b), v in comp.items() if a != b)
    # like for like: within one force and one year, share without an own word among those written Black, Asian, against White
    like = {}; points = []
    for X in ("Black", "Asian"):
        hi = lo = eq = 0; obs = exp = base = 0.0; fh = Counter()
        for (force, y), c in cell.items():
            a, w = c.get(X, [0, 0]), c.get("White", [0, 0])
            if a[0] < 100 or w[0] < 100: continue
            pa, pw = a[1] / a[0], w[1] / w[0]
            hi += pa > pw; lo += pa < pw; eq += pa == pw
            obs += a[1]; exp += a[0] * pw; base += a[0]
            fh[force] += (pa > pw) - (pa < pw)
            if X == "Black": points.append([force, int(y), w[0], round(pw, 4), a[0], round(pa, 4)])
        like[X] = {"force_years": hi + lo + eq, "higher_than_White": hi, "lower": lo, "equal": eq, "searches": int(base),
                   "share_without_own_word": obs / base, "share_if_as_often_as_White_in_same_force_and_year": exp / base,
                   "forces_mostly_higher": sum(v > 0 for v in fh.values()), "forces_mostly_lower": sum(v < 0 for v in fh.values()), "forces": len(fh)}
    met = defaultdict(lambda: [0, 0])
    for (force, y), c in cell.items():
        for o, (a, b) in c.items():
            k = met[("metropolitan" if force == "metropolitan" else "all others") + "|" + o]; k[0] += a; k[1] += b
    out = {
        "persons": persons, "exact_duplicate_rows_within_a_file": dups,
        "corrected": {"comparable": n, "differ": d, "D": d / n,
                      "pairs": {a: {b: comp[(a, b)] for b in SHARED} for a in SHARED},
                      "written_as_something_else": {a: 1 - comp[(a, a)] / sum(comp[(a, b)] for b in SHARED) for a in SHARED}},
        "own_word_none": {"blank": blank["blank"], "not stated": blank["not stated"],
                          "by_officer_word": {o: {"without_own_word": none[o], "searches": none[o] + given[o], "share": none[o] / (none[o] + given[o])} for o in ("White", "Black", "Asian", "Other", "Mixed", "none")}},
        "like_for_like_own_word_none": like,
        "force_years_columns": ["force", "year", "written White: searches", "share without own word", "written Black: searches", "share without own word"],
        "force_years": sorted(points),
        "repeats_counted_once": dict(once),
        "phrases": {k: dict(P[k]) for g, n0, _ in PHRASES for k in [g + " | " + n0]},
        "metropolitan_and_others": {k: {"searches": a, "without_own_word": b, "share": b / a} for k, (a, b) in sorted(met.items())},
        "mixed_by_phrase": {k: dict(v) for k, v in mixed.items()},
        "mixed_by_year": {y: dict(v) for y, v in sorted(mixed_year.items())},
        "mixed_black_share_by_force": {f: round(v["Black"] / sum(x for o, x in v.items() if o != "none"), 4) for f, v in sorted(fm.items()) if sum(x for o, x in v.items() if o != "none") >= 500},
        "officer_mixed": {"total": sum(offmix.values()), "by_year": dict(sorted(offmix_year.items())), "by_force_100_or_more": {f: v for f, v in offmix.most_common() if v >= 100}, "forces_ever": len(offmix)},
        "searches_by_financial_year": dict(sorted(fy.items())),
    }
    txt = json.dumps(out, indent=1, ensure_ascii=False)
    pts = "[\n  " + ",\n  ".join(json.dumps(p) for p in out["force_years"]) + "\n ]"
    full = json.dumps(out["force_years"], indent=1).replace("\n", "\n ")
    open(os.path.join(H, "explore1.json"), "w").write(txt.replace(full, pts) + "\n")
    print(json.dumps({k: out[k] for k in ("like_for_like_own_word_none", "repeats_counted_once", "phrases", "corrected")}, indent=1))

main(sys.argv[1])

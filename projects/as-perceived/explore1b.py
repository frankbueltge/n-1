#!/usr/bin/env python3
"""Project 29, session 1, exploratory: is the gap in the missing own word made by a few force-years, or by one kind of gap? Written after
the scatter was seen: West Yorkshire 2025-2026, Dorset and West Midlands 2025 lie far from every other mark. And: are there force-years in which the two words never differ at all, though both are filled? Usage: explore1b.py <folder>.
Writes explore1b.json. Stdlib only."""
import sys, os, csv, glob, json, statistics
from collections import Counter, defaultdict
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))

def one(path):
    force = os.path.basename(os.path.dirname(path)); c = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not r["Type"].startswith("Person"): continue
            o = r["Officer-defined ethnicity"].strip(); s = r["Self-defined ethnicity"].strip()
            if o in ("White", "Black", "Asian", "Other") and s.startswith(("White", "Black", "Asian", "Other")) and "not stated" not in s.lower() and " - Chinese" not in s:
                c[(force, r["Date"][:4], "both", "same" if s.startswith(o) else "differ")] += 1
            if o not in ("Black", "White"): continue
            k = "blank" if not s else "not stated" if "not stated" in s.lower() else "same" if s.startswith(o) else "other word"
            c[(force, r["Date"][:4], o, k)] += 1
    return c

T = Counter()
with Pool() as p:
    for c in p.imap_unordered(one, sorted(glob.glob(os.path.join(sys.argv[1], "*", "*.csv"))), chunksize=8): T.update(c)
cell = defaultdict(Counter)
for (f, y, o, k), n in T.items(): cell[(f, y, o)][k] += n
fy = sorted({(f, y) for f, y, _ in list(cell) if sum(cell[(f, y, "Black")].values()) >= 100 and sum(cell[(f, y, "White")].values()) >= 100})
sh = lambda c, ks: sum(c[k] for k in ks) / sum(c.values())
def compare(fys, ks):
    hi = lo = 0; obs = exp = n = 0
    for f, y in fys:
        b, w = cell[(f, y, "Black")], cell[(f, y, "White")]
        pb, pw = sh(b, ks), sh(w, ks); hi += pb > pw; lo += pb < pw
        t = sum(b.values()); n += t; obs += pb * t; exp += pw * t
    d = [sh(cell[(f, y, "Black")], ks) - sh(cell[(f, y, "White")], ks) for f, y in fys]
    return {"force_years": len(fys), "higher_written_Black": hi, "lower": lo, "equal": len(fys) - hi - lo, "share": round(obs / n, 4), "share_if_as_White": round(exp / n, 4), "median_gap_points": round(100 * statistics.median(d), 1)}
# a force-year is odd if, for either word, the person's phrases that agree with the officer's word have nearly vanished (under half of rows)
odd = [(f, y) for f, y in fy if min(sh(cell[(f, y, o)], ("same",)) for o in ("Black", "White")) < 0.5]
steady = [k for k in fy if k not in odd and k[0] != "dorset" and k != ("west-midlands", "2025")]
tot = {o: Counter() for o in ("Black", "White")}
for (f, y, o), c in list(cell.items()):
    if o in tot: tot[o].update(c)
both = {(f, y): c for (f, y, o), c in cell.items() if o == "both" and sum(c.values()) >= 500}
never = sorted([f, y, sum(c.values())] for (f, y), c in both.items() if not c["differ"])
out = {"never_differ": {"force_years_with_500_or_more_comparable": len(both), "of_these_no_difference": never}, "pooled": {o: {k: v for k, v in c.items()} for o, c in tot.items()},
       "all": {"missing": compare(fy, ("blank", "not stated")), "not_stated_only": compare(fy, ("not stated",)), "blank_only": compare(fy, ("blank",))},
       "odd_force_years": [[f, y] for f, y in odd],
       "without_odd_dorset_and_west_midlands_2025": {"missing": compare(steady, ("blank", "not stated")), "not_stated_only": compare(steady, ("not stated",)), "blank_only": compare(steady, ("blank",))},
       "looked_at": {"%s %s written %s" % (f, y, o): {k: round(v / sum(c.values()), 3) for k, v in c.items()} for (f, y, o), c in sorted(cell.items())
                     if (f, y) in (("west-yorkshire", "2024"), ("west-yorkshire", "2025"), ("west-yorkshire", "2026"), ("dorset", "2016"), ("dorset", "2023"), ("dorset", "2026"), ("west-midlands", "2024"), ("west-midlands", "2025"), ("metropolitan", "2025"))}}
json.dump(out, open(os.path.join(H, "explore1b.json"), "w"), indent=1)
print(json.dumps(out, indent=1))

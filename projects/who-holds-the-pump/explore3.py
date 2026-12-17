#!/usr/bin/env python3
"""Project 28 session 3, EXPLORATORY (not registered). Usage: python3 -I explore3.py TABLE.txt OUT.json

Is the matched mine-year tally (SESSION2.md, SESSION3.md) neutral when one hand has many more samples per stratum than the other?
For each year 2000-2025, same job (sample type 1), the strata of build3.py (one mine in one year; the operator's drawn device against
the inspector's samples; each >= 5 valid): the observed tally; the tally EXPECTED if, inside every stratum, the floor samples had fallen
on the two hands at random in proportion to their sample counts (exact hypergeometric, no simulation); and each hand's floor share
pooled over the matched strata only. Aggregates only: mine ids stay inside this script.
"""
import sys, json, re
from math import comb
from collections import defaultdict

path, out = sys.argv[1], sys.argv[2]
FLOOR = 0.10 + 1e-9
def num(s):
    try: return float((s or "").strip())
    except ValueError: return None

S = defaultdict(lambda: [0, 0])   # (year, hand, dev, mine) -> [n, floor]
devn = defaultdict(lambda: [0, 0])  # (year) -> operator [filter n, monitor n]
with open(path, encoding="latin-1", newline="") as f:
    H = [h.strip() for h in f.readline().rstrip("\r\n").split("|")]; I = {h: i for i, h in enumerate(H)}
    for line in f:
        c = line.rstrip("\r\n").split("|")
        if len(c) < len(H): c += [""] * (len(H) - len(c))
        g = lambda k: c[I[k]].strip().strip('"').strip()
        if g("VOID_CD") not in ("", "?") or g("SMP_TYPE_CD") != "1": continue
        conc = num(g("CONC")); m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", g("SMP_TAKEN_DT"))
        if conc is None or conc < 0 or not m: continue
        y = int(m[3])
        if not 2000 <= y <= 2025: continue
        h = {"Y": "inspector", "N": "operator"}.get(g("INSP_IND"))
        if h is None: continue
        dev = "monitor" if g("DEVICE_TYPE_CD").upper() == "CPDM" else "filter"
        if h == "operator": devn[y][dev == "monitor"] += 1
        s = S[(y, h, dev if h == "operator" else "any", g("MINE_ID"))]; s[0] += 1; s[1] += conc <= FLOOR

def expected(no, ni, F):
    """P(op higher), P(insp higher), P(equal) if F floor samples fall at random among no + ni (hypergeometric)."""
    N = no + ni; tot = comb(N, F); po = pi = pe = 0.0
    for k in range(max(0, F - ni), min(F, no) + 1):
        p = comb(no, k) * comb(ni, F - k) / tot
        a, b = k / no, (F - k) / ni
        if a > b: po += p
        elif b > a: pi += p
        else: pe += p
    return po, pi, pe

res = {"note": "exploratory, not registered", "years": {}}
for y in range(2000, 2026):
    odev = "monitor" if devn[y][1] > devn[y][0] else "filter"
    obs = {"operator_higher": 0, "inspector_higher": 0, "equal": 0}
    exp = [0.0, 0.0, 0.0]; on = of = i_n = i_f = 0
    for (yy, h, dev, mid), (n, fl) in list(S.items()):
        if yy != y or h != "operator" or dev != odev or n < 5: continue
        ni, fi = S.get((y, "inspector", "any", mid), [0, 0])
        if ni < 5: continue
        a, b = fl / n, fi / ni
        obs["operator_higher" if a > b else "inspector_higher" if b > a else "equal"] += 1
        e = expected(n, ni, fl + fi); exp = [exp[j] + e[j] for j in range(3)]
        on += n; of += fl; i_n += ni; i_f += fi
    res["years"][str(y)] = {"operator_device": odev, "observed": obs,
                            "expected_if_random": {"operator_higher": round(exp[0], 1), "inspector_higher": round(exp[1], 1), "equal": round(exp[2], 1)},
                            "matched_pooled": {"operator_n": on, "operator_floor": of, "inspector_n": i_n, "inspector_floor": i_f,
                                               "operator_share": of / on if on else None, "inspector_share": i_f / i_n if i_n else None}}
json.dump(res, open(out, "w"), indent=1, sort_keys=True)
for y, r in res["years"].items():
    o, e, p = r["observed"], r["expected_if_random"], r["matched_pooled"]
    print(y, r["operator_device"], "obs", o["operator_higher"], o["inspector_higher"], o["equal"], "| exp", e["operator_higher"], e["inspector_higher"], e["equal"],
          "| pooled %.2f%% %.2f%%" % (100 * (p["operator_share"] or 0), 100 * (p["inspector_share"] or 0)), p["operator_n"], p["inspector_n"])

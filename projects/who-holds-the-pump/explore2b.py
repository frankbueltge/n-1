#!/usr/bin/env python3
"""Project 28 session 2, EXPLORATORY (not registered). Usage: python3 -I explore2b.py TABLE.txt OUT.json
Designated-occupation samples (sample type 1) only: per year, hand and device, valid and floor (<= 0.10) counts; and per year the
matched mine-year strata (gravimetric, each hand >= 5 valid DO samples) by which hand's floor share is higher. Aggregates only."""
import sys, json, re
from collections import Counter, defaultdict
path, out = sys.argv[1], sys.argv[2]
def num(s):
    try: return float((s or "").strip())
    except ValueError: return None
n = Counter(); fl = Counter(); st = defaultdict(lambda: [0, 0, 0, 0])
with open(path, encoding="latin-1") as f:
    H = [h.strip() for h in f.readline().rstrip("\r\n").split("|")]; I = {h: i for i, h in enumerate(H)}
    for line in f:
        c = line.rstrip("\r\n").split("|")
        if len(c) < len(H): c += [""] * (len(H) - len(c))
        g = lambda k: c[I[k]].strip().strip('"').strip()
        if g("VOID_CD") not in ("", "?") or g("SMP_TYPE_CD") != "1": continue
        conc = num(g("CONC")); m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", g("SMP_TAKEN_DT"))
        if conc is None or conc < 0 or not m: continue
        y = int(m[3]); h = {"Y": "inspector", "N": "operator"}.get(g("INSP_IND"), "other")
        dev = "CPDM" if g("DEVICE_TYPE_CD").upper() == "CPDM" else "grav"
        f_ = conc <= 0.10 + 1e-9; k = (y, h, dev); n[k] += 1; fl[k] += f_
        if dev == "grav" and h != "other":
            s = st[(g("MINE_ID"), y)]; j = 0 if h == "operator" else 2; s[j] += 1; s[j + 1] += f_
T = defaultdict(Counter)
for (_m, y), (on, of, i_n, i_f) in st.items():
    if on >= 5 and i_n >= 5:
        a, b = of / on, i_f / i_n
        T[y]["operator_higher" if a > b else "inspector_higher" if b > a else "equal"] += 1
res = {"note": "exploratory, not registered; sample type 1 (designated occupation) only",
       "by_year_hand_device": {"%d|%s|%s" % k: {"valid": n[k], "floor": fl[k], "floor_share": fl[k] / n[k]} for k in sorted(n) if n[k] >= 100},
       "matched_strata_by_year": {str(y): dict(v) for y, v in sorted(T.items())}}
json.dump(res, open(out, "w"), indent=1, sort_keys=True)

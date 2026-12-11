#!/usr/bin/env python3
"""Project 28 session 2, EXPLORATORY (not registered). Usage: python3 -I explore2.py TABLE.txt OUT.json
Composition of each hand's valid gravimetric samples by sample type and era; floor share (<= 0.10) per hand x type x era;
matched strata by mine x year x sample type x era (each hand >= 5 valid); voided rows by void code, hand and era.
Aggregates only; mine ids stay in memory."""
import sys, json, re
from collections import Counter, defaultdict
path, out = sys.argv[1], sys.argv[2]
def num(s):
    try: return float((s or "").strip())
    except ValueError: return None
n = Counter(); fl = Counter(); st = defaultdict(lambda: [0, 0, 0, 0]); vc = Counter(); vdesc = {}
with open(path, encoding="latin-1") as f:
    H = [h.strip() for h in f.readline().rstrip("\r\n").split("|")]; I = {h: i for i, h in enumerate(H)}
    for line in f:
        c = line.rstrip("\r\n").split("|")
        if len(c) < len(H): c += [""] * (len(H) - len(c))
        g = lambda k: c[I[k]].strip().strip('"').strip()
        h = {"Y": "inspector", "N": "operator"}.get(g("INSP_IND"), "other")
        dev = "CPDM" if g("DEVICE_TYPE_CD").upper() == "CPDM" else "grav"
        m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", g("SMP_TAKEN_DT"))
        d = (int(m[3]), int(m[1]), int(m[2])) if m else None
        era = "C" if dev == "CPDM" else (None if d is None else ("pre" if d < (2014, 8, 1) else "mid" if d < (2016, 8, 1) else "post"))
        if g("VOID_CD") not in ("", "?"):
            vc[(h, era, g("VOID_CD"))] += 1; vdesc.setdefault(g("VOID_CD"), g("VOID_CD_DESC")); continue
        conc = num(g("CONC")); t = g("SMP_TYPE_CD")
        if conc is None or conc < 0 or t in ("0", "9") or d is None or dev == "CPDM": continue
        tl = "%s %s" % (t, g("SMP_TYPE_CD_DESC"))
        k = (h, era, tl); n[k] += 1; f_ = conc <= 0.10 + 1e-9; fl[k] += f_
        if h != "other":
            s = st[(era, g("MINE_ID"), d[0], t)]; j = 0 if h == "operator" else 2; s[j] += 1; s[j + 1] += f_
tally = defaultdict(Counter)
for (era, _m, _y, t), (on, of, i_n, i_f) in st.items():
    if on >= 5 and i_n >= 5:
        a, b = of / on, i_f / i_n
        tally["%s|%s" % (era, t)]["operator_higher" if a > b else "inspector_higher" if b > a else "equal"] += 1
        T = tally["%s|all" % era]; T["operator_higher" if a > b else "inspector_higher" if b > a else "equal"] += 1
        T["op_n"] += on; T["op_floor"] += of; T["in_n"] += i_n; T["in_floor"] += i_f
res = {"note": "exploratory, not registered",
       "by_hand_era_type": {"%s|%s|%s" % k: {"valid": n[k], "floor": fl[k], "floor_share": fl[k] / n[k]} for k in sorted(n) if n[k] >= 100},
       "matched_strata_by_type": {k: dict(v) for k, v in sorted(tally.items())},
       "voided_by_hand_era_code_top": {"%s|%s|%s" % k: v for k, v in Counter(vc).most_common(40)},
       "void_code_desc": {k: v for k, v in sorted(vdesc.items()) if any(kk[2] == k for kk, vv in Counter(vc).most_common(40))}}
json.dump(res, open(out, "w"), indent=1, sort_keys=True)

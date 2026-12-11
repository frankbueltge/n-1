#!/usr/bin/env python3
"""Project 28 session 2 count (stdlib only). Usage: python3 -I count2.py TABLE.txt OUT.json

The floor (near-empty filters) and the voided fifth, by hand. Definitions: SESSION2.md.
Aggregates only: mine ids are used to form matched strata inside this script and never written out.
"""
import sys, json, re
from collections import Counter, defaultdict

path, out = sys.argv[1], sys.argv[2]

def num(s):
    s = (s or "").strip()
    try:
        return float(s)
    except ValueError:
        return None

def ymd(s):
    s = (s or "").strip()
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        return int(m[3]), int(m[1]), int(m[2])
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return int(m[1]), int(m[2]), int(m[3])
    return None

HANDS = {"Y": "inspector", "N": "operator"}
rows = 0
valid = Counter()          # (hand, era) -> n
floor = Counter()          # (hand, era) -> n with conc <= 0.10
zero = Counter()           # (hand, era) -> n with conc == 0
low_hist = defaultdict(Counter)  # (hand, era) -> 0.01 bin (0..30, 30 = >= 0.30) -> n
gain_n = Counter()         # hand -> grav valid with both weights
gain_le0 = Counter()       # hand -> gain <= 0
rows_hd = Counter()        # (hand, dev) -> rows
void_hd = Counter()        # (hand, dev) -> voided rows
void_reason = defaultdict(Counter)  # hand -> desc -> n
void_withE = Counter()     # hand -> voided rows with conc and E
void_above = Counter()     # hand -> of those, r > 1
void_era = Counter()       # (hand, era) -> voided rows with a date
strata = defaultdict(lambda: [0, 0, 0, 0])  # (era, mine, year) -> [op_n, op_floor, in_n, in_floor]

def era_of(dev, d):
    if dev == "CPDM":
        return "C"
    if d < (2014, 8, 1):
        return "pre"
    if d < (2016, 8, 1):
        return "mid"
    return "post"

with open(path, encoding="latin-1", newline="") as f:
    header = [h.strip() for h in f.readline().rstrip("\r\n").split("|")]
    idx = {h: i for i, h in enumerate(header)}
    alias = {"INSP_IND": "INSP_OPER_IND", "SMP_TAKEN_DT": "SAMPLE_TAKEN_DT", "CONC": "CONCENTRATION",
             "SMP_TYPE_CD": "SAMPLE_TYPE_CD",
             # Session 2 deviation 1 (JOURNAL.md): the weight columns are named INIT_WT / FINAL_WT in the table.
             "INIT_WT": "INTIAL_WEIGHT", "FINAL_WT": "FINAL_WEIGHT"}
    for a, n in alias.items():
        if a in idx and n not in idx:
            idx[n] = idx[a]
    need = ["INSP_OPER_IND", "SAMPLE_TAKEN_DT", "CONCENTRATION", "SAMPLE_TYPE_CD", "VOID_CD", "VOID_CD_DESC",
            "SINGLE_SAMPLE_ECV", "DEVICE_TYPE_CD", "MINE_ID", "INTIAL_WEIGHT", "FINAL_WEIGHT"]
    missing = [n for n in need if n not in idx]
    if missing:
        sys.exit("missing columns: %s; header: %s" % (missing, header))
    for line in f:
        line = line.rstrip("\r\n")
        if not line:
            continue
        rows += 1
        c = line.split("|")
        if len(c) < len(header):
            c += [""] * (len(header) - len(c))
        g = lambda n: c[idx[n]].strip().strip('"').strip()
        h = HANDS.get(g("INSP_OPER_IND"), "other")
        dev = "CPDM" if g("DEVICE_TYPE_CD").upper() == "CPDM" else "grav"
        rows_hd[(h, dev)] += 1
        conc = num(g("CONCENTRATION"))
        d = ymd(g("SAMPLE_TAKEN_DT"))
        if g("VOID_CD") not in ("", "?"):
            void_hd[(h, dev)] += 1
            void_reason[h][g("VOID_CD_DESC") or "(blank)"] += 1
            if d is not None:
                void_era[(h, era_of(dev, d))] += 1
            E = num(g("SINGLE_SAMPLE_ECV"))
            if conc is not None and conc >= 0 and E is not None and E > 0:
                void_withE[h] += 1
                if conc / E > 1.0:
                    void_above[h] += 1
            continue
        if conc is None or conc < 0 or g("SAMPLE_TYPE_CD") in ("0", "9") or d is None:
            continue
        era = era_of(dev, d)
        k = (h, era)
        valid[k] += 1
        isfloor = conc <= 0.10 + 1e-9
        if isfloor:
            floor[k] += 1
        if conc == 0:
            zero[k] += 1
        low_hist[k][min(int(round(conc * 1000)) // 10, 30)] += 1
        if dev == "grav":
            w0, w1 = num(g("INTIAL_WEIGHT")), num(g("FINAL_WEIGHT"))
            if w0 is not None and w1 is not None:
                gain_n[h] += 1
                if w1 - w0 <= 1e-9:
                    gain_le0[h] += 1
            if h in ("operator", "inspector"):
                s = strata[(era, g("MINE_ID"), d[0])]
                j = 0 if h == "operator" else 2
                s[j] += 1
                s[j + 1] += 1 if isfloor else 0

tally = defaultdict(Counter)
for (era, _mine, _y), (on, of, i_n, i_f) in strata.items():
    if on >= 5 and i_n >= 5:
        a, b = of / on, i_f / i_n
        tally[era]["operator_higher" if a > b else ("inspector_higher" if b > a else "equal")] += 1
        tally[era]["strata"] += 1
        tally[era]["op_n"] += on; tally[era]["op_floor"] += of
        tally[era]["in_n"] += i_n; tally[era]["in_floor"] += i_f

def cell(k):
    n = valid[k]
    return {"valid": n, "floor": floor[k], "zero": zero[k], "floor_share": floor[k] / n if n else None,
            "zero_share": zero[k] / n if n else None}

cells = {"%s|%s" % k: cell(k) for k in sorted(valid)}
ratio = {}
for era in ("pre", "mid", "post"):
    o, i = cells.get("operator|" + era), cells.get("inspector|" + era)
    if o and i and i["floor_share"]:
        ratio[era] = o["floor_share"] / i["floor_share"]

res = {
    "rows": rows,
    "cells": cells,
    "floor_ratio": ratio,
    "matched_strata": {e: dict(v) for e, v in sorted(tally.items())},
    "low_hist_0p01": {"%s|%s" % k: {str(b): n for b, n in sorted(v.items())} for k, v in sorted(low_hist.items())},
    "gain": {h: {"n": gain_n[h], "le0": gain_le0[h], "share": gain_le0[h] / gain_n[h] if gain_n[h] else None} for h in sorted(gain_n)},
    "rows_by_hand_device": {"%s|%s" % k: v for k, v in sorted(rows_hd.items())},
    "voided_by_hand_device": {"%s|%s" % k: v for k, v in sorted(void_hd.items())},
    "void_rate_by_hand": {h: sum(v for (hh, _), v in void_hd.items() if hh == h) / sum(v for (hh, _), v in rows_hd.items() if hh == h)
                          for h in sorted({hh for hh, _ in rows_hd})},
    "voided_by_hand_era": {"%s|%s" % k: v for k, v in sorted(void_era.items())},
    "void_reasons_top10": {h: dict(v.most_common(10)) for h, v in sorted(void_reason.items())},
    "void_reason_distinct": {h: len(v) for h, v in sorted(void_reason.items())},
    "voided_withE": dict(void_withE), "voided_above": dict(void_above),
    "voided_above_share": {h: void_above[h] / void_withE[h] for h in void_withE if void_withE[h]},
}
with open(out, "w") as o:
    json.dump(res, o, indent=1, sort_keys=True)
print(json.dumps({k: res[k] for k in ("rows", "floor_ratio", "matched_strata", "gain", "void_rate_by_hand", "voided_above_share")}, indent=1))
for k, v in cells.items():
    print(k, v)
for h, v in res["void_reasons_top10"].items():
    print(h, list(v.items())[:3])

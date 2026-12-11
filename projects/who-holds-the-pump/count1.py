#!/usr/bin/env python3
"""Project 28 session 1 count (stdlib only). Usage: python3 -I count1.py TABLE.txt OUT.json

Reads MSHA's Coal Dust Samples table (pipe-delimited, header row) and writes aggregates only:
no mine id, entity, cassette or monitor file name leaves this script. Definitions: SELECTION.md.
"""
import sys, json, re, statistics
from collections import Counter, defaultdict

path, out = sys.argv[1], sys.argv[2]

def num(s):
    s = (s or "").strip()
    try:
        return float(s)
    except ValueError:
        return None

def year_month_day(s):
    s = (s or "").strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return int(m[1]), int(m[2]), int(m[3])
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        return int(m[3]), int(m[1]), int(m[2])
    m = re.match(r"^(\d{2})-([A-Za-z]{3})-(\d{2,4})", s)
    if m:
        mon = ["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"].index(m[2].upper()) + 1
        y = int(m[3]); y = y + 2000 if y < 100 else y
        return y, mon, int(m[1])
    return None

rows = voided = valid = bad_date = 0
date_shapes = Counter()
hand = Counter()
cells = defaultdict(lambda: Counter())   # cell -> {n, withE, above, beneath, justabove}
ecv_values = Counter()
conc_by_year_hand = defaultdict(list)
hist = defaultdict(Counter)              # cell -> r bin (0.05 wide, capped at 2.0) -> n
year_hand = defaultdict(Counter)

with open(path, encoding="latin-1", newline="") as f:
    header = f.readline().rstrip("\r\n").split("|")
    idx = {h.strip(): i for i, h in enumerate(header)}
    # Deviation 1 (JOURNAL.md): the file's names are not the definition file's; map them.
    alias = {"INSP_IND": "INSP_OPER_IND", "SMP_TAKEN_DT": "SAMPLE_TAKEN_DT", "CONC": "CONCENTRATION",
             "SMP_TYPE_CD": "SAMPLE_TYPE_CD"}
    for a, n in alias.items():
        if a in idx and n not in idx:
            idx[n] = idx[a]
    need = ["INSP_OPER_IND", "SAMPLE_TAKEN_DT", "CONCENTRATION", "SAMPLE_TYPE_CD", "VOID_CD",
            "SINGLE_SAMPLE_ECV", "DEVICE_TYPE_CD"]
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
        # Deviation 2 (JOURNAL.md): "?" means SAMPLE NOT VOIDED.
        if g("VOID_CD") not in ("", "?"):
            voided += 1
            continue
        conc = num(g("CONCENTRATION"))
        if conc is None or conc < 0 or g("SAMPLE_TYPE_CD") in ("0", "9"):
            continue
        d = year_month_day(g("SAMPLE_TAKEN_DT"))
        date_shapes[re.sub(r"\d", "9", g("SAMPLE_TAKEN_DT"))[:12]] += 1
        if d is None:
            bad_date += 1
            continue
        valid += 1
        h = {"Y": "inspector", "N": "operator"}.get(g("INSP_OPER_IND"), "other")
        hand[h] += 1
        dev = "CPDM" if g("DEVICE_TYPE_CD").upper() == "CPDM" else "grav"
        if dev == "CPDM":
            era = "C"
        else:
            era = "G1" if d < (2016, 8, 1) else "G2"
        cell = "%s|%s" % (h, era)
        year_hand[d[0]][h] += 1
        conc_by_year_hand[(d[0], h)].append(conc)
        k = cells[cell]
        k["n"] += 1
        E = num(g("SINGLE_SAMPLE_ECV"))
        if E is None or E <= 0:
            continue
        ecv_values[g("SINGLE_SAMPLE_ECV")] += 1
        r = conc / E
        k["withE"] += 1
        if r > 1.0:
            k["above"] += 1
        if 0.9 < r <= 1.0:
            k["beneath"] += 1
        elif 1.0 < r <= 1.1:
            k["justabove"] += 1
        b = min(int(r / 0.05), 40)
        hist[cell][b] += 1

def med(xs):
    return statistics.median(xs) if xs else None

op_early = [x for (y, h), v in conc_by_year_hand.items() if h == "operator" and 2000 <= y <= 2015 for x in v]
op_late = [x for (y, h), v in conc_by_year_hand.items() if h == "operator" and 2017 <= y <= 2025 for x in v]

res = {
    "rows": rows, "voided": voided, "valid": valid, "valid_bad_date": bad_date,
    "date_shapes": dict(date_shapes.most_common(5)),
    "hand": dict(hand),
    "cells": {k: dict({f: v[f] for f in ("n", "withE", "above", "beneath", "justabove")}, B=(v["beneath"] / v["justabove"] if v["justabove"] else None),
                      share_above=(v["above"] / v["withE"] if v["withE"] else None)) for k, v in sorted(cells.items())},
    "ecv_distinct": len(ecv_values), "ecv_values": dict(ecv_values.most_common(30)),
    "ecv_present_share": sum(v["withE"] for v in cells.values()) / valid if valid else None,
    "median_operator_2000_2015": med(op_early), "median_operator_2017_2025": med(op_late),
    "by_year": {str(y): dict(v) for y, v in sorted(year_hand.items())},
    "median_by_year_hand": {"%d|%s" % k: med(v) for k, v in sorted(conc_by_year_hand.items())},
    "hist_r_0p05": {k: {str(b): n for b, n in sorted(v.items())} for k, v in sorted(hist.items())},
}
with open(out, "w") as o:
    json.dump(res, o, indent=1, sort_keys=True)
print(json.dumps({k: res[k] for k in ("rows", "voided", "valid", "hand", "ecv_distinct", "ecv_present_share")}))
for k, v in res["cells"].items():
    print(k, v["n"], v["withE"], v["beneath"], v["justabove"], v["B"], v["share_above"])

#!/usr/bin/env python3
"""Project 28 session 3: the work's data (stdlib only). Usage: python3 -I build3.py TABLE.txt OUT.json

Per year 2000-2025, per state (same job = sample type 1; everything = all valid samples) and per hand: n, device, floor count
(<= 0.10 mg/m3) and the hundred percentile values; in the same-job state the operator's cell is its device with the most type-1
samples that year, the other device counted beside it. Per year, the matched mine-years (same job). Definitions: SESSION3.md.
Aggregates only: mine ids are used inside this script to form strata and never written out.
"""
import sys, json, re
from collections import defaultdict, Counter

path, out = sys.argv[1], sys.argv[2]
YEARS = range(2000, 2026)
FLOOR = 0.10 + 1e-9

def num(s):
    try:
        return float((s or "").strip())
    except ValueError:
        return None

vals = defaultdict(list)                     # (state, year, hand, dev) -> [conc]
mine = defaultdict(lambda: [0, 0])          # (year, hand, dev, mine) -> [n, floor], same job only
with open(path, encoding="latin-1", newline="") as f:
    H = [h.strip() for h in f.readline().rstrip("\r\n").split("|")]
    I = {h: i for i, h in enumerate(H)}
    for a, b in (("INSP_IND", "INSP_OPER_IND"), ("SMP_TAKEN_DT", "SAMPLE_TAKEN_DT"), ("CONC", "CONCENTRATION"),
                 ("SMP_TYPE_CD", "SAMPLE_TYPE_CD")):
        if a in I and b not in I:
            I[b] = I[a]
    need = ["INSP_OPER_IND", "SAMPLE_TAKEN_DT", "CONCENTRATION", "SAMPLE_TYPE_CD", "VOID_CD", "DEVICE_TYPE_CD", "MINE_ID"]
    miss = [k for k in need if k not in I]
    if miss:
        sys.exit("missing columns %s; header %s" % (miss, H))
    for line in f:
        line = line.rstrip("\r\n")
        if not line:
            continue
        c = line.split("|")
        if len(c) < len(H):
            c += [""] * (len(H) - len(c))
        g = lambda k: c[I[k]].strip().strip('"').strip()
        if g("VOID_CD") not in ("", "?"):
            continue
        conc = num(g("CONCENTRATION"))
        t = g("SAMPLE_TYPE_CD")
        m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", g("SAMPLE_TAKEN_DT"))
        if conc is None or conc < 0 or t in ("0", "9") or not m:
            continue
        y = int(m[3])
        if y not in YEARS:
            continue
        h = {"Y": "inspector", "N": "operator"}.get(g("INSP_OPER_IND"))
        if h is None:
            continue
        dev = "monitor" if g("DEVICE_TYPE_CD").upper() == "CPDM" else "filter"
        vals[("everything", y, h, "all")].append(conc)
        if t == "1":
            vals[("same", y, h, dev)].append(conc)
            s = mine[(y, h, dev, g("MINE_ID"))]
            s[0] += 1
            s[1] += 1 if conc <= FLOOR else 0

def cell(v):
    v = sorted(v)
    n = len(v)
    d = {"n": n, "floor": sum(1 for x in v if x <= FLOOR)}
    if n >= 100:
        d["p"] = [round(v[int((i + 0.5) / 100 * n)], 3) for i in range(100)]
        d["white"] = sum(1 for x in d["p"] if x <= FLOOR)
    return d

data = {"years": list(YEARS), "floor_mg_m3": 0.10, "ink_full_mg_m3": 2.0, "cells": {}, "matched": {}}
for y in YEARS:
    row = {}
    e = {h: cell(vals[("everything", y, h, "all")]) for h in ("operator", "inspector")}
    for h in e:
        e[h]["device"] = "all"
    row["everything"] = e
    same = {}
    for h in ("operator", "inspector"):
        fv, mv = vals[("same", y, h, "filter")], vals[("same", y, h, "monitor")]
        if h == "operator":
            dev = "monitor" if len(mv) > len(fv) else "filter"
            other = "filter" if dev == "monitor" else "monitor"
            ov = vals[("same", y, h, other)]
            c = cell(vals[("same", y, h, dev)])
            c["device"] = dev
            c["other"] = {"device": other, "n": len(ov), "floor": sum(1 for x in ov if x <= FLOOR)}
        else:
            c = cell(fv + mv)
            c["device"] = "filter" if len(fv) >= len(mv) else "monitor"
            c["devices"] = {"filter": len(fv), "monitor": len(mv)}
        same[h] = c
    row["same"] = same
    data["cells"][str(y)] = row
    # matched mine-years, same job: operator's drawn device against the inspector's (all devices)
    odev = same["operator"]["device"]
    insp = defaultdict(lambda: [0, 0])
    for (yy, h, dev, mid), s in mine.items():
        if yy == y and h == "inspector":
            insp[mid][0] += s[0]; insp[mid][1] += s[1]
    t = Counter()
    for (yy, h, dev, mid), s in mine.items():
        if yy == y and h == "operator" and dev == odev and s[0] >= 5 and insp.get(mid, [0])[0] >= 5:
            a, b = s[1] / s[0], insp[mid][1] / insp[mid][0]
            t["operator_higher" if a > b else "inspector_higher" if b > a else "equal"] += 1
    data["matched"][str(y)] = {k: t[k] for k in ("operator_higher", "inspector_higher", "equal")}

with open(out, "w") as o:
    json.dump(data, o, separators=(",", ":"), sort_keys=True)
for y in YEARS:
    r = data["cells"][str(y)]
    print(y, *["%s/%s n=%d w=%s fl=%d" % (s, h, r[s][h]["n"], r[s][h].get("white"), r[s][h]["floor"])
               for s in ("same", "everything") for h in ("operator", "inspector")], data["matched"][str(y)])

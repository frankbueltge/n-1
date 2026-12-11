#!/usr/bin/env python3
"""Exploratory (not registered). Usage: python3 -I explore1.py TABLE.txt session1.json OUT.json
(a) per year and hand, valid gravimetric samples and those carrying a threshold E;
(b) from session1.json's 0.05-wide histograms, the bands 0.8-1.2 per cell, and the ratio of the band
    beneath the line to the band below it, beside B, so B can be read against the slope of its own cell."""
import sys, json
from collections import defaultdict, Counter
tab, s1, out = sys.argv[1:4]
yr = defaultdict(Counter)
with open(tab, encoding="latin-1") as f:
    f.readline()
    for line in f:
        c = [x.strip().strip('"').strip() for x in line.rstrip("\r\n").split("|")]
        if c[11] not in ("", "?") or c[6] in ("0", "9"):
            continue
        try:
            conc = float(c[5])
        except ValueError:
            continue
        if c[28] == "CPDM":
            continue
        y = c[2].split("/")[-1]
        h = {"Y": "inspector", "N": "operator"}.get(c[1], "other")
        yr["%s|%s" % (y, h)]["grav"] += 1
        try:
            if float(c[25]) > 0:
                yr["%s|%s" % (y, h)]["withE"] += 1
        except ValueError:
            pass
d = json.load(open(s1))
bands = {}
for cell, hist in d["hist_r_0p05"].items():
    g = lambda a, b: sum(hist.get(str(i), 0) for i in range(a, b))
    b78, b89, b910, b1011, b1112 = g(14, 16), g(16, 18), g(18, 20), g(20, 22), g(22, 24)
    bands[cell] = {"0.7-0.8": b78, "0.8-0.9": b89, "0.9-1.0": b910, "1.0-1.1": b1011, "1.1-1.2": b1112,
                   "slope_below=(0.8-0.9)/(0.9-1.0)": round(b89 / b910, 3) if b910 else None,
                   "B_bins=(0.9-1.0)/(1.0-1.1)": round(b910 / b1011, 3) if b1011 else None,
                   "slope_above=(1.0-1.1)/(1.1-1.2)": round(b1011 / b1112, 3) if b1112 else None}
json.dump({"grav_by_year_hand": {k: dict(v) for k, v in sorted(yr.items())}, "bands": bands},
          open(out, "w"), indent=1, sort_keys=True)
for k, v in bands.items():
    print(k, v)
for k, v in sorted(yr.items()):
    if v["withE"]:
        print(k, dict(v))

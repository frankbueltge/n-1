#!/usr/bin/env python3
"""Project 30, session 3: the orders of the work, and what the phones of the same area heard next. Definitions in SESSION3.md.
Usage: count3.py <folder of *.jsonl.gz> <county gazetteer .txt> [out.json]. Stdlib only.
Writes session3.json: minutes, the sun's height, kinds. No office, place, date or words; the words go to the work by a hand that has read them (words3.py)."""
import sys, os, re, json, math, bisect, statistics, collections, csv
import count1, count2, read2
from count2 import HORIZON, WAITING, waits
from explore1 import kind_of
HERE = os.path.dirname(os.path.abspath(__file__))
DAY = 86400

def sun(t, lat, lon):
    """Height of the sun's centre over the horizon in degrees, no refraction (low-precision formula of the Astronomical Almanac, good to about 0.01 degrees until 2050)."""
    n = t / DAY + 2440587.5 - 2451545.0
    g = math.radians((357.528 + .9856003 * n) % 360); L = 280.460 + .9856474 * n
    lam = math.radians(L + 1.915 * math.sin(g) + .020 * math.sin(2 * g)); eps = math.radians(23.439 - 4e-7 * n)
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam)); dec = math.asin(math.sin(eps) * math.sin(lam))
    h = math.radians((280.46061837 + 360.98564736629 * n + lon) % 360) - ra
    return math.degrees(math.asin(math.sin(math.radians(lat)) * math.sin(dec) + math.cos(math.radians(lat)) * math.cos(dec) * math.cos(h)))

def gazetteer(path):
    g = {}
    for r in csv.DictReader(open(path, encoding="utf8"), delimiter="\t"):
        r = {k.strip(): v for k, v in r.items()}; g[r["GEOID"]] = (float(r["INTPTLAT"]), float(r["INTPTLONG"]))
    return g

def middle(codes, g):
    """Middle of the counties named by the order's six-digit codes (a digit for the part, two for the state, three for the county); of the state's counties where the code means the whole state."""
    pts = []
    for c in codes:
        c = c.strip()
        if len(c) == 6 and c[1:] in g: pts.append(g[c[1:]])
        elif len(c) == 6 and c.endswith("000"): pts += [v for k, v in g.items() if k.startswith(c[1:3])]
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)) if pts else None

def next_word(phones, c):
    """The first message to phones by the same office after a cancel: no test; missing persons are included here, because a phone lights up for them too."""
    for m in phones:
        if m.cog == c.cog and m.sent > c.sent and not m.test:
            k = "person" if m.persons or kind_of(m) == "missing" else "error" if m.error else "over" if count2.says_over(m) else "order" if kind_of(m) in ("leave", "stay") else "other"
            return {"minutes": round((m.sent - c.sent) / 60, 1), "kind": k}
    return None

def pair(w, c, phones, place):
    """One order and the cancel that carries the sentence."""
    return {"kind": kind_of(w), "waits": waits(w.phone), "names_another_place_to_look": bool(re.search(ELSE, w.phone)), "minutes_to_the_word": round((c.sent - w.sent) / 60, 1), "minutes_it_would_have_run_on": round((w.expires - c.sent) / 60, 1) if w.expires else None,
            "sun_at_the_order": round(sun(w.sent, *place), 1) if place else None, "sun_at_the_word": round(sun(c.sent, *place), 1) if place else None, "next": next_word(phones, c)}

from explore2 import ELSEWHERE
ELSE = ELSEWHERE
def gaps(xs):
    d = [x["next"]["minutes"] / 1440 for x in xs if x["next"]]; inf = [x["next"]["minutes"] / 1440 if x["next"] else math.inf for x in xs]; m = statistics.median(inf) if inf else None
    return {"n": len(xs), "never_since": len(xs) - len(d), "median_days": None if m in (None, math.inf) else round(m, 2), "within_a_week": sum(v <= 7 for v in d), "kinds": dict(collections.Counter(x["next"]["kind"] for x in xs if x["next"]))}

def verdicts(r):
    t = r["twelve"]; g = r["gap_twelve"]; big = 10**9
    med = big if g["median_days"] is None else g["median_days"]
    left = statistics.median(x["minutes_it_would_have_run_on"] for x in t); b = r["gap_all_without_a_word"]; bmed = big if b["median_days"] is None else b["median_days"]
    return {"P1": sum(x["kind"] == "stay" for x in t) >= 9, "P2": sum((x["sun_at_the_order"] or 0) > 0 for x in t) >= 7, "P3": med > 7, "P4": g["never_since"] >= 1, "P5": g["kinds"].get("over", 0) + g["kinds"].get("error", 0) <= 1,
            "P6": left > 60, "P7": r["offices_twelve"] < 8, "P8": sum(x["names_another_place_to_look"] for x in t) >= 6, "P9": bmed > 3}

if __name__ == "__main__":
    folder, gaz = sys.argv[1], gazetteer(sys.argv[2])
    rows, _ = count1.load(folder); rows = [m for m in rows if m.sent < HORIZON]
    res, g = count2.analyse(rows, HORIZON)
    ids = {m.ident for m in g["orders"]}; phones = [m for m in rows if m.phones]
    codes = {}
    import gzip, glob
    js = [x for x in read2.judged(folder, (res, g)) if x[3][0] == "S"]
    want = {w.ident for w, *_ in js}
    for f in glob.glob(os.path.join(folder, "*.jsonl.gz")):
        for line in gzip.open(f, "rt", encoding="utf8"):
            r = json.loads(line)
            if str(r["identifier"]).strip() in want and r["msgType"] != "Cancel": codes[str(r["identifier"]).strip()] = [q for i in r["info"] for a in i["area"] for q in a["geocode"]]
    nothing = [(w, c) for w, c, k, j in js if k == "nothing"]
    twelve = sorted([(w, c) for w, c in nothing if w.ident in ids and waits(w.phone) in WAITING], key=lambda x: (x[1].sent - x[0].sent, x[0].ident))
    P = lambda xs: [pair(w, c, phones, middle(codes.get(w.ident, []), gaz)) for w, c in xs]
    out = {"twelve": P(twelve), "offices_twelve": len({w.cog for w, _ in twelve}), "orders_without_a_word": len([1 for w, _ in nothing if w.ident in ids])}
    allp = P(nothing); out["gap_twelve"] = gaps(out["twelve"]); out["gap_all_without_a_word"] = gaps(allp)
    out["predictions"] = verdicts(out)
    if len(sys.argv) > 4: json.dump([[w.ident, c.ident] for w, c in twelve], open(sys.argv[4], "w"))   # scratch only, for the second program
    json.dump(out, open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "session3.json"), "w"), indent=1); print(json.dumps(out, indent=1))

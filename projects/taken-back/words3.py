#!/usr/bin/env python3
"""Project 30, session 3: the words of the twelve, held against the archive, and the light of their hours. Usage: words3.py <folder of *.jsonl.gz> <pairs.json from count3.py> <county gazetteer .txt>
words3.json was written by the session's hand: the longest English text for phones of each order, and the sentence in the cancel that ends it, with every name, place, address and link replaced by a block. This script changes no word.
It checks that each text stands in the archive letter for letter, a block standing for anything, and writes the work's data.json: words, minutes, the curve of the sun (two numbers and a phase, rounded), what the phones at the place heard next. Stdlib only."""
import sys, os, re, json, math, gzip, glob
import count1, count2, count3
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "..", "..", "works", "until-somebody-says-so"); B = "\u2588"
W = json.load(open(os.path.join(HERE, "words3.json"))); S = json.load(open(os.path.join(HERE, "session3.json")))["twelve"]; P = json.load(open(os.path.join(HERE, "place3.json")))["twelve"]
pairs, gaz = json.load(open(sys.argv[2])), count3.gazetteer(sys.argv[3]); want = {i for p in pairs for i in p}; by, codes = {}, {}
for f in glob.glob(os.path.join(sys.argv[1], "*.jsonl.gz")):
    for line in gzip.open(f, "rt", encoding="utf8"):
        r = json.loads(line); i = str(r["identifier"]).strip()
        if i in want: by[i] = count1.M(r); codes[i] = [q for x in r["info"] for a in x["area"] for q in a["geocode"]]
flat = lambda t: " ".join(t.split())
def stands(text, m): return bool(re.search(".+?".join(re.escape(x) for x in text.split(B)), flat(m.phone + " \n " + m.own)))
out, floor = [], []
for w, s, p, (a, b) in zip(W, S, P, pairs):
    assert stands(w["order"], by[a]), w["order"]; assert stands(w["word"], by[b]) and not stands(w["word"], by[a]), w["word"]
    lat, lon = count3.middle(codes[a], gaz); t = by[a].sent; n = t / 86400 + 2440587.5 - 2451545.0
    g = math.radians(357.528 + .9856003 * n); lam = math.radians(280.460 + .9856474 * n + 1.915 * math.sin(g) + .020 * math.sin(2 * g)); eps = math.radians(23.439 - 4e-7 * n); dec = math.asin(math.sin(eps) * math.sin(lam))
    ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))); h = (280.46061837 + 360.98564736629 * n + lon - ra + 180) % 360 - 180
    A, C = math.sin(math.radians(lat)) * math.sin(dec), math.cos(math.radians(lat)) * math.cos(dec)
    assert abs(math.degrees(math.asin(A + C * math.cos(math.radians(h)))) - s["sun_at_the_order"]) < .2
    nx = p["next_at_this_place"]; out.append({**w, "min": s["minutes_to_the_word"], "sun": [round(A, 2), round(C, 2), round(h)], "home": not re.search(r"(?i)\bevacuate\b", w["order"]), "next": [nx["days"], nx["kind"]] if nx else None})
    if not nx: floor.append((count2.HORIZON - by[b].sent) / 86400)
d = {"orders": out, "quiet_days": 10 * int(min(floor) / 10) or int(min(floor))}   # where nothing came: a number of days that has passed for all of them, so that no order can be dated by it
os.makedirs(WORK, exist_ok=True); json.dump(d, open(os.path.join(WORK, "data.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "orders and", len(out), "words stand in the archive; quiet for at least", d["quiet_days"], "days;", [o["sun"] for o in out])

#!/usr/bin/env python3
"""Draws the reading registered in SELECTION.md: 100 messages that say error and 100 that say over, fixed seed, and prints what the phones got.
Usage: read1.py <folder> [error|over]. The words go to the terminal of the session that reads them and into no file of this repository. Judgements: reading1.json."""
import sys, random, count1
rows, _ = count1.load(sys.argv[1])
_, g = count1.analyse(rows)
for name, pool in (("error", g["err"]), ("over", g["over"])):
    if len(sys.argv) > 2 and sys.argv[2] != name: continue   # "write" prints nothing and writes the judgements
    pool = sorted(pool, key=lambda m: (m.sent, m.ident))
    pick = random.Random(30).sample(range(len(pool)), min(100, len(pool)))
    print("== %s: %d of %d" % (name, len(pick), len(pool)))
    for n, i in enumerate(pick, 1): print("%d. [%s] %s" % (n, "/".join(sorted(pool[i].codes)), " | ".join(dict.fromkeys(t.strip() for t in pool[i].phone.split("\n") if t.strip()))[:420]))

# The judgements, made by the session of 2026-12-24 from the text the phones got, one letter each, in the order printed above.
# error: T takes back a warning to phones as wrong or mistaken - S speaks of a siren - O says something is over - X a test that asks to be disregarded - F a missing person was found -
#        L only says whom it does not concern - N none of these. The 29 messages the draw left out were read afterwards ("rest", by time), so all 129 are judged; only the first 100 were registered.
# over:  Y takes back, lowers or ends something - P a missing person was found - N does not ("until an all clear is given") - U unclear.
def spell(n, rest, **at): return "".join(next((k for k, v in at.items() if i in v), rest) for i in range(1, n + 1))
JUDGED = {
 "error": spell(100, "F", T={3,6,13,18,19,25,27,29,35,50,53,55,62,63,73,77,84,87,91,93,97,98}, S={15,20,43,60,74,82,94}, O={5,8}, L={11,22,47,71,83,90}, N={65},
                X={1,2,4,10,12,16,21,26,31,32,33,37,38,39,40,42,48,54,56,57,68,72,78,100}),
 "rest": "TXTFTTFFFFFFFFFXFFXXXFLTXXOXX",
 "over": spell(100, "Y", P={8,38,45,58,64,67,98}, U={28}, N={16,20,32,35,47,52,55,57,60,63,69,73,74,81,83,88,89,96,99})}
if len(sys.argv) > 2 and sys.argv[2] == "write":
    import os, json, statistics, collections
    pool = sorted(g["err"], key=lambda m: (m.sent, m.ident)); pick = random.Random(30).sample(range(len(pool)), 100)
    rest = [i for i in range(len(pool)) if i not in set(pick)]
    label = dict(zip(pick, JUDGED["error"])) | dict(zip(rest, JUDGED["rest"])); assert len(label) == len(pool) == 129
    waits, first = [], 0
    for i in sorted(i for i, k in label.items() if k == "T"):
        m = pool[i]; p = [q.sent for q in g["phones"] if q.cog == m.cog and 0 < m.sent - q.sent <= count1.DAY and not q.error]
        if p: waits.append(round((m.sent - max(p)) / 60, 1))
        else: first += 1
    out = {"note": "Judged by one reader, the session itself, from the phone text alone. No text, office or name is kept here.", "letters": {k: "".join(v) for k, v in JUDGED.items()},
           "error_registered_100": dict(collections.Counter(JUDGED["error"])), "error_all_129": dict(collections.Counter(label.values())), "over_registered_100": dict(collections.Counter(JUDGED["over"])),
           "real_corrections": {"n": sum(k == "T" for k in label.values()), "no_message_by_the_office_in_the_day_before": first, "minutes_after_the_message_before": sorted(waits), "median_min": statistics.median(waits)}}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reading1.json"), "w"), indent=1); print(json.dumps(out, indent=1))

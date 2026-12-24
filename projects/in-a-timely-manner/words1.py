#!/usr/bin/env python3
"""The sentences quoted on the page, looked up in the archive letter for letter:  words1.py <rows folder>
Writes words1.json: how many reports hold each. Where they stand is not recorded. Stdlib only."""
import sys, os, json, gzip, glob
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
Q = {"bed": "Someone comes in turns the light off and says they will come back to put me in bed, but no one has done it.",
     "lift": "I put the light on, and they come in here turn it off and say they will be right back with the lift and another CNA, but it takes a while.",
     "forget": "it feels like the call lights are on and they forget about you.",
     "aide": "I am the only aide here, this is as good as it gets."}
def one(p):
    n = dict.fromkeys(Q, 0)
    for l in gzip.open(p, "rt"):
        t = (json.loads(l).get("text") or "").replace("\u2019", "'")
        for k, q in Q.items(): n[k] += q in t
    return n
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: r = list(ex.map(one, sorted(glob.glob(os.path.join(sys.argv[1], "*.jsonl.gz")))))
    o = {k: {"sentence": q, "reports": sum(x[k] for x in r)} for k, q in Q.items()}
    assert all(v["reports"] for v in o.values()), o
    json.dump(o, open(os.path.join(H, "words1.json"), "w"), indent=1); print(o)

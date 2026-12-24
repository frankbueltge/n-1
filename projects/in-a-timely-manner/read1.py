#!/usr/bin/env python3
"""Draws the samples that are read by hand:  read1.py <rows folder> <scratch out folder>
Seed 31. 150 told waits, 100 lengths of time near the button that the rule set aside, 100 reports out of reach, 100 switched off. The texts go to scratch and are not committed;
what is committed is one letter for each, in reading1.json."""
import sys, os, json, gzip, random, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count1 as C

def main(folder, out):
    c, T, E, O, R = C.everything(folder); rnd = random.Random(31); os.makedirs(out, exist_ok=True)
    pick = {"told": rnd.sample(sorted(T, key=str), min(150, len(T))), "other": rnd.sample(sorted(O, key=str), min(100, len(O)))}
    need = collections.defaultdict(list)
    for k in pick:
        for j, r in enumerate(pick[k]): need[(r[4], r[5])].append((k, j, r[6], r[3]))
    found = {k: {} for k in ("told", "other")}; reach, off = [], []
    for p in sorted(glob.glob(os.path.join(folder, "*.jsonl.gz"))):
        for n, line in enumerate(gzip.open(p, "rt"), 1):
            hit = need.get((p, n)); r = json.loads(line)
            if not C.CALL.search(r.get("text") or ""): continue
            if hit:
                ss = C.sentences(r["text"])
                for k, j, i, v in hit: found[k][j] = f"[{v}] " + " | ".join(x[:420] for x in ss[max(0, i - 1):i + 2])
            a = b = None
            for i, s, own, q, nx in C.passages(r["text"]):
                if a is None and own and C.REACH.search(s): a = s[:420]
                if b is None and C.OFF.search(s) and C.NOHELP.search(s + " " + nx): b = q[:200] + " | " + s[:420] + " | " + nx[:200]
            if a: reach.append(a)
            if b: off.append(b)
    found["reach"] = dict(enumerate(rnd.sample(reach, min(100, len(reach))))); found["off"] = dict(enumerate(rnd.sample(off, min(100, len(off)))))
    for k, d in found.items():
        with open(os.path.join(out, k + ".txt"), "w") as f:
            for j in sorted(d): f.write(f"{j + 1:3d} {d[j]}\n")
        print(k, len(d))

if __name__ == "__main__": main(*sys.argv[1:3])

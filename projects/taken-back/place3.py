#!/usr/bin/env python3
"""Project 30, session 3, exploratory: made after session3.json was read; nothing here was predicted.
The registered count asks when the same office next wrote to phones anywhere. This asks when it next wrote to phones at the place of the order.
The outlines on the map were dropped when the archive was fetched; here they are asked for again, for the twelve orders and every later message to phones by the same offices.
Usage: place3.py <folder of *.jsonl.gz> <pairs.json from count3.py>. Writes place3.json: days and kinds, no place, no office."""
import sys, os, re, json, math, datetime
from concurrent.futures import ThreadPoolExecutor
import count1, count2, fetch
from explore1 import kind_of
HERE = os.path.dirname(os.path.abspath(__file__))
rows, _ = count1.load(sys.argv[1]); rows = [m for m in rows if m.sent < count2.HORIZON]; pairs = json.load(open(sys.argv[2])); by = {m.ident: m for m in rows}
def outline(i):
    t = datetime.datetime.fromtimestamp(by[i].sent, datetime.timezone.utc); f = lambda d: (t + datetime.timedelta(seconds=d)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    d = fetch.call(filter="sent ge '%s' and sent le '%s'" % (f(-3), f(3)), select="identifier,originalMessage", top=50)["IpawsArchivedAlerts"]
    x = next(r for r in d if r["identifier"].strip() == i)["originalMessage"]; tag = lambda n: re.findall(r"<(?:\w+:)?%s[^>]*>([^<]+)<" % n, x)
    codes = re.findall(r"<(?:\w+:)?geocode>\s*<(?:\w+:)?valueName>SAME</(?:\w+:)?valueName>\s*<(?:\w+:)?value>([^<]+)<", x)
    return [[tuple(map(float, p.split(","))) for p in q.split()] for q in tag("polygon")], [tuple(map(float, re.split("[ ,]+", c.strip()))) for c in tag("circle")], {c.strip()[1:] for c in codes}
def inside(p, q):
    r = False
    for (y1, x1), (y2, x2) in zip(q, q[1:] + q[:1]):
        if (y1 > p[0]) != (y2 > p[0]) and p[1] < (x2 - x1) * (p[0] - y1) / (y2 - y1) + x1: r = not r
    return r
def reaches(p, codes, o):
    """Does a message reach a point: its outline if it has one, else every county it names."""
    P, C, K = o
    if P or C: return "outline" if any(inside(p, q) for q in P) or any(111.2 * math.hypot(p[0] - y, (p[1] - x) * math.cos(math.radians(y))) <= r for y, x, r in C) else None
    return "whole county" if K & codes or any(k.endswith("000") and k[:2] in {c[:2] for c in codes} for k in K) else None
later = [[m for m in rows if m.phones and not m.test and m.cog == by[b].cog and m.sent > by[b].sent] for a, b in pairs]
ids = sorted({a for a, _ in pairs} | {m.ident for s in later for m in s})
with ThreadPoolExecutor(8) as ex: O = dict(zip(ids, ex.map(outline, ids)))
out = []
for (a, b), s in zip(pairs, later):
    q = O[a][0][0]; p = (sum(v[0] for v in q) / len(q), sum(v[1] for v in q) / len(q))
    hit = next(((m, h) for m in s for h in [reaches(p, O[a][2], O[m.ident])] if h), None)
    out.append({"later_messages_of_the_office": len(s), "next_at_this_place": {"days": round((hit[0].sent - by[b].sent) / 86400, 1), "by": hit[1], "kind": "person" if hit[0].persons or kind_of(hit[0]) == "missing" else "over" if count2.says_over(hit[0]) or hit[0].error else kind_of(hit[0]), "same_address_as_the_order": None} if hit else None})
    if hit and out[-1]["next_at_this_place"]["kind"] in ("leave", "stay"):                       # is it about the same place? number and street, as written in the two texts
        ad = lambda t: set(re.findall(r"\b\d{3,5}\b", t)); out[-1]["next_at_this_place"]["same_address_as_the_order"] = bool(ad(by[a].phone) & ad(hit[0].phone))
json.dump({"note": "Exploratory. The middle of the order's first outline stands for the place. A message without an outline goes to every county it names.", "twelve": out}, open(os.path.join(HERE, "place3.json"), "w"), indent=1); print(json.dumps(out, indent=0))

#!/usr/bin/env python3
"""Project 30, session 2: how an alarm ends for the phones, and whether the word it told people to wait for came. Definitions in SESSION2.md.
Usage: count2.py <folder of *.jsonl.gz> [out.json]. Stdlib only; writes aggregates only."""
import sys, os, re, json, bisect, statistics, collections, datetime
import count1
from count1 import DAY, OVER, quant
from explore1 import kind_of

WEEK = 7 * DAY
# A clause that only waits for the end does not say the end: it is cut out before the words for "over" are looked for.
CUT = re.compile(r"\b(?:until|till|unless|once|when|if|as soon as|before|hasta|cuando)\b[^.;!\n]*|\b(?:wait(?:ing)?|await(?:ing)?|listen|stand ?by|stay tuned)\b[^.;!\n]*"
                 r"|\bnot (?:yet |currently |now )?(?:be )?safe to (?:now )?return\b|\b(?:has|have|is|are) not (?:yet )?(?:been )?(?:over|lifted|ended|cancell?ed|resolved)\b", re.I)
SOMEONE = r"(?:told|notified|advised|instructed|informed|directed|contacted|say|says|said|gives?|given|issues?|issued|announces?|announced|declares?|declared|all[- ]clear|lifted|notify|clears|cleared|deems?|deemed|determines?|determined|further (?:instructions?|directions?|guidance|information|info|word|updates?|orders?|advised|instructed|notified|communication))"
WAITS = [(k, re.compile(r, re.I)) for k, r in [
    ("told", r"\b(?:until|till|unless)\b[^.;!\n]{0,90}?\b" + SOMEONE + r"\b|\b(?:wait(?:ing)?|await(?:ing)?|listen|stand ?by|stay tuned)\b[^.;!\n]{0,60}?\b(?:all[- ]clear|further|updates?|instructions?|official|officials|word|notice|notification)\b"
             r"|\bhasta que\b[^.;!\n]{0,90}?\b(?:autoridad\w*|avis\w+|indiqu\w+|dig\w+|inform\w+|notifi\w+)\b"),
    ("notice", r"\b(?:until|till) (?:further|additional|more) notice\b|\bhasta nuevo aviso\b"),
    ("comes", r"\b(?:updates?|another (?:message|alert)|follow[- ]?up (?:message|alert)|all[- ]clear|notifications?|(?:more|further|additional) (?:information|info|details|instructions|messages?|alerts?))\b[^.;!\n]{0,40}?\b(?:to follow|will (?:follow|come|be (?:sent|issued|provided|given|posted|announced|shared|released|made|forthcoming)))\b"
              r"|\b(?:we|you|authorities|officials|police|deputies|residents|the (?:city|county|sheriff\S*))(?: will|['’]ll) (?:be )?(?:notif\w+|updat\w+|advis\w+|inform\w+|told|let you know|send (?:an?|another|out)|issue (?:an?|another))\b"),
    ("time", r"\b(?:until|till|through|thru|ends?(?: at)?|expires?(?: at)?|ending(?: at)?)(?: about| approximately| around| at)? (?:\d|noon|midnight|tonight|tomorrow|this (?:morning|afternoon|evening)|sunrise|sunset|dawn|daylight|(?:mon|tues|wednes|thurs|fri|satur|sun)day|(?:jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)\w*\b)"
             r"|\bfor the next \w+|\b(?:from )?\d{1,2}(?::\d\d)? ?(?:[ap]\.?m\.?)? ?(?:-|–|to) ?\d{1,2}(?::\d\d)? ?[ap]\.?m\b|\bhasta las \d")]]
WAITING = ("told", "notice", "comes")

def waits(text):
    for k, r in WAITS:
        if r.search(text): return k
    return "silent"

def says_over(m): return not m.error and bool(OVER.search(CUT.sub(" ", m.phone)))
def missing(m): return kind_of(m) == "missing"

def orders_of(rows):
    phones = [m for m in rows if m.phones and not m.test and not m.persons]
    over = {id(m) for m in phones if says_over(m)}
    orders = [m for m in phones if not m.error and id(m) not in over and kind_of(m) in ("leave", "stay")]
    return phones, over, orders

def alarms_of(rows, horizon):
    """Orders of one office, joined into one alarm while a new one comes no later than a day after everything before it has ended."""
    phones, over, orders = orders_of(rows)
    cancels = collections.defaultdict(list)
    for c in rows:
        if c.type == "Cancel":
            for r in set(c.refs): cancels[r].append(c)
    def cancel(w):
        cs = [c for c in cancels.get(w.ident, ()) if c.sent >= w.sent and (w.expires is None or c.sent < w.expires)]
        return min(cs, key=lambda c: (c.sent, c.ident)) if cs else None
    byoffice = collections.defaultdict(list)
    for m in phones: byoffice[m.cog].append(m)
    out, run = [], {}
    for w in orders:                                     # rows, and so orders, are sorted by time
        c = cancel(w); end = c.sent if c else max(w.expires or w.sent + DAY, w.sent)
        a = run.get(w.cog)
        if a is None or w.sent > a["end"] + DAY: a = run[w.cog] = {"cog": w.cog, "orders": [], "end": 0, "cancel": None}; out.append(a)
        a["orders"].append(w); a["end"] = max(a["end"], end); a["cancel"] = c
    for a in out:
        first, last = a["orders"][0], a["orders"][-1]
        a["start"], a["last"], a["year"], a["waits"] = first.sent, last.sent, first.year, [waits(w.phone) for w in a["orders"]]
        a["wait"] = any(x in WAITING for x in a["waits"])
        a["whole"] = a["end"] + WEEK <= horizon
        l = byoffice[a["cog"]]; t = [m.sent for m in l]
        a["word"] = {}
        for h in (24, 72, 168):
            seg = l[bisect.bisect_right(t, a["start"]):bisect.bisect_right(t, a["end"] + h * 3600)]
            o = [m for m in seg if id(m) in over]
            a["word"][h] = "told" if o else "another" if any(m.sent > a["last"] for m in seg) else "nothing"
            if h == 168: a["over"] = o[0] if o else None
    return out, phones, over, orders

def tally(xs, h=168):
    c = collections.Counter(a["word"][h] for a in xs)
    return {"n": len(xs), "told": c["told"], "another": c["another"], "nothing": c["nothing"], "told_share": round(c["told"] / len(xs), 4) if xs else None}

def own_words(w, k):
    n = lambda t: " ".join(re.sub(r"\W+", " ", t.lower()).split())
    own, was = n(k.own + " " + k.phone), n(w.own + " " + w.phone)
    return bool(own) and not (n(k.own) == n(w.own) and (not k.phone or n(k.phone) == n(w.phone))) and own != was

def analyse(rows, horizon):
    alarms, phones, over, orders = alarms_of(rows, horizon)
    whole = [a for a in alarms if a["whole"]]
    wt, nw = [a for a in whole if a["wait"]], [a for a in whole if not a["wait"]]
    ca, ro = [a for a in whole if a["cancel"]], [a for a in whole if not a["cancel"]]
    told = [a for a in whole if a["over"]]
    both = [a for a in told if a["cancel"]]
    span = lambda xs: {k: tally([x for x in xs if a <= x["year"] <= b]) for k, (a, b) in {"2012-2019": (2012, 2019), "2020-2022": (2020, 2022), "2023-2026": (2023, 2026)}.items()}
    res1, g = count1.analyse(rows)
    pool = []                                            # every warning (no order needed) that was cancelled before it ran out by a cancel with words of its own
    after = g["after"]
    for w in phones:
        if w.error or id(w) in over: continue
        cs = [c for c in g["bycancel"].get(w.ident, ()) if c.sent >= w.sent and (w.expires is None or c.sent < w.expires)]
        if cs:
            c = min(cs, key=lambda c: (c.sent, c.ident)); ms = after(w, c.sent + DAY)
            if own_words(w, c): pool.append((w, c, "told" if any(id(m) in over for m in ms) else "another" if ms else "nothing"))
    t0, t1 = (datetime.datetime(2012, 6, 1, tzinfo=datetime.timezone.utc).timestamp(), datetime.datetime(2022, 5, 1, tzinfo=datetime.timezone.utc).timestamp())
    res = {"warnings_session_1": res1["warnings"], "orders": len(orders), "orders_by_class": dict(collections.Counter(waits(w.phone) for w in orders)),
           "orders_by_kind": dict(collections.Counter(kind_of(w) for w in orders)), "say_over": len(over), "say_over_session_1": res1["say_over"],
           "say_over_2012_06_to_2022_04": sum(t0 <= m.sent < t1 for m in phones if id(m) in over),
           "alarms_all": len(alarms), "alarms": len(whole), "offices": len({a["cog"] for a in whole}), "orders_per_alarm": dict(sorted(collections.Counter(min(len(a["orders"]), 10) for a in whole).items())),
           "ends": tally(whole), "ends_24h": tally(whole, 24), "ends_72h": tally(whole, 72), "waiting": tally(wt), "waiting_24h": tally(wt, 24), "waiting_72h": tally(wt, 72), "not_waiting": tally(nw), "cancelled": tally(ca), "ran_out": tally(ro),
           "waiting_by_class": {k: tally([a for a in wt if next(x for x in WAITING if x in a["waits"]) == k]) for k in WAITING}, "by_span": span(whole), "waiting_by_span": span(wt),
           "first_order_to_word": quant([a["over"].sent - a["start"] for a in told]), "waiting_first_order_to_word": quant([a["over"].sent - a["start"] for a in told if a["wait"]]),
           "word_minus_cancel_min": {"n": len(both), "within_15": sum(abs(a["over"].sent - a["cancel"].sent) <= 900 for a in both), "word_first": sum(a["over"].sent < a["cancel"].sent for a in both)},
           "cancels_with_words": {"n": len(pool), "without_persons": sum(not (missing(w) or missing(c)) for w, c, _ in pool)}}
    return res, dict(alarms=whole, orders=orders, phones=phones, over=over, pool=[x for x in pool if not (missing(x[0]) or missing(x[1]))], bycancel=g["bycancel"])

def verdicts(r):
    c, n = r["orders_by_class"], r["orders"]
    w = r["first_order_to_word"]["median_min"]; b = r["word_minus_cancel_min"]; s = r["by_span"]
    return {"P1": n >= 8343 + 300, "P2": sum(c.get(k, 0) for k in WAITING) / n >= .25, "P3": c.get("time", 0) / n < .1, "P4": r["ends"]["told_share"] < 1 / 3, "P5": r["waiting"]["told_share"] > r["not_waiting"]["told_share"],
            "P6": r["waiting"]["told_share"] < .5, "P7": r["cancelled"]["told_share"] > r["ran_out"]["told_share"], "P8": 120 <= w <= 720, "P9": b["within_15"] / b["n"] > .5, "P10": s["2023-2026"]["told_share"] > s["2012-2019"]["told_share"]}

HORIZON = datetime.datetime(2026, 12, 24, tzinfo=datetime.timezone.utc).timestamp()
if __name__ == "__main__":
    rows, _ = count1.load(sys.argv[1])
    rows = [m for m in rows if m.sent < HORIZON]
    res, _ = analyse(rows, HORIZON)
    try: res["predictions"] = verdicts(res)
    except (ZeroDivisionError, KeyError, TypeError) as e: res["predictions"] = "not computable: %r" % e
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "session2.json")
    json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))

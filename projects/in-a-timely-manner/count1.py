#!/usr/bin/env python3
"""Session 1's count, over the rows fetch.py writes:  count1.py <rows folder> <out.json>
What a rule cannot decide (who speaks, whether it is really a wait) is read by hand afterwards from samples; see read1.py. Stdlib only."""
import sys, os, re, json, gzip, glob, statistics, collections
from concurrent.futures import ProcessPoolExecutor

# ---- the text, in sentences
def clean(t):
    t = (t or "").replace("_x000D_", " ").replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u00a0", " ").replace("\u2013", "-").replace("\u2014", "-")
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\b([apAP])\.\s?([mM])\.", lambda m: (m[1] + m[2]).lower(), t)
    return re.sub(r"\b(Mrs?|Ms|Dr|Nos?|approx|mins?|hrs?|vs|etc|e\.g|i\.e|Rm|St)\.(?=\s)", r"\1", t, flags=re.I)

SPLIT = re.compile(r"""(?<=[.!?])["')\]]*\s+(?=["'(\[]*[A-Z0-9#])|(?<=[a-z)\]"'][.!?])(?=["'(\[]?[A-Z][a-z])""")
def sentences(t): return [s for s in SPLIT.split(clean(t)) if s and s.strip()]

CALL = re.compile(r"\b(?:nurses?'?[- ])?call(?:ing)?[- ]?(?:light|bell|button|cord|device|pendant|pad|string|system|buzzer)s?\b|\bnurse[- ]call\b", re.I)

BARE = re.compile(r"\b(?:the|her|his|their|my|a) (?:light|bell|buzzer)s?\b|\blights? (?:was|were|is|are|on|off)\b", re.I)

# ---- lengths of time
WORDS = {w: i + 1 for i, w in enumerate("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
WORDS.update({"twenty": 20, "thirty": 30, "forty": 40, "fourty": 40, "fifty": 50, "sixty": 60, "ninety": 90, "twenty-five": 25, "thirty-five": 35, "forty-five": 45})
N = r"(?:\d+(?:\.\d+)?|(?:twenty|thirty|forty)[- ]five|" + "|".join(sorted((w for w in WORDS if "-" not in w), key=len, reverse=True)) + ")"
MIN, HR = r"min(?:ute)?s?\b", r"(?:hours?|hrs?)\b"
ONE = [  # (pattern, minutes)
    (rf"(?P<h>{N}|an?)[- ]?{HR},?(?: and)? (?P<m>{N})[- ]?{MIN}", lambda g: num(g["h"]) * 60 + num(g["m"])),
    (rf"(?P<h>{N}|an) and (?:a|one)[- ]half {HR}|(?P<h2>\d+) 1/2 {HR}|(?P<h3>{N}|an) {HR} and (?:a|one)[- ]half", lambda g: num(g["h"] or g["h2"] or g["h3"]) * 60 + 30),
    (rf"(?:a |one )?half(?: of)?(?:[- ]an?)?[- ]{HR}|1/2 (?:an? )?{HR}", lambda g: 30),
    (rf"(?P<h>{N}|an)[- ]?{HR}", lambda g: num(g["h"]) * 60),
    (rf"(?P<m>{N})[- ]?{MIN}", lambda g: num(g["m"])),
]
def num(x):
    x = x.lower().replace(" ", "-")
    return 1 if x in ("a", "an") else WORDS[x] if x in WORDS else float(x)
ONE = [(re.compile(r"(?<![\w.:/-])(?:" + p + ")", re.I), f) for p, f in ONE]
RANGE = re.compile(rf"(?<![\w.:/-])(?P<a>{N}) ?(?:to|or|-|and) ?(?P<b>{N})[- ]?(?P<u>{MIN}|{HR})", re.I)
VAGUE = re.compile(rf"\b(?:for|several|a few|few|a couple(?: of)?|couple(?: of)?|many) {HR}", re.I)

def durations(s):
    """[(start, end, minutes or None)], left to right; a range counts once, with its lower end."""
    hits = []
    for m in RANGE.finditer(s):
        a, b = num(m["a"]), num(m["b"])
        if a < b: hits.append((m.start(), m.end(), a * (60 if m["u"][0] in "hH" else 1)))
    for p, f in ONE:
        for m in p.finditer(s): hits.append((m.start(), m.end(), f(m.groupdict() if not m.groupdict() else collections.defaultdict(lambda: None, m.groupdict()))))
    for m in VAGUE.finditer(s): hits.append((m.start(), m.end(), None))
    out = []
    for h in sorted(hits, key=lambda h: (h[0], -h[1])):
        if out and h[0] < out[-1][1]: continue
        if out and h[2] and out[-1][2] and re.fullmatch(r" ?(?:to|or|-|and up to|up to|and sometimes) ?(?:about |over |even |up to )?", s[out[-1][1]:h[0]]):
            out[-1] = (out[-1][0], h[1], min(out[-1][2], h[2])); continue
        out.append(h)
    return out

NOT_BEFORE = re.compile(r"(?:\bevery|\beach|\blast|\bpast|\bprevious|\bnext|\bfirst|\bq|\bper|\bage)\s*$", re.I)
NOT_AFTER = re.compile(r"^[- ]?(?:ago\b|earlier\b|prior\b|old\b|shifts?\b|checks?\b|a day\b|per day\b|per week\b|a week\b|period\b|supply\b|notice\b|nursing\b|care\b|survey\b|report\b|after (?:meals|admission|the (?:fall|incident))|(?:before|after) (?:breakfast|lunch|dinner|supper|meals?|bed|the shift|the end))", re.I)
SHOULD = re.compile(r"\b(?:should|expect\w*|expectation|goal|supposed|must|ideal\w*|target|maximum|polic(?:y|ies)|try|tries|aim\w*|required?|standard)\b", re.I)
LIMIT = re.compile(r"(?:\bwithin|\bno (?:longer|more) than|\bless than|\bunder)\s+(?:a |the )?(?:about |approximately |maximum of )?$", re.I)
NOT = re.compile(r"\b(?:not|never|nobody|no ?one|nor)\b|n't\b", re.I)
WAIT = re.compile(r"\bwait|\b(?:took|takes?|taking|taken)\b|\bunanswered|\brespon[ds]|\banswer|\bno ?(?:one|body|staff)\b|\bnever\b|\bto (?:come|get|be)\b|\bbefore (?:any|some|staff|they|the|he|she|a |an |help|getting|being|receiv)|\b(?:been|was|were|stay\w*|remain\w*|left|kept|went|go|goes) (?:\w+ )?(?:on|lit|ringing|going|activated|sitting|lying|laying|in)\b|\b(?:sat|lay|laid|sitting|lying|laying|sit|lie)\b|\bringing\b|\bon for\b|\bactivated for\b|\blong(?:er|est)?\b|\bup to\b|\bcame\b|\barriv|\breturned\b|\bget (?:help|assist|changed|some)|\bassist", re.I)

def kind(s, a, b, v):
    """told (a wait somebody tells of), expected (how long it should take) or other."""
    before, after = s[:a], s[b:]
    if NOT_BEFORE.search(before) or NOT_AFTER.search(after) or (v and v > 1440): return "other"
    near = s[max(0, a - 90):b + 90]
    if SHOULD.search(s[max(0, a - 70):a]) and (v is None or v <= 60): return "expected"
    if LIMIT.search(before) and not NOT.search(s[max(0, a - 45):a]) and (v is None or v <= 60): return "expected"
    return "told" if WAIT.search(near) else "other"

REACH = re.compile(r"(?:\bout of|\boutside(?: of)?|\bbeyond|\bnot (?:\w+ ){0,3}?(?:with)?in|n't (?:\w+ ){0,3}?(?:with)?in|\baway from|\bnowhere near|\bunable to|\bcould ?not|\bcouldn't|\bcannot|\bcan't|\bnot able to|\bwithout|\bfail\w* to (?:ensure|keep|place|have|provide|make|maintain|put|leave)[^.;]{0,120}?\b(?:with)?in)\b[^.;]{0,40}?\breach|\b(?:not|n't) (?:\w+ )?accessible|\binaccessible", re.I)
OFF = re.compile(r"\b(?:turn|shut|switch|click)(?:s|es|ed|ing|ting)?\b[^.;]{0,50}?\boff\b|\b(?:cancel|deactivat|silenc|reset|clear)\w*\b[^.;]{0,30}?\b(?:call|light|bell)", re.I)
NOHELP = re.compile(r"\bwithout\b|\bnever\b|\bnot\b|n't\b|\bleav\w*|\bleft\b|\bwalk\w* (?:out|away|off)|\bforg[eo]t\w*|\breturn\w*|\bc[oa]me back|\bcoming back|\bbe (?:right )?back|\banother\b|\bagain\b|\bignor\w*|\bbusy\b|\bin a minute|\bwait\w*", re.I)
WANT = {"toilet": r"\bbathroom|\btoilet|\brestroom|\brest room|\bcommode|\bbed ?pan|\burina|\bbriefs?\b|\bdiaper|\bincontinen|\bsoiled|\bwet(?:ting)?\b|\burine|\bbowel|\bstool|\bfeces|\bpee\b|\bpoop|\bvoid|\bchanged\b|\bpull[- ]?up",
        "pain": r"\bpain\b|\bmedicat|\bmedicine|\bpills?\b", "breath": r"\bbreath|\boxygen|\bsuction|\bchok|\btrach", "water": r"\bwater\b|\bthirst|\bdrink|\bice\b",
        "moved": r"\bget (?:up|out of bed|into bed|in bed|back)|\bback to bed|\bout of bed|\binto bed|\bto bed\b|\bwheelchair|\btransfer|\breposition|\bturned over", "fell": r"\bfell\b|\bfall(?:s|en|ing)?\b|\bon the floor"}
WANT = {k: re.compile(v, re.I) for k, v in WANT.items()}

def passages(text):
    """Every sentence with the button in it or in the sentence before, with its neighbours."""
    ss = sentences(text); has = [bool(CALL.search(s)) for s in ss]; named = has[:]
    for i, s in enumerate(ss):  # "the light", "the bell" within three sentences of the full name mean the same thing
        if not has[i] and BARE.search(s) and any(named[max(0, i - 3):i]): has[i] = True
    for i, s in enumerate(ss):
        if has[i] or (i and has[i - 1]):
            yield i, s, has[i], (ss[i - 1] if i else ""), (ss[i + 1] if i + 1 < len(ss) else "")

def norm(s): return re.sub(r"\W+", " ", s.lower()).strip()

def read(path):
    """One file of rows: counts by row, and the waits found."""
    c = collections.Counter(); told, exp, other = [], [], []; reports = []; homes, visits = set(), set()
    for line in gzip.open(path, "rt"):
        r = json.loads(line); t = r.get("text") or ""; g = (r.get("grade") or "?").strip()[:1].upper(); cp = str(r.get("complaint") or "").strip().upper()[:1]
        homes.add(r["home"]); visits.add((r["home"], r["date"])); c["rows"] += 1; c["grade " + g] += 1; c["complaint " + (cp or "-")] += 1; c["full cells"] += len(t) >= 32700; c["empty"] += not t.strip()
        if not CALL.search(t): continue
        c["call"] += 1; c["call grade " + g] += 1; row = {"reach": 0, "off": 0}; w = []; e = []
        for i, s, own, p, n in passages(t):
            if own and REACH.search(s): row["reach"] = 1
            if OFF.search(s) and NOHELP.search(s + " " + n): row["off"] = 1
            for a, b, v in durations(s):
                k = kind(s, a, b, v); rec = (r["home"], r["date"], norm(s), v, path, c["rows"], i)
                if k == "told": told.append(rec + ([x for x, y in WANT.items() if y.search(p + " " + s + " " + n)],)); w.append(v)
                elif k == "expected": exp.append(rec); e.append(v)
                else: other.append(rec)
        for k in row: c[k] += row[k]; c[k + " grade " + g] += row[k]
        wv = [v for v in w if v]; ev = [v for v in e if v]
        if w: c["told"] += 1; c["told grade " + g] += 1; c["told complaint " + (cp or "-")] += 1
        if wv and max(wv) >= 60: c["told60"] += 1; c["told60 grade " + g] += 1
        if wv or ev or row["reach"] or row["off"]: reports.append((r["home"], r["date"], r.get("tag"), g, max(wv) if wv else None, min(ev) if ev else None, max(ev) if ev else None, row["reach"], row["off"], (r.get("state") or "")))
    return c, told, exp, other, reports, homes, visits

def distinct(rows):
    d = {}
    for r in rows: d.setdefault(r[:4], r)
    return list(d.values())

def med(v): return statistics.median(v) if v else None

def everything(folder):
    fs = sorted(glob.glob(os.path.join(folder, "*.jsonl.gz"))); c = collections.Counter(); T, E, O, R = [], [], [], []; hs, vs = set(), set()
    with ProcessPoolExecutor(min(4, len(fs))) as ex:
        for a, t, e, o, r, h, w in ex.map(read, fs): c.update(a); T += t; E += e; O += o; R += r; hs |= h; vs |= w
    c["homes"], c["visits"] = len(hs), len(vs)
    return c, distinct(T), distinct(E), distinct(O), R

def main(folder, out):
    c, T, E, O, R = everything(folder)
    v = [t[3] for t in T if t[3]]; ev = [e[3] for e in E if e[3]]
    both = [(r[4], r[6]) for r in R if r[4] and r[6]]
    letters = "ABCDEFGHIJKL"; want = collections.Counter(x for t in T for x in t[7]); named = sum(bool(t[7]) for t in T)
    grade = lambda pre: {g: c[pre + g] for g in letters if c[pre + g]}
    share = lambda d, s: round(100 * sum(d.get(x, 0) for x in s) / max(1, sum(d.values())), 2)
    o = {"rows": c["rows"], "empty": c["empty"], "full_cells": c["full cells"], "homes": c["homes"], "visits": c["visits"],
         "grades": grade("grade "), "rows_complaint": {k[10:]: n for k, n in c.items() if k.startswith("complaint ")},
         "call": c["call"], "reach": c["reach"], "off": c["off"], "told_rows": c["told"], "told60_rows": c["told60"],
         "told": {"distinct": len(T), "with_minutes": len(v), "vague": len(T) - len(v), "median": med(v), "ge30": sum(x >= 30 for x in v), "ge60": sum(x >= 60 for x in v), "ge120": sum(x >= 120 for x in v), "multiple_of_15": sum(x % 15 == 0 for x in v),
                  "values": sorted(collections.Counter(v).items()), "homes": len({t[0] for t in T}), "want": dict(want.most_common()), "want_named": named},
         "expected": {"distinct": len(E), "with_minutes": len(ev), "median": med(ev), "values": sorted(collections.Counter(ev).items())},
         "both": {"rows": len(both), "longer": sum(a > b for a, b in both), "median_ratio": round(med([a / b for a, b in both]), 2) if both else None},
         "other": len(O), "grades_call": grade("call grade "), "grades_told": grade("told grade "), "grades_told60": grade("told60 grade "), "grades_reach": grade("reach grade "), "grades_off": grade("off grade "),
         "told_complaint": {k[15:]: n for k, n in c.items() if k.startswith("told complaint ")}}
    o["no_harm_pct"] = {k: share(o[k], "ABCDEF") for k in ("grades", "grades_call", "grades_told", "grades_told60", "grades_off", "grades_reach")}
    json.dump(o, open(out, "w"), indent=1); print(json.dumps({k: x for k, x in o.items()}, indent=None)[:6000])

if __name__ == "__main__": main(sys.argv[1], sys.argv[2])

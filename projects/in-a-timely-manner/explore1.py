#!/usr/bin/env python3
"""Exploratory, written after the registered count was seen:  explore1.py <rows folder> <out.json> [pickle of the lengths, for reading samples; scratch only]
Two things the count did not know. (1) The texts carry <BR/> marks and HTML entities, so many sentences were never split; here a mark ends a line.
(2) The reports quote the homes' own call logs. Here every length is filed as logged (the machine's), seen (the inspector's) or told (somebody's word). Rules of count1.py otherwise. Stdlib only."""
import sys, os, re, json, gzip, glob, html, random, collections
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count1 as C

def lines(t):
    out = []
    for x in re.split(r"<\s*BR\s*/?\s*>", html.unescape(t or ""), flags=re.I):
        x = x.strip()
        if not x: continue
        if out and x[:1].islower() and not re.search(r"[.!?:;]['\")]*$", out[-1]): out[-1] += " " + x
        else: out.append(x)
    return out
def sentences(t): return [s for l in lines(t) for s in C.sentences(l)]

LOG = re.compile(r"\b(?:logs?|audits?|print-?outs?|monitor (?:board|screen)|screen|on the monitor|monitor showed|displayed|had been (?:on|active|activated) for|alarm (?:history|report)|(?:call|device|light|bell|alarm|response|activity|system|event|summary|wait|history|detail\w*)\s+(?:\w+\s+){0,2}(?:reports?|records?|history|data)|elapsed|response report|(?:call|alarm) duration)\b", re.I)
RT = re.compile(r"\b(?:response|wait) times?\b", re.I)
SEC = re.compile(r"\b(?:\d+|and) ?-?sec(?:ond)?s?\b", re.I)
STAMP = re.compile(r"\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b.*?\b\d{1,2}:\d{2}|\b\d{1,2}:\d{2}\b.{0,20}\b(?:to|until|-|through|and)\b.{0,12}\b\d{1,2}:\d{2}", re.I)
VOICE = re.compile(r"\b(?:stated?|states|said|says|reported|reports that|told|indicated|complain\w*|voiced|expressed|felt|shared|explained|recalled|alleg\w*|interview\w*|concerns?|grievance|council|per resident)\b", re.I)
TIMES = re.compile(r"\b(?:instances|occurrences|occasions|duration)\b|\b\d{1,2}:\d{2}\b", re.I)
SEEN = re.compile(r"\b(?:surveyors?|observ\w+|continuous)\b", re.I)

SAID = {"timely": re.compile(r"\btimely\b", re.I), "timely manner": re.compile(r"\btimely (?:manner|fashion)\b", re.I), "prompt": re.compile(r"\bprompt(?:ly)?\b", re.I), "as soon as possible": re.compile(r"\bas soon as possible\b|\bASAP\b", re.I)}

def who(ss, i, a, b):
    """logged, seen or told"""
    s = ss[i]; near = s[max(0, a - 160):b + 60]; before = " ".join(ss[max(0, i - 2):i])[-500:]
    if SEC.search(s[a:b + 18]) or re.search(r"\d\.(?!5\b|0\b)\d", s[a:b]): return "logged"
    if RT.search(near) and not VOICE.search(near) and not VOICE.search(before): return "logged"
    if LOG.search(near) and not re.search(r"\bsaid|\btold\b", near[:160], re.I): return "logged"
    if STAMP.search(s) and not VOICE.search(near) and any(LOG.search(x) for x in ss[max(0, i - 14):i]): return "logged"
    if VOICE.search(near): return "told"
    m = list(LOG.finditer(s[:a]))
    if m and not VOICE.search(s[m[-1].end():a]): return "logged"
    if TIMES.search(s) and not VOICE.search(s): return "seen" if SEEN.search(s) else "logged"
    if SEEN.search(near): return "seen"
    if VOICE.search(before): return "told"
    return "seen" if SEEN.search(before) else "told"

def one(path):
    out = {"T": [], "rows": [], "n": collections.Counter(), "tags": collections.Counter(), "toldtags": collections.Counter(), "years": collections.Counter()}
    for n, line in enumerate(gzip.open(path, "rt"), 1):
        r = json.loads(line); t = r.get("text") or ""; out["years"][str(r.get("date"))[:4]] += 1
        if not C.CALL.search(t): continue
        ss = sentences(t); has = [bool(C.CALL.search(s)) for s in ss]; named = has[:]; g = (r.get("grade") or "?").strip()[:1].upper(); tag = str(r.get("tag") or "").strip().lstrip("Ff0")
        for i, s in enumerate(ss):
            if not has[i] and C.BARE.search(s) and any(named[max(0, i - 3):i]): has[i] = True
        off = reach = 0; mx = {}; inlog = -99
        near = [s for i, s in enumerate(ss) if has[i]]
        for k, p in SAID.items(): out["n"][k] += any(p.search(s) for s in near)
        out["n"]["minutes expected"] += any(C.kind(s, a, b, v) == "expected" for s in near for a, b, v in C.durations(s))
        for i, s in enumerate(ss):
            if LOG.search(s) and (has[i] or (i and has[i - 1])): inlog = i
            if has[i] or (i and has[i - 1]) or i - inlog <= 14:
                nx = ss[i + 1] if i + 1 < len(ss) else ""; pv = ss[i - 1] if i else ""
                own = has[i] or (i and has[i - 1])
                if own and has[i] and C.REACH.search(s): reach = 1
                if own and C.OFF.search(s) and C.NOHELP.search(s + " " + nx): off = 1
                for a, b, v in C.durations(s):
                    k = C.kind(s, a, b, v); w = who(ss, i, a, b)
                    if w == "logged":
                        if k == "expected" or C.NOT_BEFORE.search(s[:a]) or C.NOT_AFTER.search(s[b:]) or not v or v > 1440 or re.search(r"\b(?:over|greater than|more than|exceed\w*|than|within|above)\s*$", s[:a], re.I): continue
                    elif not own or k != "told": continue
                    out["T"].append((r["home"], r["date"], C.norm(s), v, w, n, g, [x for x, y in C.WANT.items() if y.search(pv + " " + s + " " + nx)]))
                    if v: mx[w] = max(mx.get(w, 0), v)
        out["n"]["off"] += off; out["n"]["reach"] += reach; out["n"]["button"] += 1; out["tags"][tag] += 1
        if off: out["n"]["off homes " + str(r["home"])] = 1
        if "told" in mx: out["toldtags"][tag] += 1
        if "told" in mx and "logged" in mx: out["rows"].append((r["home"], r["date"], mx["told"], mx["logged"]))
    return out

def sums(v):
    v = [x for x in v if x]; q = sorted(v)
    return {"n": len(v), "median": C.med(v), "quarter": q[len(q) // 4], "three_quarters": q[3 * len(q) // 4], "ge30": round(100 * sum(x >= 30 for x in v) / len(v), 1), "ge60": round(100 * sum(x >= 60 for x in v) / len(v), 1), "ge120": round(100 * sum(x >= 120 for x in v) / len(v), 1),
            "multiple_of_15": round(100 * sum(x % 15 == 0 for x in v) / len(v), 1), "still_after": {str(m): round(100 * sum(x > m for x in v) / len(v), 1) for m in (5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240)}}

def main(folder, out):
    fs = sorted(glob.glob(os.path.join(folder, "*.jsonl.gz"))); T = []; rows = []; n = collections.Counter(); tags, tt, years = collections.Counter(), collections.Counter(), collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for p, o in zip(fs, ex.map(one, fs)):
            T += [t[:5] + (p,) + t[5:] for t in o["T"]]; rows += o["rows"]; n.update(o["n"]); tags.update(o["tags"]); tt.update(o["toldtags"]); years.update(o["years"])
    d = {}
    for t in T: d.setdefault((t[0], t[1], t[2], t[3]), t)
    D = list(d.values()); by = {w: [t for t in D if t[4] == w] for w in ("told", "logged", "seen")}
    pairs = sorted({r for r in rows})
    res = {"note": "exploratory; the registered count is session1.json", "reports": {"button": n["button"], "off": n["off"], "reach": n["reach"], "off_homes": sum(k.startswith("off homes") for k in n)}, "said_with_the_button": {k: n[k] for k in [*SAID, "minutes expected"]},
           "all": sums([t[3] for t in D]), **{w: {**sums([t[3] for t in x]), "vague": sum(not t[3] for t in x), "homes": len({t[0] for t in x}), "values": sorted(collections.Counter(t[3] for t in x if t[3]).items()) if w != "logged" else None} for w, x in by.items()},
           "logged_by_minute": sorted(collections.Counter(int(t[3]) for t in by["logged"]).items()),
           "want_told": dict(collections.Counter(x for t in by["told"] for x in t[8]).most_common()), "want_told_named": sum(bool(t[8]) for t in by["told"]),
           "both_in_one_report": {"distinct": len(pairs), "log_at_least_as_long": sum(b >= a for _, _, a, b in pairs), "log_half_or_more": sum(b >= a / 2 for _, _, a, b in pairs), "median_longest_told": C.med([p[2] for p in pairs]), "median_longest_logged": C.med([p[3] for p in pairs])},
           "rows_by_year": dict(sorted(years.items())), "tags_button": tags.most_common(12), "tags_told": tt.most_common(12)}
    json.dump(res, open(out, "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k != "logged_by_minute"})[:5000])
    if len(sys.argv) > 3: import pickle; pickle.dump(T, open(sys.argv[3], "wb"))

if __name__ == "__main__": main(sys.argv[1], sys.argv[2])

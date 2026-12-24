#!/usr/bin/env python3
"""Project 30, session 1: how a warning to phones is taken back. Definitions in SELECTION.md.
Usage: count1.py <folder of *.jsonl.gz> [out.json]. Stdlib only; reads everything, writes aggregates only."""
import sys, os, re, json, gzip, glob, bisect, datetime, statistics, collections

TESTCODES = {"RWT", "RMT", "NPT", "NAT", "NST", "DMO"}
PERSONCODES = {"CAE", "BLU", "MEP"}
NOTTEST = re.compile(r"\b(?:not|no)\s+(?:a|an)?\s*(?:test|drill|exercise)\b", re.I)
TEST = re.compile(r"\bthis is (?:only |just )?(?:a|an) (?:[\w-]+ ){0,4}(?:test|drill|exercise)\b|\btest (?:message|alert|of the|only)\b|\bonly a test\b|^\W*test\b|\btest\W+test\b|\besto es (?:solo |s[oó]lo )?una prueba\b", re.I)
ERROR = re.compile(r"\bdisregard\b|\bin error\b|\bfalse alarm\b|\bby mistake\b|\bmistaken(?:ly)?\b|\berroneous(?:ly)?\b|\baccidentally\b|\binadvertent(?:ly)?\b|\bplease ignore\b"
                   r"|\bignore (?:the|this|that|previous|prior|last|earlier|all)\b|\bcaso omiso\b|\bpor error\b|\bignore (?:el|la|este|esta)\b", re.I)
OVER = re.compile(r"\ball[- ]clear\b|\blifted\b|\bno longer\b|\bcancel(?:l?ed|l?ing|l?ation|s)?\b|\brescind(?:ed|ing)?\b|\b(?:has|have|is|are) (?:now )?(?:ended|over|resolved)\b|\bresolved\b"
                  r"|\b(?:safe to|may|can) (?:now )?return\b|\breopen(?:ed)?\b|\bno (?:current |immediate |further )?(?:threat|danger|emergency)\b|\bdowngraded\b|\bexpired\b|\bin custody\b|\bapprehended\b"
                  r"|\blevantad[ao]\b|\bcancelad[ao]\b|\bya no\b", re.I)
DAY = 86400

def ts(s):
    if not s: return None
    s = s.strip().replace("Z", "+00:00")
    try: d = datetime.datetime.fromisoformat(s)
    except ValueError: return None
    return (d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)).timestamp()

def pairs(x):
    """valueName/value pairs from [{name: value}, ...], [{valueName:, value:}, ...] or {name: value}."""
    if isinstance(x, dict): x = [x]
    for d in x or []:
        if not isinstance(d, dict): continue
        if "valueName" in d: yield str(d["valueName"]), str(d.get("value") or "")
        else:
            for k, v in d.items():
                for w in v if isinstance(v, list) else [v]: yield str(k), "" if w is None else str(w)

def refs(x):
    out = []
    for r in (x if isinstance(x, list) else [x] if x else []):
        if isinstance(r, dict):
            if r.get("identifier"): out.append(str(r["identifier"]).strip())
        else:
            for t in str(r).split():
                p = t.split(",")
                out.append((p[1] if len(p) >= 3 else t).strip())
    return out

class M:
    __slots__ = "ident cog sent type refs codes expires phone own desc handling blocked test persons error over year".split()
    def __init__(s, r):
        s.ident, s.cog, s.sent, s.type = str(r["identifier"]).strip(), r.get("cogId"), ts(r["sent"]), r["msgType"]
        s.year = int(r["sent"][:4])
        s.refs = refs(r.get("references"))
        s.codes, s.handling, s.blocked, phone, own, desc, exp = set(), set(), False, [], [r.get("note") or ""], [], []
        for i in r.get("info") or []:
            s.codes |= {v.strip().upper() for _, v in pairs(i.get("eventCode"))}
            exp.append(ts(i.get("expires")))
            own += [i.get("headline") or "", i.get("description") or "", i.get("instruction") or ""]
            desc.append(i.get("description") or "")
            for k, v in pairs(i.get("parameter")):
                K = k.strip().upper()
                if K in ("CMAMTEXT", "CMAMLONGTEXT") and v.strip(): phone.append(v.strip())
                elif K == "BLOCKCHANNEL" and v.strip().upper() == "CMAS": s.blocked = True
                elif K == "WEAHANDLING": s.handling.add(v.strip().upper())
        s.expires = max([e for e in exp if e] or [0]) or None
        s.phone, s.own, s.desc = " \n ".join(phone), " \n ".join(own), " ".join(" ".join(desc).split()).lower()
        both = NOTTEST.sub(" ", s.phone), NOTTEST.sub(" ", s.own)
        s.test = bool(s.codes & TESTCODES) or any("TEST" in h for h in s.handling) or any(TEST.search(t) for t in both)
        s.persons = bool(s.codes & PERSONCODES) or any("AMBER" in h for h in s.handling)
        s.error = bool(ERROR.search(s.phone))
        s.over = not s.error and bool(OVER.search(s.phone))

    @property
    def phones(s): return s.type in ("Alert", "Update") and bool(s.phone) and not s.blocked

def load(folder):
    rows, status = [], collections.Counter()
    for f in sorted(glob.glob(os.path.join(folder, "*.jsonl.gz"))):
        for line in gzip.open(f, "rt", encoding="utf8"):
            r = json.loads(line)
            if "noaa.gov" in r["sender"].lower(): status["(Weather Service, other sender)"] += 1; continue
            status[r["status"]] += 1
            if r["status"] == "Actual":
                m = M(r)
                if m.sent: rows.append(m)
    rows.sort(key=lambda m: (m.sent, m.ident))
    return rows, status

def quant(v):
    v = sorted(v)
    return {"n": len(v)} if not v else {"n": len(v), "median_min": round(statistics.median(v) / 60, 2), "q25_min": round(v[len(v) // 4] / 60, 2), "q75_min": round(v[3 * len(v) // 4] / 60, 2),
            "within_min": {str(k): sum(x <= 60 * k for x in v) for k in (1, 2, 5, 10, 15, 30, 60, 180)}}

def words(cancelled):
    c = collections.Counter(k for _, _, _, k in cancelled)
    return {"n": len(cancelled), "taken_back": c["taken back"], "another": c["another"], "nothing": c["nothing"]}

def analyse(rows):
    phones = [m for m in rows if m.phones]
    warn = [m for m in phones if not (m.test or m.persons or m.error or m.over)]
    cancels = [m for m in rows if m.type == "Cancel"]
    bycancel = collections.defaultdict(list)
    for c in cancels:
        for r in set(c.refs): bycancel[r].append(c)
    bycog = collections.defaultdict(list)
    for m in phones:
        if not m.test and not m.persons: bycog[m.cog].append(m)
    times = {k: [m.sent for m in v] for k, v in bycog.items()}
    def first_cancel(w):
        cs = [c for c in bycancel.get(w.ident, ()) if c.sent >= w.sent and (w.expires is None or c.sent < w.expires)]
        return min(cs, key=lambda c: (c.sent, c.ident)) if cs else None
    def after(w, until):
        l, t = bycog[w.cog], times.get(w.cog, [])
        return l[bisect.bisect_right(t, w.sent):bisect.bisect_right(t, until)] if t else []
    def kind(ms): return "taken back" if any(m.error or m.over for m in ms) else "another" if ms else "nothing"
    cancelled = []
    for w in warn:
        c = first_cancel(w)
        if c: cancelled.append((w, c, c.sent - w.sent, kind(after(w, c.sent + DAY))))
    # persons, apart
    pers = [m for m in phones if m.persons and not m.test]
    pc = [(m, first_cancel(m)) for m in pers]
    # messages that say error
    allphones = collections.defaultdict(list)
    for m in phones:
        if not m.persons: allphones[m.cog].append(m)
    err = [m for m in phones if m.error and not m.persons]
    delays, prev_cancelled, prev_test, unpaired = [], 0, 0, 0
    for m in err:
        p = [q for q in allphones[m.cog] if 0 < m.sent - q.sent <= DAY and not q.error]
        if not p: unpaired += 1; continue
        p = p[-1]; delays.append(m.sent - p.sent)
        prev_test += p.test
        prev_cancelled += any(c.sent >= p.sent for c in bycancel.get(p.ident, ()))
    # cancels that admit an error
    byid = {m.ident: m for m in rows if m.type != "Cancel"}
    admit, admit_after, resolved, own_words = [], collections.Counter(), 0, 0
    for c in cancels:
        ws = [byid[r] for r in c.refs if r in byid]
        resolved += bool(ws)
        if ws and c.desc and all(c.desc != w.desc for w in ws): own_words += 1
        if (c.test or c.persons): continue
        if ERROR.search(c.own + " " + c.phone) and ws and not any(ERROR.search(w.own + " " + w.phone) for w in ws):
            w = [w for w in ws if w.phones and not w.persons and not w.test]
            admit.append(c)
            if w: admit_after[kind(after(max(w, key=lambda x: x.sent), c.sent + DAY))] += 1
            else: admit_after["not to phones"] += 1
    over = [m for m in phones if m.over and not m.persons and not m.test]
    spans = {"2012-2019": (2012, 2019), "2020-2022": (2020, 2022), "2023-2026": (2023, 2026)}
    quick = [x for x in cancelled if x[2] <= 600]; slow = [x for x in cancelled if x[2] > 600]
    res = {
        "messages_actual": len(rows), "by_type": collections.Counter(m.type for m in rows), "to_phones": len(phones),
        "to_phones_test": sum(m.test for m in phones), "to_phones_persons": len(pers), "warnings": len(warn),
        "warnings_by_year": dict(sorted(collections.Counter(m.year for m in warn).items())),
        "warnings_by_code": dict(collections.Counter("/".join(sorted(m.codes)) or "none" for m in warn).most_common(25)),
        "offices": len({m.cog for m in warn}),
        "cancelled": len(cancelled), "cancelled_share": round(len(cancelled) / len(warn), 4) if warn else None,
        "cancel_delay": quant([x[2] for x in cancelled]), "after_cancel": words(cancelled),
        "after_quick_cancel": words(quick), "after_later_cancel": words(slow),
        "after_cancel_by_span": {k: words([x for x in cancelled if a <= x[0].year <= b]) for k, (a, b) in spans.items()},
        "cancelled_by_year": {y: words([x for x in cancelled if x[0].year == y]) for y in sorted({x[0].year for x in cancelled})},
        "persons": {"n": len(pers), "cancelled": sum(c is not None for _, c in pc)},
        "cancels": {"n": len(cancels), "names_a_known_message": resolved, "own_description": own_words, "admit_error": len(admit), "after_admission": admit_after},
        "say_error": {"n": len(err), "by_year": dict(sorted(collections.Counter(m.year for m in err).items())), "unpaired": unpaired, "delay": quant(delays), "previous_was_test": prev_test, "previous_cancelled": prev_cancelled},
        "say_over": len(over)}
    return res, dict(phones=phones, warn=warn, cancels=cancels, cancelled=cancelled, err=err, over=over, admit=admit, bycancel=bycancel, after=after, byid=byid)

def verdicts(r):
    c, q, l, s, e = r["after_cancel"], r["after_quick_cancel"], r["after_later_cancel"], r["after_cancel_by_span"], r["say_error"]
    sh = lambda w: w["nothing"] / w["n"] if w["n"] else float("nan")
    paired = e["n"] - e["unpaired"]
    a = r["cancels"]["after_admission"]; ap = sum(v for k, v in a.items() if k != "not to phones")
    return {"P1": r["warnings"] > 10000, "P2": r["cancelled_share"] > .2, "P3": q["n"] / c["n"] > .25, "P4": sh(c) > .5, "P5": sh(q) < sh(l), "P6": 100 <= e["n"] <= 1000,
            "P7": 15 <= e["delay"]["median_min"] <= 60, "P8": e["previous_cancelled"] / paired > .5, "P9": r["cancels"]["admit_error"] >= 50 and a.get("nothing", 0) / max(ap, 1) > 1 / 3,
            "P10": r["say_over"] >= 5 * e["n"], "P11": sh(s["2023-2026"]) < sh(s["2012-2019"])}

if __name__ == "__main__":
    rows, status = load(sys.argv[1])
    res, _ = analyse(rows)
    res["status"] = status
    try: res["predictions"] = verdicts(res)
    except (ZeroDivisionError, KeyError) as e: res["predictions"] = "not computable: %r" % e
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "session1.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))

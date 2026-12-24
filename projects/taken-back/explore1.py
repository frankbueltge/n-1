#!/usr/bin/env python3
"""Project 30, session 1: exploratory counts, made after the registered count was read. Nothing here was predicted.
Usage: explore1.py <folder of *.jsonl.gz>. Stdlib only; writes aggregates and bare minutes, no text, no office, no place."""
import os, re, sys, json, gzip, glob, collections, datetime, statistics
from count1 import load, analyse, DAY

HERE = os.path.dirname(os.path.abspath(__file__))
# What a warning asks for or tells, by its own words; the first rule that fits wins, phone text before the longer text.
KINDS = [(k, re.compile(r, re.I)) for k, r in [
    ("missing", r"\bmissing\b|\bsilver alert|\bendangered\b|\blast seen\b|\bdesaparecid|\babduct|\bkidnap|\bashanti\b|\bcustody\b|\b\d+ ?(?:yo|y/o|yoa)\b|\byears? old\b|\byear-old\b|\battempt(?:ing)? to locate\b"),
    ("water", r"\bboil|\bdo not (?:drink|use)\b|\bdrinking water\b|\btap water\b|\bwater (?:advisory|system|supply|service|pressure|outage|main|use)\b|\bhervir\b|\bconserve water\b"),
    ("leave", r"\bevac|\bleave (?:now|immediately|the area|this area|area|your)\b|\bgo now\b|\bget out\b|\bmove to higher\b|\bhigher ground\b|\bready,? set\b|\blevel [123]\b"),
    ("stay", r"\bshelter|\bstay (?:in|inside|indoors|home|at home|in place)\b|\bremain (?:in|inside|indoors)\b|\block(?:ed)? (?:your |all |the )?doors?\b|\bclose (?:your |all )?(?:windows|doors)\b|\block ?down\b|\bcurfew\b|\bstay-at-home\b|\btoque de queda\b|\bquedate|\bquédese"),
    ("quake", r"\bearthquake|\bshaking\b|\bterremoto"),
    ("emergency number", r"\b9-?1-?1 (?:telephone|phone|service|outage|system|is|center|lines?|calls?)\b|\b911\b.*\b(?:outage|down|not working|out of service)\b"),
    ("road", r"\broad|\bclos(?:ed|ure)|\blanes?\b|\bcrash|\baccident|\bcollision|\btraffic|\bI-?\d+\b|\bIH[- ]?\d+|\bhighway|\bhwy\b|\bUS[- ]?\d+|\bSH[- ]?\d+|\bbridge\b|\btunnel\b|\bdetour|\b511\b|\btravel")]]

def kind_of(m):
    for t in (m.phone, m.phone + " " + m.own):
        for k, r in KINDS:
            if r.search(t): return k
    return "other"

norm = lambda t: " ".join(re.sub(r"\W+", " ", t.lower()).split())
OVERISH = re.compile(r"\blift(?:ed|ing)\b|\ball[- ]clear\b|\bcancel|\brescind|\bno longer\b|\b(?:may|can|safe to|able to) (?:now )?return\b|\bend(?:ed)?\b|\bresolved\b|\blocated\b|\bfound\b|\breopen|\bexpired\b|\bover\b|\bcontained\b|\bin custody\b", re.I)

def tally(xs):
    c = collections.Counter(x[3] for x in xs)
    return {"n": len(xs), "nothing": c["nothing"], "another": c["another"], "taken_back": c["taken back"], "nothing_share": round(c["nothing"] / len(xs), 4) if xs else None}

def cancel_words(xs):
    """What the cancel itself carries, set against the warning it takes back."""
    c = collections.Counter()
    for w, k, *_ in xs:
        own, was = norm(k.own + " " + k.phone), norm(w.own + " " + w.phone)
        if not own: c["no words"] += 1
        elif norm(k.own) == norm(w.own) and (not k.phone or norm(k.phone) == norm(w.phone)) or own == was: c["repeats the warning"] += 1
        else: c["words of its own"] += 1; c["words of its own, saying it is over"] += bool(OVERISH.search(k.own + " " + k.phone))
    return {"n": len(xs), **c}

def main(folder):
    rows, _ = load(folder); res, g = analyse(rows)
    warn, cancelled, after = g["warn"], g["cancelled"], g["after"]
    kinds = {w.ident: kind_of(w) for w in warn}
    names = [k for k, _ in KINDS] + ["other"]
    out = {"note": "Exploratory. Made after session1.json was read; none of it was predicted."}
    out["by_kind"] = {k: {"warnings": sum(v == k for v in kinds.values()), **tally([x for x in cancelled if kinds[x[0].ident] == k])} for k in names}
    act = [x for x in cancelled if kinds[x[0].ident] in ("leave", "stay")]
    out["leave_or_stay"] = {"warnings": sum(v in ("leave", "stay") for v in kinds.values()), **tally(act)}
    out["without_missing_and_road"] = tally([x for x in cancelled if kinds[x[0].ident] not in ("missing", "road")])
    out["without_missing"] = tally([x for x in cancelled if kinds[x[0].ident] != "missing"])
    out["leave_or_stay_by_span"] = {f"{a}-{b}": tally([x for x in act if a <= x[0].year <= b]) for a, b in ((2012, 2019), (2020, 2022), (2023, 2026))}
    out["leave_or_stay_offices"] = {"cancelled": len({x[0].cog for x in act}), "nothing": len({x[0].cog for x in act if x[3] == "nothing"})}
    dl = sorted(x[2] / 60 for x in act); no = [x for x in act if x[3] == "nothing"]
    out["leave_or_stay_delay_median_min"] = round(statistics.median(dl), 1)
    out["left_to_run_when_cancelled_median_min"] = round(statistics.median((w.expires - c.sent) / 60 for w, c, *_ in no if w.expires), 1)
    out["cancel_words"] = {"all": cancel_words(cancelled), "leave_or_stay": cancel_words(act), "leave_or_stay_nothing_after": cancel_words(no)}
    # a longer wait, and any other office for the same county
    win = {}
    for h in (24, 72, 168):
        c = collections.Counter()
        for w, k, *_ in act:
            ms = after(w, k.sent + h * 3600)
            c["taken_back" if any(m.error or m.over for m in ms) else "another" if ms else "nothing"] += 1
        win[str(h)] = dict(c)
    out["leave_or_stay_by_hours_waited"] = win
    geo = {}
    for f in glob.glob(os.path.join(folder, "*.jsonl.gz")):
        for line in gzip.open(f, "rt", encoding="utf8"):
            r = json.loads(line)
            if r["msgType"] == "Cancel" or "CMAM" not in r["xml"]: continue
            x = r["xml"]
            geo[str(r["identifier"]).strip()] = (set(re.findall(r"valueName>SAME</(?:\w+:)?valueName>\s*<(?:\w+:)?value>\s*(\d{6})\s*<", x)),
                                                 {v.strip().upper() for v in re.findall(r"valueName>BLOCKCHANNEL</(?:\w+:)?valueName>\s*<(?:\w+:)?value>([^<]+)<", x, re.I)})
    place = collections.defaultdict(list)
    for m in g["phones"]:
        if not m.test and not m.persons:
            for z in geo.get(m.ident, ((), ()))[0]: place[z].append(m)
    def elsewhere(w, c): return {m.ident: m for z in geo.get(w.ident, ((), ()))[0] for m in place[z] if m.cog != w.cog and w.sent < m.sent <= c.sent + DAY}.values()
    for name, xs in (("all", [x for x in cancelled if x[3] == "nothing"]), ("leave_or_stay", no)):
        o = [list(elsewhere(w, c)) for w, c, *_ in xs]
        out["nothing_but_another_office_same_county_" + name] = {"n": len(xs), "any_message": sum(bool(v) for v in o), "takes_back": sum(any(m.error or m.over for m in v) for v in o)}
    # sensitivity of the class itself
    blocked = {w.ident for w in warn if set(geo.get(w.ident, ((), ()))[1]) & {"WEA", "CMAM"}}
    out["blockchannel_wea_or_cmam"] = {"warnings": len(blocked), "without_them": tally([x for x in cancelled if x[0].ident not in blocked])}
    last, rep = {}, 0
    for w in warn:
        k = (w.cog, norm(w.phone)); rep += k in last and w.sent - last[k] <= DAY; last[k] = w.sent
    out["repeats_of_the_same_words_within_a_day"] = rep
    # Hawaii, 13 January 2018: the one office named, because a federal report names it
    iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%H:%M:%S")
    a = datetime.datetime(2018, 1, 13, 18, tzinfo=datetime.timezone.utc).timestamp()
    out["hawaii_2018_01_13_utc"] = [{"at": iso(m.sent), "type": m.type, "codes": sorted(m.codes), "to_phones": m.phones, "words_in_message": len(norm(m.own + " " + m.phone).split())} for m in rows if a <= m.sent < a + 3600 and "BALLISTIC" in (m.phone + m.own).upper() or a <= m.sent < a + 3600 and any(r in g["byid"] and "BALLISTIC" in g["byid"][r].phone.upper() for r in m.refs)]
    # the figure: minutes from the warning to its cancel, minutes from the warning to its own end, what followed. No office, no place, no date.
    out["leave_or_stay_minutes"] = sorted([[kinds[w.ident][0], round(d / 60), round((w.expires - w.sent) / 60) if w.expires else None, {"nothing": 0, "another": 1, "taken back": 2}[k]] for w, c, d, k in act], key=lambda r: (r[3], r[1], r[2] or 0))
    json.dump(out, open(os.path.join(HERE, "explore1.json"), "w"), separators=(",", ":"))
    print(json.dumps({k: v for k, v in out.items() if k != "leave_or_stay_minutes"}, indent=1))

if __name__ == "__main__": main(sys.argv[1])

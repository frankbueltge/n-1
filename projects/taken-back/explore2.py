#!/usr/bin/env python3
"""Project 30, session 2: made after the registered count was read; nothing here was predicted. Usage: explore2.py <folder>
The registered list of words for "over" misses such sentences as "you may resume normal activities" and "the area is clear". WIDE adds them; both counts are published. Stdlib only; writes aggregates and bare minutes (explore2.json)."""
import sys, os, re, json, random, collections, statistics, count1, count2
from count2 import HORIZON, CUT, WAITING, waits
from explore1 import kind_of
HERE = os.path.dirname(os.path.abspath(__file__))
WIDE = re.compile(r"\bresum(?:e|ing) (?:your |all |their )?(?:normal|regular|daily|usual|using|activit)|\b(?:now|again) (?:considered |deemed )?safe\b|\b(?:is|are) (?:now )?(?:considered |deemed )?safe (?:to|for|again|now)\b|\bit is safe\b"
                  r"|\b(?:has|have|is|are|was|were|now) (?:now )?(?:been )?(?:now )?(?:concluded|terminated|discontinued|released|contained|restored|neutrali[sz]ed|stopped|removed|cleared|completed?|under control|secured?|apprehended|arrested|captured|detained|taken into custody)\b"
                  r"|\b(?:concluded|terminated|discontinued)\b|\b(?:reduced|lowered|decreased|dropped|reduction) (?:down )?(?:to|from|in)\b|\bcleared to\b|\bback to normal\b|\b(?:area|scene|situation|building|incident|all|everything) (?:is |has been |are )?(?:now )?(?:all )?(?:clear|safe|secured?|resolved)\b"
                  r"|\b(?:may|can|able to|begin|allowed to|welcome to) (?:now )?(?:begin )?(?:to )?(?:return(?:ing)?|re-?enter(?:ing)?|repopulat\w+|come out|go (?:back )?outside|leave your homes?|go back)\b|\brepopulation\b|\breturn(?:ing)? home\b|\bnormal activities\b"
                  r"|\bended\b|\bis over\b|\breanudar\b|\brestablecid|\bahora (?:es|son|est[aá]n?) (?:segur|a salvo)|\breducid[ao]\b|\bterminad[ao]\b|\bpueden? (?:regresar|volver|salir)\b", re.I)
NOTYET = re.compile(r"\b(?:do not|don['’]t|cannot|can ?not|can['’]t|may not|not to|never|avoid|no one|nobody|not (?:yet )?(?:been )?(?:allowed|able|safe|cleared|contained|clear)|if|unless)\b[^.;!\n]*", re.I)
ELSEWHERE = re.compile(r"https?://|\bwww\.|\b[\w-]+\.(?:com|org|gov|net|us|info|ly)\b|\b\d{3}[ .-]\d{3}[ .-]\d{4}\b|\bfacebook\b|\btwitter\b|\bnixle\b|\bzonehaven\b|\bgenasys\b|\b(?:monitor|check|visit|tune|follow|see|listen to|look for|go to)\b[^.;!\n]{0,60}\b(?:media|news|radio|website|web ?site|webpage|page|updates?|information|info|tv|channels?|sources?|map|online|email)\b", re.I)
UNTIL = re.compile(r"\b(?:until|till|hasta)\b", re.I)
def end_of(m):
    """How the order itself speaks of its end, the registered 'silent' opened up."""
    k = waits(m.phone)
    if k != "silent": return "waits" if k in WAITING else "time"
    return "until it is over" if UNTIL.search(m.phone) else "look elsewhere" if ELSEWHERE.search(m.phone) else "nothing about it"
HAZARD = [(k, re.compile(r, re.I)) for k, r in [
    ("curfew", r"\b(?:covid\S*|coronavirus|curfew|toque de queda|stay[- ]at[- ]home|stay home|quedat\w+|pandemic|social distanc\w+)\b"),
    ("gas", r"\b(?:gas|chemical|hazmat|hazardous|ammonia|chlorine|leak|quimic\w+|explosi\w+|bomb)\b"),
    ("fire", r"\b(?:fire|wildfire|smoke|incendio|brush|vegetation|burn)\b"),
    ("flood", r"\b(?:flood\w*|dam|river|creek|mud|debris|inundaci\w*|levee|surge|hurricane|tropical)\b"),
    ("weather", r"\b(?:tornado|thunderstorm|storm|lightning|hail|wind|snow|ice|blizzard|weather|tormenta)\b"),
    ("police", r"\b(?:police|sheriff|law enforcement|suspect|armed|gun|barricad\w*|swat|shooter|shooting|deputies|subject|policia\w*|sospechos\w*|officers?|PD|fugitive|escaped)\b")]]
RANK = ("waits", "until it is over", "time", "look elsewhere", "nothing about it")
def hazard(a): return next((k for k, r in HAZARD if r.search(a["orders"][0].phone)), "other")
def wide_over(m, keep):
    """A message that takes the warning back as wrong is a word that it is over, too."""
    return (m.error and not m.test) or keep(m) or bool(WIDE.search(NOTYET.sub(" ", CUT.sub(" ", m.phone))))
def main(folder):
    rows, _ = count1.load(folder); rows = [m for m in rows if m.sent < HORIZON]
    reg, g = count2.analyse(rows, HORIZON)
    keep = count2.says_over; count2.says_over = lambda m: wide_over(m, keep)
    wide, w = count2.analyse(rows, HORIZON); count2.says_over = keep
    return rows, reg, g, wide, w
def share(xs): n = sum(bool(a["over"]) for a in xs); return {"alarms": len(xs), "told": n, "told_share": round(n / len(xs), 4) if xs else None}
BLANK = re.compile(r"\[(?:insert|hazard|location|area|agency|date/time|municipality|event)[^\]]*\]|\((?:insert |hazard, |road area)[^)]*\)", re.I)
def blanks(g):
    """Orders that went to phones with the blanks of a form still open."""
    ms = [m for m in g["orders"] if BLANK.search(m.phone)]; ids = {m.ident for m in ms}; al = [a for a in g["alarms"] if any(m.ident in ids for m in a["orders"])]
    return {"orders": len(ms), "offices": len({m.cog for m in ms}), "that_wait": sum(waits(m.phone) in WAITING for m in ms), "alarms": share(al)}
def clauses(orders):
    """How many orders that wait share the sentence that says so, word for word, with orders of other offices."""
    by = collections.defaultdict(list)
    for m in orders:
        if waits(m.phone) in WAITING:
            for t in {" ".join(re.sub(r"\W+", " ", x.lower()).split()) for x in re.split(r"[.!\n]", m.phone) if waits(x) in WAITING}: by[t].append(m)
    shared = {t: v for t, v in by.items() if len({m.cog for m in v}) > 1}; top = max(shared.items(), key=lambda x: len({m.cog for m in x[1]}))
    return {"orders_that_wait": sum(waits(m.phone) in WAITING for m in orders), "with_a_sentence_another_office_also_used": len({m.ident for v in shared.values() for m in v}), "sentences": len(shared), "most_used": top[0], "orders": len(top[1]), "offices": len({m.cog for m in top[1]})}
QUARTERS = [q / 4 for q in range(97)]
def curve(xs): return [round(sum(a["over"] is not None and a["over"].sent - a["start"] <= h * 3600 for a in xs) / len(xs), 4) for h in QUARTERS]
def tables(g):
    """Everything about alarms, for one list of words."""
    al = g["alarms"]; wt = [a for a in al if a["wait"]]; nw = [a for a in al if not a["wait"]]; how = {k: [] for k in RANK}
    for a in al: how[min((end_of(m) for m in a["orders"]), key=RANK.index)].append(a)
    hz = {k: [a for a in al if hazard(a) == k] for k in [k for k, _ in HAZARD] + ["other"]}
    off = collections.defaultdict(lambda: ([], []))
    for a in al: off[a["cog"]][a["wait"]].append(bool(a["over"]))
    both = [(statistics.mean(x), statistics.mean(y)) for x, y in off.values() if x and y]; w = [y for _, y in off.values() if y]
    return {"alarms_by_how_they_speak": {k: share(v) for k, v in how.items()}, "by_hazard": {k: {"all": share(v), "waiting": share([a for a in v if a["wait"]]), "not_waiting": share([a for a in v if not a["wait"]])} for k, v in hz.items()},
            "by_year": {y: share([a for a in al if a["year"] == y]) for y in sorted({a["year"] for a in al})},
            "offices": {"n": len(off), "never_a_word": sum(not any(x + y) for x, y in off.values()), "told_people_to_wait": len(w), "of_these_never_a_word_after_it": sum(not any(y) for y in w), "always": sum(all(y) for y in w),
                        "with_both_kinds": len(both), "word_more_often_when_waiting": sum(y > x for x, y in both), "less_often": sum(y < x for x, y in both)},
            "curve_by_quarter_hour_to_24h": {"waiting": curve(wt), "not_waiting": curve(nw)}}
if __name__ == "__main__":
    rows, reg, g, wide, w = main(sys.argv[1])
    # the word was asked for, written, and sent to no phone: judged cancels (read2.py) that say it is over, under an order that waits, with no word that it is over to the phones within a day
    import read2
    ids = {m.ident for m in g["orders"]}
    written = [(x, c, k) for x, c, k, j in read2.judged(sys.argv[1], (reg, g)) if j[0] == "S" and x.ident in ids]
    crossing = [(x, c, k) for x, c, k in written if waits(x.phone) in WAITING]
    out = {"note": "Exploratory. Made after session2.json was read; none of it was predicted. In 'wide' and 'wide_list' a longer list of words for 'over' and corrections of a mistake count as the word; everything else goes by the registered list.",
           "wide": {k: wide[k] for k in ("orders", "say_over", "say_over_2012_06_to_2022_04", "alarms", "ends", "ends_24h", "ends_72h", "waiting", "not_waiting", "cancelled", "ran_out", "by_span", "first_order_to_word", "waiting_first_order_to_word")},
           "orders_speak_of_their_end": dict(collections.Counter(end_of(m) for m in g["orders"])), "same_clause": clauses(g["orders"]), "with_open_blanks": blanks(g), "registered_list": tables(g), "wide_list": tables(w),
           "written_into_a_cancel_of_an_order": {"n": len(written), **collections.Counter(k for *_, k in written)}, "of_these_the_order_said_wait": {"n": len(crossing), **collections.Counter(k for *_, k in crossing), "minutes_to_the_cancel": sorted(round((c.sent - x.sent) / 60) for x, c, k in crossing if k == "nothing")}}
    json.dump(out, open(os.path.join(HERE, "explore2.json"), "w"), indent=1); print(json.dumps(out, indent=1))

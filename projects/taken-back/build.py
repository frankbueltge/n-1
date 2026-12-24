#!/usr/bin/env python3
"""Builds the study page index.html from the results of all three sessions (session*.json, check*.json, explore*.json, reading*.json). Stdlib only."""
import json, os, html
H = os.path.dirname(os.path.abspath(__file__))
S, C, X, R, Q = (json.load(open(os.path.join(H, n + ".json"))) for n in ("session1", "check1", "explore1", "reading1", "reading1b"))
S2, C2, X2, R2 = (json.load(open(os.path.join(H, n + ".json"))) for n in ("session2", "check2", "explore2", "reading2"))
f = lambda n: "{:,}".format(n)
A, K, W = X["leave_or_stay"], X["by_kind"], X["cancel_words"]["leave_or_stay_nothing_after"]
span, lap = X["leave_or_stay_by_span"], S["after_cancel_by_span"]

def bar():
    parts = [("nothing", A["nothing"], "b0"), ("another message", A["another"], "b1"), ("&ldquo;it is over&rdquo;", A["taken_back"], "b2")]
    o = ['<svg class="ch" id="bar" viewBox="0 0 640 100" role="img" aria-label="Of %d orders to leave or to stay inside cancelled early: %d followed by nothing, %d by another message, %d by a word that it is over">' % (A["n"], A["nothing"], A["another"], A["taken_back"])]
    x = 0.0
    for name, n, cls in parts:
        w = 640 * n / A["n"]
        o.append('<rect class="%s" x="%.1f" y="8" width="%.1f" height="34"/><text class="lb" x="%.1f" y="64">%d</text><text class="ax" x="%.1f" y="88">%s</text>' % (cls, x, w - 2, x, n, x, name)); x += w
    return "\n".join(o + ["</svg>"])

def lines():
    rows = [r for r in X["leave_or_stay_minutes"] if r[3] == 0]
    assert len(rows) == A["nothing"] and max(r[2] for r in rows) <= 1440
    T, D, L, Wd = 34, 2.4, 2, 636
    x = lambda m: L + Wd * (m / 1440) ** .5
    hgt = T + D * len(rows) + 8
    o = ['<svg class="ch" id="orders" viewBox="0 0 640 %.0f" role="img" aria-label="%d lines, one per order: dark until the cancel, light until the order would have run out">' % (hgt, len(rows))]
    for m, t, a in ((0, "sent", "start"), (60, "1 hour", "middle"), (240, "4 hours", "middle"), (720, "12 hours", "middle"), (1440, "24 hours", "end")):
        o.append('<line class="g" x1="%.1f" x2="%.1f" y1="%d" y2="%.0f"/><text class="ax" x="%.1f" y="20" text-anchor="%s">%s</text>' % (x(m), x(m), T - 6, hgt, x(m), a, t))
    for i, (k, d, e, _) in enumerate(rows):
        y = T + D * i + 2
        o.append('<path class="off" d="M%.1f %.1fH%.1f"/><path class="on" d="M%d %.1fH%.1f"/>' % (x(d), y, x(e), L, y, max(x(d), L + 1)))
    return "\n".join(o + ["</svg>"])

real = R["real_corrections"]; mins = real["minutes_after_the_message_before"]
def strip():
    x = lambda m: 4 + 632 * m / 60
    near = [m for m in mins if m <= 60]; assert len(near) == len(mins) - 2 and real["median_min"] == 37.9 and mins[len(mins) // 2] == 37.9
    o = ['<svg class="ch" id="strip" viewBox="0 0 640 84" role="img" aria-label="Minutes from the message before to the correction, %d marks between 0 and 60 minutes; Hawaii at 38">' % len(near), '<line class="g" x1="4" x2="636" y1="44" y2="44"/>']
    o += ['<line class="tick%s" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/>' % (" h" if m == 37.9 else "", x(m), x(m), 8 if m == 37.9 else 22, 44) for m in near]
    o.append('<text class="ax" x="%.1f" y="17">Hawaii</text>' % (x(37.9) + 9))
    o += ['<text class="ax" x="%.1f" y="70" text-anchor="%s">%s</text>' % (x(m), a, t) for m, a, t in ((0, "start", "0"), (15, "middle", "15"), (30, "middle", "30"), (45, "middle", "45"), (60, "end", "60 minutes"))]
    return "\n".join(o + ["</svg>", '<p class="n">Two more came later, after %d and %d minutes.</p>' % tuple(round(m) for m in mins[-2:])])

names = [("leave", "Leave, or be ready to leave"), ("stay", "Stay inside, take shelter, curfew"), ("water", "Water: boil it, do not drink it"), ("road", "Roads and traffic"), ("missing", "A missing person, under an ordinary code"), ("emergency number", "The emergency number does not work"), ("other", "Everything else")]
K["other"] = {k: K["other"][k] + K["quake"][k] for k in ("warnings", "n", "nothing")}
ktab = "\n".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%d</td></tr>' % (t, f(K[k]["warnings"]), f(K[k]["n"]), f(K[k]["nothing"]), round(100 * K[k]["nothing"] / K[k]["n"])) for k, t in names)
assert sum(K[k]["warnings"] for k, _ in names) == S["warnings"] and sum(K[k]["nothing"] for k, _ in names) == S["after_cancel"]["nothing"]

c, q, l, e = S["after_cancel"], S["after_quick_cancel"], S["after_later_cancel"], S["say_error"]
pc = lambda a, b: "%.1f&nbsp;%%" % (100 * a / b)
ten = S["cancel_delay"]["within_min"]["10"]
found = {"P1": f(S["warnings"]), "P2": pc(S["cancelled"], S["warnings"]), "P3": pc(ten, S["cancelled"]), "P4": pc(c["nothing"], c["n"]), "P5": "%s against %s" % (pc(q["nothing"], q["n"]), pc(l["nothing"], l["n"])), "P6": str(e["n"]),
         "P7": "%.0f minutes" % e["delay"]["median_min"], "P8": "%d of %d" % (e["previous_cancelled"], e["n"] - e["unpaired"]), "P9": "one", "P10": "%s, %.0f times" % (f(S["say_over"]), S["say_over"] / e["n"]),
         "P11": "%s against %s" % (pc(lap["2023-2026"]["nothing"], lap["2023-2026"]["n"]), pc(lap["2012-2019"]["nothing"], lap["2012-2019"]["n"]))}
text = {"P1": "More than 10,000 warnings.", "P2": "More than a fifth were cancelled before they ran out.", "P3": "More than a quarter of the cancels came within ten minutes.", "P4": "After more than half there was nothing.",
        "P5": "After a cancel within ten minutes, nothing is less frequent than after a later one.", "P6": "Between 100 and 1,000 messages to phones have a word for error.", "P7": "Their median delay lies between 15 and 60 minutes.",
        "P8": "In more than half of them the message before was also cancelled.", "P9": "At least 50 cancels admit an error; after more than a third of those, nothing.", "P10": "Messages that say it is over are at least five times as many as those that say error.",
        "P11": "The share of nothing is lower in 2023&ndash;2026 than in 2012&ndash;2019."}
P = S["predictions"]
ptab = "\n".join('<tr><td>%s</td><td>%s</td><td class="%s">%s</td><td>%s</td></tr>' % (p, text[p], "held" if P[p] else "failed", "held" if P[p] else "failed", found[p]) for p in text)

# --- session 2
G, O2, WD = X2["registered_list"], S2["orders_by_class"], X2["wide"]
c100 = lambda a: round(100 * a["told_share"])
ways_ = [("nothing about it", "Nothing"), ("look elsewhere", "Where to look: a website, a station, a number"), ("time", "A time: &ldquo;until 6 p.m.&rdquo;, &ldquo;for the next hour&rdquo;"), ("waits", "<b>Wait for a word</b>: &ldquo;until further notice&rdquo;"), ("until it is over", "&ldquo;Until&rdquo; the danger is over, but not who will say so")]
ways = "\n".join("<tr><td>%s</td><td>%s</td><td>%d</td></tr>" % (t, f(X2["orders_speak_of_their_end"][k]), c100(G["alarms_by_how_they_speak"][k])) for k, t in ways_)
assert sum(X2["orders_speak_of_their_end"].values()) == S2["orders"] and X2["orders_speak_of_their_end"]["waits"] == sum(O2[k] for k in ("told", "notice", "comes")) and G["alarms_by_how_they_speak"]["waits"]["told"] == S2["waiting"]["told"]

def curve():
    cu = G["curve_by_quarter_hour_to_24h"]; x = lambda h: 34 + 470 * h / 24; y = lambda s: 236 - 340 * s
    o = ['<svg class="ch" id="curve" viewBox="0 0 640 270" role="img" aria-label="Share of alarms after which the word had come, by hours after the first order. Told to wait: %d of 100 after three hours, %d after a day. Not told to wait: %d and %d.">' % tuple(round(100 * cu[k][q]) for k in ("waiting", "not_waiting") for q in (12, 96))]
    o += ['<line class="g" x1="34" x2="504" y1="%.1f" y2="%.1f"/><text class="ax" x="26" y="%.1f" text-anchor="end">%d</text>' % (y(v / 100), y(v / 100), y(v / 100) + 5, v) for v in (0, 20, 40, 60)]
    o += ['<text class="ax" x="%.1f" y="260" text-anchor="%s">%s</text>' % (x(h), a, t) for h, a, t in ((0, "start", "0"), (3, "middle", "3"), (6, "middle", "6"), (12, "middle", "12"), (24, "end", "24 hours"))]
    for k, cls, t in (("not_waiting", " no", "not told to"), ("waiting", "", "told to wait")):
        d = "M%.1f %.1f" % (x(0), y(cu[k][0])) + "".join("H%.1fV%.1f" % (x(q / 4), y(s)) for q, s in enumerate(cu[k]) if q)
        o.append('<path class="curve%s" d="%s"/><text class="lb" x="512" y="%.1f">%d</text><text class="ax" x="512" y="%.1f">%s</text>' % (cls, d, y(cu[k][-1]) + 2, round(100 * cu[k][-1]), y(cu[k][-1]) + 22, t))
    return "\n".join(o + ["</svg>"])

hz_ = [("police", "Police operation"), ("gas", "Gas, chemicals, bombs"), ("weather", "Storm, ice, tornado"), ("fire", "Fire"), ("flood", "Flood, hurricane"), ("curfew", "Curfew, epidemic"), ("other", "Everything else")]
Z = G["by_hazard"]; assert sum(Z[k]["all"]["alarms"] for k, _ in hz_) == S2["alarms"] and all(Z[k]["waiting"]["told_share"] > Z[k]["not_waiting"]["told_share"] for k, _ in hz_)
def haz():
    x = lambda s: 250 + 370 * s / .8; hg = 38 * len(hz_) + 34
    o = ['<svg class="ch" id="haz" viewBox="0 0 640 %d" role="img" aria-label="Share of alarms after which the word came, by kind of danger, for alarms that told people to wait and those that did not. The numbers stand in the table below.">' % hg]
    o += ['<line class="g" x1="%.1f" x2="%.1f" y1="4" y2="%d"/><text class="ax" x="%.1f" y="%d" text-anchor="middle">%d</text>' % (x(v / 100), x(v / 100), hg - 28, x(v / 100), hg - 8, v) for v in (0, 20, 40, 60, 80)]
    for i, (k, t) in enumerate(hz_):
        y, a, b_ = 24 + 38 * i, Z[k]["not_waiting"]["told_share"], Z[k]["waiting"]["told_share"]
        o.append('<g><title>%s: %d of 100 told to wait, %d of 100 not told to</title><text class="ax" x="0" y="%d">%s</text><line class="link" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><circle class="dot no" cx="%.1f" cy="%d" r="5"/><circle class="dot" cx="%.1f" cy="%d" r="6"/></g>' % (t, round(100 * b_), round(100 * a), y + 5, t, x(a), x(b_), y, y, x(a), y, x(b_), y))
    return "\n".join(o + ["</svg>"])
haztab = "\n".join("<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td><td>%d</td></tr>" % (t, f(Z[k]["waiting"]["alarms"]), c100(Z[k]["waiting"]), f(Z[k]["not_waiting"]["alarms"]), c100(Z[k]["not_waiting"])) for k, t in hz_)

b2, sp, V, cr = S2["word_minus_cancel_min"], S2["by_span"], R2["say_it_is_over"], X2["of_these_the_order_said_wait"]
J = R2["judged"]; sayS = J["SR"] + J["SA"]; assert sayS == V["n"] and R2["read"] == sum(J.values())
hm = lambda m: "%d h %02d min" % divmod(round(m), 60)
P2 = dict(S2["predictions"], P11=sayS / R2["read"] > .5, P12=J["SA"] / sayS > .5)
text2 = {"P1": "The repaired rule finds at least 300 more orders than the 8,343 of session 1.", "P2": "At least a quarter of the orders wait for a word.", "P3": "Fewer than one in ten gives a time.", "P4": "In less than a third of the alarms the word came.", "P5": "More often where people had been told to wait.",
         "P6": "Even there, in less than half.", "P7": "More often after alarms that were cancelled than after those that ran out.", "P8": "Where it came, the median time from the first order lies between 2 and 12 hours.", "P9": "Where an alarm was cancelled and the word came, the two lie within 15 minutes of each other in more than half.",
         "P10": "More often in 2023&ndash;2026 than in 2012&ndash;2019.", "P11": "More than half of the cancels with words say that it is over.", "P12": "More than half of those speak to the people."}
pct = lambda s: "%.1f&nbsp;%%" % (100 * s)
nwait = X2["orders_speak_of_their_end"]["waits"]
found2 = {"P1": "%d more" % (S2["orders"] - 8343), "P2": pct(nwait / S2["orders"]), "P3": pct(O2["time"] / S2["orders"]), "P4": pct(S2["ends"]["told_share"]), "P5": "%s against %s" % (pct(S2["waiting"]["told_share"]), pct(S2["not_waiting"]["told_share"])), "P6": pct(S2["waiting"]["told_share"]),
          "P7": "%s against %s" % (pct(S2["cancelled"]["told_share"]), pct(S2["ran_out"]["told_share"])), "P8": hm(S2["first_order_to_word"]["median_min"]), "P9": "%d of %d" % (b2["within_15"], b2["n"]), "P10": "%s against %s" % (pct(sp["2023-2026"]["told_share"]), pct(sp["2012-2019"]["told_share"])),
          "P11": "%d of %d" % (sayS, R2["read"]), "P12": "%d of %d" % (J["SA"], sayS)}
ptab2 = "\n".join('<tr><td>%s</td><td>%s</td><td class="%s">%s</td><td>%s</td></tr>' % (p, text2[p], "held" if P2[p] else "failed", "held" if P2[p] else "failed", found2[p]) for p in text2)
mins2 = cr["minutes_to_the_cancel"]; assert mins2[-1] == 1043 and mins2[-2] == 163 and len(mins2) == cr["nothing"] == 12 and 37 in mins2
sg = S2["ends"]["told_share"], S2["waiting"]["told_share"], S2["not_waiting"]["told_share"]; r100 = lambda x: round(100 * x)
oW, wC, wO = R2["orders_that_wait_100"], R2["words_that_came_100"], R2["alarms_without_the_word_100_exploratory"]; of = G["offices"]
assert sum(P2.values()) == 7 and [p for p in P2 if not P2[p]] == ["P1", "P2", "P6", "P11", "P12"] and C2["equal"] == "13 of 13" and wO["V"] == 1 and X2["with_open_blanks"]["orders"] == 10 and .06 < nwait / S2["orders"] < .07
assert S2["say_over_2012_06_to_2022_04"] / 471 < .75 and .5 < X2["orders_speak_of_their_end"]["nothing about it"] / S2["orders"] + .005 < .52
two = dict(orders=f(S2["orders"]), ways=ways, nwait=nwait, rW=oW["W"], rM=oW["M"], rO=oW["N"] + oW["X"], blank="Ten", alarms=f(S2["alarms"]), offices2=S2["offices"], told=S2["ends"]["told"], tolds=r100(sg[0]), wt=S2["waiting"]["told"], wn=S2["waiting"]["n"], ws=r100(sg[1]), ns=r100(sg[2]), wnot=100 - r100(sg[1]),
           curve=curve(), wmed=hm(S2["waiting_first_order_to_word"]["median_min"]).replace(" h ", " hour ").replace(" min", " minutes"), haz=haz(), haztab=haztab, offboth=of["with_both_kinds"], offmore=of["word_more_often_when_waiting"], offless=of["less_often"], sut=471, s1=r100(sp["2012-2019"]["told_share"]), s3=r100(sp["2023-2026"]["told_share"]),
           cown=R2["cancels_with_words"], cpers=R2["left_out_for_a_person"], cread=R2["read"], cS=sayS, cC=J["C"], cN=J["N"], cphone=V["in_the_field_for_phones"], cnothing=V["after_that_the_phones_got"]["nothing"], canother=V["after_that_the_phones_got"]["another"], ctold=V["after_that_the_phones_got"]["told"],
           xall=cr["n"], xno="twelve", xnow="twelve", xmin=", ".join(map(str, mins2[:-2])) + " and %d" % mins2[-2], c26=V["by_year"]["2026"], c25=V["by_year"]["2025"], cold=sayS - V["by_year"]["2026"] - V["by_year"]["2025"], ptab2=ptab2, held2="Seven", check2=C2["equal"],
           vY=wC["Y"], vP=wC["P"], vN=wC["N"], vX=wO["X"], wtolds=c100(WD["ends"]), wws=c100(WD["waiting"]), wns=c100(WD["not_waiting"]), say=S2["say_over_2012_06_to_2022_04"], saywide=WD["say_over_2012_06_to_2022_04"])

# --- session 3, the work
S3, C3, PL = (json.load(open(os.path.join(H, n + ".json"))) for n in ("session3", "check3", "place3")); WORD = "none one two three four five six seven eight nine ten eleven twelve".split()
again = [t["next_at_this_place"] for t in PL["twelve"] if t["next_at_this_place"]]; assert len(PL["twelve"]) == len(S3["twelve"]) == 12 and not any(a["kind"] == "over" for a in again) and "over" not in S3["gap_twelve"]["kinds"] and all(S3["predictions"].values())
two.update(s3again=WORD[len(again)], s3lo=int(min(a["days"] for a in again)), s3hi=int(max(a["days"] for a in again)), s3stay=WORD[sum(a["kind"] == "stay" for a in again)], s3off=WORD[S3["offices_twelve"]], p3n="eleven", check3="%d of %d" % (C3["equal"], C3["of"]))

w = X["leave_or_stay_by_hours_waited"]; el = X["nothing_but_another_office_same_county_leave_or_stay"]
sh = [span[k]["nothing_share"] for k in ("2012-2019", "2020-2022", "2023-2026")]
# what the sentences of the page claim
assert round(100 * A["nothing_share"]) == 38 and sh == sorted(sh) and .5 <= c["nothing"] / c["n"] < .515 and .2 < S["cancelled_share"] < .225
assert K["road"]["nothing"] + K["missing"]["nothing"] > .7 * c["nothing"] and max(K, key=lambda k: K[k]["nothing"] / K[k]["n"] if K[k]["n"] > 10 else 0) == "missing"
assert R["error_all_129"]["F"] + R["error_all_129"]["X"] > 129 / 2 and S["cancels"]["admit_error"] == 1 and C["equal"] == "7 of 8" and C["figures"]["warnings"]["check1"] - S["warnings"] == 3
hw = X["hawaii_2018_01_13_utc"]; assert [h["at"][:5] for h in hw] == ["18:07", "18:12"] and hw[1]["words_in_message"] == 0
own = W["words of its own"]; assert own == Q["n"] and W["no words"] + W["repeats the warning"] + own == A["nothing"] and Q["sentences_by_year"] == {"2024": 1, "2025": 10, "2026": 25}
vals = dict(no=A["nothing"], act=A["n"], actall=f(A["warnings"]), messages=f(S["messages_actual"]), warnings=f(S["warnings"]), offices=f(S["offices"]), cancelled=f(S["cancelled"]), nothing=f(c["nothing"]), delay=round(S["cancel_delay"]["median_min"]),
            no72=w["72"]["nothing"], no168=w["168"]["nothing"], else_=el["any_message"], elsetb=el["takes_back"], offno=X["leave_or_stay_offices"]["nothing"], offact=X["leave_or_stay_offices"]["cancelled"], left=round(X["left_to_run_when_cancelled_median_min"]),
            empty=W["no words"], repeat=W["repeats the warning"], sent=Q["S"], err=e["n"], real=real["n"], realp=len(mins), held="eight held" if sum(P.values()) == 8 else "?",
            check=C["equal"].replace(" of ", " of "), bar=bar(), lines=lines(), strip=strip(), ktab=ktab, ptab=ptab, **two)
page = open(os.path.join(H, "template.html"), encoding="utf8").read()
for k, v in vals.items():
    assert "{" + k + "}" in page, k
    page = page.replace("{" + k + "}", str(v))
import re
assert not re.search(r"\{[a-z_0-9]+\}", page), re.findall(r"\{[a-z_0-9]+\}", page)
open(os.path.join(H, "index.html"), "w", encoding="utf8").write(page); print(len(page), "bytes")

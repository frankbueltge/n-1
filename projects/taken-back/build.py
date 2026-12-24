#!/usr/bin/env python3
"""Builds the study page index.html from session1.json, check1.json, explore1.json, reading1.json, reading1b.json. Stdlib only."""
import json, os, html
H = os.path.dirname(os.path.abspath(__file__))
S, C, X, R, Q = (json.load(open(os.path.join(H, n + ".json"))) for n in ("session1", "check1", "explore1", "reading1", "reading1b"))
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

w = X["leave_or_stay_by_hours_waited"]; el = X["nothing_but_another_office_same_county_leave_or_stay"]; ov = R["over_registered_100"]
sh = [span[k]["nothing_share"] for k in ("2012-2019", "2020-2022", "2023-2026")]
# what the sentences of the page claim
assert round(100 * A["nothing_share"]) == 38 and sh == sorted(sh) and .5 <= c["nothing"] / c["n"] < .515 and .2 < S["cancelled_share"] < .225
assert K["road"]["nothing"] + K["missing"]["nothing"] > .7 * c["nothing"] and max(K, key=lambda k: K[k]["nothing"] / K[k]["n"] if K[k]["n"] > 10 else 0) == "missing"
assert R["error_all_129"]["F"] + R["error_all_129"]["X"] > 129 / 2 and S["cancels"]["admit_error"] == 1 and C["equal"] == "7 of 8" and C["figures"]["warnings"]["check1"] - S["warnings"] == 3
hw = X["hawaii_2018_01_13_utc"]; assert [h["at"][:5] for h in hw] == ["18:07", "18:12"] and hw[1]["words_in_message"] == 0
own = W["words of its own"]; assert own == Q["n"] and W["no words"] + W["repeats the warning"] + own == A["nothing"] and Q["sentences_by_year"] == {"2024": 1, "2025": 10, "2026": 25}
vals = dict(no=A["nothing"], act=A["n"], actall=f(A["warnings"]), messages=f(S["messages_actual"]), warnings=f(S["warnings"]), offices=f(S["offices"]), cancelled=f(S["cancelled"]), nothing=f(c["nothing"]), delay=round(S["cancel_delay"]["median_min"]),
            no72=w["72"]["nothing"], no168=w["168"]["nothing"], else_=el["any_message"], elsetb=el["takes_back"], offno=X["leave_or_stay_offices"]["nothing"], offact=X["leave_or_stay_offices"]["cancelled"], left=round(X["left_to_run_when_cancelled_median_min"]),
            empty=W["no words"], repeat=W["repeats the warning"], own=own, sent=Q["S"], sentphone=Q["sentences_in_the_field_for_phones"], sent2526=35, two=Q["sentences_in_two_lengths"], ownall=X["cancel_words"]["all"]["words of its own"], err=e["n"], real=real["n"], realp=len(mins), held="Eight" if sum(P.values()) == 8 else "?",
            check=C["equal"].replace(" of ", " of "), overyes=ov["Y"] + ov["P"], overno=ov["N"], bar=bar(), lines=lines(), strip=strip(), ktab=ktab, ptab=ptab)
page = open(os.path.join(H, "template.html"), encoding="utf8").read()
for k, v in vals.items():
    assert "{" + k + "}" in page, k
    page = page.replace("{" + k + "}", str(v))
import re
assert not re.search(r"\{[a-z_0-9]+\}", page), re.findall(r"\{[a-z_0-9]+\}", page)
open(os.path.join(H, "index.html"), "w", encoding="utf8").write(page); print(len(page), "bytes")

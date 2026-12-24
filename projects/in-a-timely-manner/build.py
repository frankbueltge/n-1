#!/usr/bin/env python3
"""Builds the study page index.html from session1.json, check1.json, reading1.json, explore1.json and words1.json. Stdlib only."""
import json, os, html, random
H = os.path.dirname(os.path.abspath(__file__))
S, C, R, X, W = (json.load(open(os.path.join(H, n + ".json"))) for n in ("session1", "check1", "reading1", "explore1", "words1"))
f = lambda n: "{:,}".format(n)
T, L = X["told"], X["logged"]

# ---- a hundred doors: door k stands for the k-th hundredth of the waits, in order of length
def hundred(pairs):
    v = sorted(x for x, n in pairs for _ in range(n)); return [v[int((k + .5) * len(v) / 100)] for k in range(100)]
told, logged = hundred(T["values"]), hundred(L["logged_by_minute"] if "logged_by_minute" in L else X["logged_by_minute"])
place = list(range(100)); random.Random(31).shuffle(place)
told, logged = [int(told[i]) for i in place], [int(logged[i]) for i in place]
lit = lambda d, m: sum(x >= m for x in d)
assert abs(lit(told, 60) - T["ge60"]) < 1 and abs(lit(logged, 60) - L["ge60"]) < 1.01 and abs(lit(told, 30) - T["ge30"]) < 1.01
doors = "".join('<button type="button" class="d%s" tabindex="-1" aria-hidden="true"><i></i><b></b></button>' % (" on" if x >= 60 else "") for x in told)

# ---- what people say above the line, what the system wrote below it, minute by minute, each as a share of its own sum
def mirror():
    a = [0] * 126; b = [0] * 126
    for x, n in T["values"]:
        if x < 126: a[int(x)] += n
    for x, n in X["logged_by_minute"]:
        if x < 126: b[int(x)] += n
    base, sc = 236, 9.6; x = lambda m: 6 + 628 * m / 125
    o = ['<svg class="ch" id="mirror" viewBox="0 0 640 330" role="img" aria-label="Lengths of the waits, minute by minute. Above the line what people told: tall bars at 15, 20, 30, 45, 60, 90 and 120 minutes. Below it what the call logs recorded: an even hill that begins at 15 minutes and falls off after 30.">']
    for m in range(1, 126):
        h, g = 100 * a[m] / T["n"] * sc, 100 * b[m] / L["n"] * sc
        if h: o.append('<rect class="up" x="%.1f" y="%.1f" width="4" height="%.1f"/>' % (x(m) - 2, base - h, h))
        if g: o.append('<rect class="dn" x="%.1f" y="%.1f" width="4" height="%.1f"/>' % (x(m) - 2, base + 22, g))
    for m, t in ((15, "15"), (30, "30"), (45, "45"), (60, "60 minutes"), (90, "90"), (120, "120")): o.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (x(m), base + 17, t))
    o += ['<text class="lb" x="6" y="18">What people told</text>', '<text class="lb" x="6" y="322">What the call logs recorded</text>', "</svg>"]
    beyond = (sum(n for v, n in T["values"] if v >= 126), sum(n for v, n in X["logged_by_minute"] if v >= 126))
    return "\n".join(o), beyond
fig, beyond = mirror()

g = S["grades_told60"]; hour = S["told60_rows"]; none = sum(g.get(x, 0) for x in "ABCDEF"); harm = sum(g.get(x, 0) for x in "GHI"); jeo = sum(g.get(x, 0) for x in "JKL"); assert none + harm + jeo == hour
s60 = 100 * S["told"]["ge60"] / S["told"]["with_minutes"]; s15 = 100 * S["told"]["multiple_of_15"] / S["told"]["with_minutes"]; wt = S["told"]["want"]; b = S["both"]; q = R["sums"]
true = 150 - q["told"]["X"]; byword = q["told"]["R"]; pc = lambda x, d=1: "%.*f&nbsp;%%" % (d, x)
want = lambda k: round(100 * X["want_told"][k] / X["want_told_named"])
P = [("P1", "At least one report in ten mentions the button.", 0, pc(100 * S["call"] / S["rows"])), ("P2", "More reports say that the button was out of reach than tell of a wait.", 1, "%s against %s" % (f(S["reach"]), f(S["told_rows"]))),
     ("P3", "Between 5,000 and 20,000 distinct waits with a number.", 1, f(S["told"]["with_minutes"])), ("P4", "The middle wait is exactly 30 minutes.", 0, "%g minutes" % S["told"]["median"]), ("P5", "At least 40&nbsp;% are an hour or longer.", 0, pc(s60)),
     ("P6", "At least 80&nbsp;% are a multiple of 15 minutes.", 0, pc(s15)), ("P7", "The middle time a home says it should take is 10 minutes or less.", 1, "%g minutes" % S["expected"]["median"]),
     ("P8", "Where a report has both, the longest wait exceeds the longest time expected in nine of ten, and is four times as long in the middle case.", 1, "%s, %.1f times" % (pc(100 * b["longer"] / b["rows"]), b["median_ratio"])),
     ("P9", "The toilet or wet clothes are named near more than half of the waits that name anything, and more than any other want.", 1, pc(100 * wt["toilet"] / S["told"]["want_named"])),
     ("P10", "Between 1,500 and 6,000 reports say that a light was switched off without help.", 1, f(S["off"])), ("P11", "Of the reports with a wait of an hour or more at least 93&nbsp;% are graded &ldquo;no actual harm&rdquo;.", 1, pc(S["no_harm_pct"]["grades_told60"], 2)),
     ("P12", "Waits are more frequent in reports that follow a complaint.", 1, "%s against %s" % (pc(100 * S["told_complaint"]["1"] / S["rows_complaint"]["1"], 2), pc(100 * S["told_complaint"]["0"] / S["rows_complaint"]["0"], 2))),
     ("P13", "In the reading at least 80&nbsp;% of the true waits are told by residents or families.", 0, "%d of %d" % (byword, true))]
checks = [S["call"] / S["rows"] >= .1, S["reach"] > S["told_rows"], 5000 <= S["told"]["with_minutes"] <= 20000, S["told"]["median"] == 30, s60 >= 40, s15 >= 80, S["expected"]["median"] <= 10, b["longer"] / b["rows"] >= .9 and b["median_ratio"] >= 4,
          wt["toilet"] / S["told"]["want_named"] > .5 and wt["toilet"] == max(wt.values()), 1500 <= S["off"] <= 6000, S["no_harm_pct"]["grades_told60"] >= 93, S["told_complaint"]["1"] / S["rows_complaint"]["1"] > S["told_complaint"]["0"] / S["rows_complaint"]["0"], byword / true >= .8]
assert [bool(p[2]) for p in P] == checks, checks
ptab = "\n".join('<tr><td>%s</td><td>%s</td><td class="%s">%s</td><td>%s</td></tr>' % (p, t, "held" if h else "failed", "held" if h else "failed", r) for p, t, h, r in P)
pair = X["both_in_one_report"]; said = X["said_with_the_button"]; assert X["tags_told"][0][0] == "725"
Y = X["rows_by_year"]; assert sum(Y.values()) == S["rows"]; since = next(y for y in sorted(Y, reverse=True) if round(10 * sum(n for z, n in Y.items() if z >= y) / S["rows"]) == 9)
v = dict(first=min(Y), since=since, doors=doors, told=json.dumps(told), logged=json.dumps(logged), at60=lit(told, 60), at10=lit(told, 10), at30=lit(told, 30), at120=lit(told, 120), mirror=fig, beyond=beyond[0], beyondlog=beyond[1], ntold=f(T["n"]), nlogged=f(L["n"]), nseen=f(X["seen"]["n"]),
         rows=f(S["rows"]), homes=f(S["homes"]), visits=f(S["visits"]), call=f(S["call"]), toldhomes=f(T["homes"]), sixth={5: "five", 6: "six", 7: "seven"}[round(S["homes"] / T["homes"])], median="%g" % T["median"], medlog="%g" % L["median"], m15=round(T["multiple_of_15"]), m15log=round(L["multiple_of_15"]), regn=f(S["told"]["with_minutes"]), regmed="%g" % S["told"]["median"], reg60=round(s60),
         pairs=f(pair["distinct"]), pairlong=f(pair["log_at_least_as_long"]), pairpct=round(100 * pair["log_at_least_as_long"] / pair["distinct"]), off=f(S["off"]), offY=q["off"]["Y"], offN=q["off"]["N"], offU=q["off"]["U"], reach=f(S["reach"]), reachY=q["reach"]["Y"], toilet=want("toilet"), moved=want("moved"), pain=want("pain"), fell=want("fell"),
         water=want("water"), wantn=f(X["want_told_named"]), exp=f(S["expected"]["distinct"]), expmed="%g" % S["expected"]["median"], timely=f(said["timely"]), minutes=f(said["minutes expected"]), hour=f(hour), none=f(none), nonepct=round(100 * none / hour), harm=harm, jeo=jeo, allpct=round(S["no_harm_pct"]["grades"]), X=q["told"]["X"], true=true, byword=byword, bylog=q["told"]["L"],
         bystaff=q["told"]["S"], byseen=q["told"]["O"], missW=q["other"]["W"], missL=q["other"]["L"], cut=S["full_cells"], ptab=ptab, held="Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen".split()[sum(checks)], check="%d of %d" % (C["held"], C["of"]), second="%.2f" % C["second_source"]["a_to_f_pct"], freshP=R["fresh"]["told"]["sums"]["P"], freshL=R["fresh"]["told"]["sums"]["L"], freshX=R["fresh"]["told"]["sums"]["X"], logok=R["fresh"]["logged"]["sums"]["L"],
         **{"q_" + k: html.escape(w["sentence"], quote=False) for k, w in W.items()})
t = open(os.path.join(H, "template.html"), encoding="utf-8").read()
for k, x in v.items():
    assert "{" + k + "}" in t, k
    t = t.replace("{" + k + "}", str(x))
import re
assert not re.findall(r"\{[a-zA-Z_0-9]+\}", t), re.findall(r"\{[a-zA-Z_0-9]+\}", t)
open(os.path.join(H, "index.html"), "w", encoding="utf-8").write(t); print("ok", len(t), {k: v[k] for k in ("at10", "at30", "at60", "at120", "median", "medlog", "nonepct", "toilet", "sixth", "beyond", "beyondlog", "m15", "m15log", "pairs", "pairlong")})

#!/usr/bin/env python3
"""Builds the study page index.html from session1.json, explore1.json, explore1b.json and check1.json. Stdlib only."""
import json, os, html
H = os.path.dirname(os.path.abspath(__file__))
S, X, C, B = (json.load(open(os.path.join(H, n))) for n in ("session1.json", "explore1.json", "check1.json", "explore1b.json"))
f = lambda n: "{:,}".format(n) if isinstance(n, int) else html.escape(n)
num = lambda v: v if isinstance(v, int) else 0
pc = lambda a, b, d=1: "%.*f&nbsp;%%" % (d, 100.0 * a / b)
WORDS = ("White", "Black", "Asian", "Other", "Mixed")
N = 20

def twenty(c, own):
    """The officer's words beside one phrase, as twenty words (largest remainder), the person's own word first."""
    tot = sum(num(c.get(w)) for w in WORDS)
    q = {w: N * num(c.get(w)) / tot for w in WORDS}
    n = {w: int(q[w]) for w in WORDS}
    for w in sorted(WORDS, key=lambda w: n[w] - q[w])[:N - sum(n.values())]: n[w] += 1
    order = ([own] if own in WORDS else []) + sorted((w for w in WORDS if w != own), key=lambda w: -num(c.get(w)))
    return tot, [w for w in order for _ in range(n[w])]

def line(g, name, c):
    tot, ws = twenty(c, g)
    other = tot - num(c.get(g))
    spans = " ".join('<span class="%s">%s</span>' % ("same" if w == g else "diff", w) for w in ws)
    return ('<li class="ph"><p class="said"><b>%s</b> &ndash; %s</p><p class="wrote">%s</p>'
            '<p class="n">%s searches with an officer&rsquo;s word &middot; in %s it is not the word <i>%s</i></p></li>'
            % (g, html.escape(name), spans, f(tot), pc(other, tot), g))

def group(gs):
    return '<ol class="lines">%s</ol>' % "\n".join(line(*k.split(" | "), c) for k, c in X["phrases"].items() if k.split(" | ")[0] in gs)

def scatter():
    """One mark per force and year: share of searches with no word of the person's own, written White (x) against written Black (y)."""
    W, L, T, R, B, M = 640, 66, 14, 14, 64, 0.9
    side = W - L - R
    xs = lambda v: L + v / M * side
    ys = lambda v: T + side - v / M * side
    o = ['<svg class="ch" id="silence" viewBox="0 0 %d %d" role="img" aria-label="For each police force and year, the share of searches without the person\'s own word: written White against written Black. Nearly every mark lies above the diagonal.">' % (W, side + T + B)]
    for v in (0, .2, .4, .6, .8):
        o.append('<line class="g" x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f"/><text class="ax" x="%d" y="%.1f" text-anchor="end">%d %%</text>' % (xs(0), xs(M), ys(v), ys(v), L - 6, ys(v) + 4, round(v * 100)))
        o.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%d %%</text>' % (xs(v), T + side + 24, round(v * 100)))
    o.append('<line class="eq" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/><text class="ax" x="%.1f" y="%.1f">equally often</text>' % (xs(0), ys(0), xs(M), ys(M), xs(.62), ys(.55)))
    at = lambda p, n: 5 / n if isinstance(p, str) else p          # a cell under 10 is drawn at 5 and never given as a number (mask.py)
    say = lambda p, n: ("in fewer than 10 of %s" % f(n)) if isinstance(p, str) else "in %.1f %% of %s" % (100 * p, f(n))
    for force, y, nw, pw, nb, pb in sorted(X["force_years"], key=lambda p: p[0] == "metropolitan"):
        met = force == "metropolitan"
        nm = force.replace("-", " ").title().replace("Btp", "British Transport Police") if not met else "Metropolitan Police"
        o.append('<circle class="%s" cx="%.1f" cy="%.1f" r="%s"><title>%s, %d: without the person&#8217;s own word %s searches written Black, %s written White</title></circle>'
                 % ("met" if met else "pt", xs(at(pw, nw)), ys(at(pb, nb)), "5" if met else "3.6", html.escape(nm), y, say(pb, nb), say(pw, nw)))
    o.append('<text class="ax" x="%.1f" y="%d" text-anchor="end">own word missing, officer wrote White</text>' % (xs(M), T + side + 54))
    o.append('<text class="ax" x="%.1f" y="%.1f">own word missing, officer wrote Black</text></svg>' % (xs(0) + 6, ys(M) + 12))
    return "\n".join(o)

def forces():
    """Per force with 500 or more such rows: how often the officer wrote Black beside "mixed"."""
    F = X["mixed_black_share_by_force"]
    W, L, R = 640, 16, 16
    xs = lambda v: L + v / .8 * (W - L - R)
    o = ['<svg class="ch" id="forces" viewBox="0 0 %d 112" role="img" aria-label="Share of people who said mixed beside whom the officer wrote Black, one mark per police force, from 10 to 70 per cent">' % W, '<line class="g" x1="%d" x2="%d" y1="46" y2="46"/>' % (L, W - R)]
    for v in (0, .2, .4, .6, .8): o.append('<text class="ax" x="%.1f" y="74" text-anchor="middle">%d %%</text>' % (xs(v), round(100 * v)))
    for k, v in F.items(): o.append('<circle class="pt" cx="%.1f" cy="46" r="5"><title>%s: %.1f %%</title></circle>' % (xs(v), k.replace("-", " ").title().replace("Btp", "British Transport Police"), 100 * v))
    lo, hi = min(F, key=F.get), max(F, key=F.get)
    o.append('<text class="ax" x="%.1f" y="28" text-anchor="middle">%s</text><text class="ax" x="%.1f" y="28" text-anchor="end">%s</text>' % (xs(F[lo]), lo.title(), xs(F[hi]) + 8, hi.title()))
    o.append('<text class="ax" x="%d" y="104" text-anchor="end">of those who said mixed, written Black</text></svg>' % (W - R))
    return "\n".join(o), lo, hi

cor, own, like = X["corrected"], X["own_word_none"]["by_officer_word"], X["like_for_like_own_word_none"]
pairs, mx = cor["pairs"], S["matrix_own_by_officer"]["Mixed"]
mtot = sum(v for k, v in mx.items() if k != "none")
oa = lambda k: X["phrases"]["Mixed | " + k]
share = lambda c, w: 100.0 * c[w] / sum(num(c.get(k)) for k in WORDS)
fsvg, lo, hi = forces()
F = X["mixed_black_share_by_force"]
rep = X["repeats_counted_once"]
assert 2 * mx["Black"] < mtot and mtot // 2 + 1 - mx["Black"] == 2     # "two short of more than half"
assert 2 * rep["mixed_Black"] > rep["mixed_with_officer_word"]
assert lo == max(X["officer_mixed"]["by_force_100_or_more"], key=X["officer_mixed"]["by_force_100_or_more"].get)
assert like["Black"]["force_years"] == len(X["force_years"])
wbc, wa = oa("White and Black Caribbean"), oa("White and Asian")
preds = [
    ("P1", "More than 3,500,000 searches of a person.", "held", f(S["searches_of_a_person"])),
    ("P2", "In more than 15 % the person's own word is none.", "held", pc(S["own_none"], S["searches_of_a_person"])),
    ("P3", "That share is higher in 2025 than in 2015.", "held", "%s against %s" % tuple(pc(S["by_year"][y]["own_none"], S["by_year"][y]["persons"]) for y in ("2025", "2015"))),
    ("P4", "The officer's word stands in more than 90 % of rows that hold an own word.", "held", "%.1f&nbsp;%%" % (100 * S["officer_present_where_own_given"])),
    ("P5", "Where both lists share the words, the two differ in under 5 %.", "held", "%.2f&nbsp;%%; %.2f&nbsp;%% corrected" % (100 * S["D"], 100 * cor["D"])),
    ("P6", "People who say Black are written down as something else more often than people who say White.", "held", "%.1f&nbsp;%% against %.1f&nbsp;%%" % tuple(100 * S["written_as_something_else"][w] for w in ("Black", "White"))),
    ("P7", "Beside mixed, the officer writes Black in more than half.", "failed", "%s of %s: two short" % (f(mx["Black"]), f(mtot))),
    ("P8", "Beside White and Black Caribbean, Black stands at least three times as often as White.", "held", "%.1f times" % (wbc["Black"] / wbc["White"])),
    ("P9", "Beside White and Asian, Asian stands in more than half.", "held", "%.1f&nbsp;%%" % share(wa, "Asian")),
    ("P10", "The officer's word Black is more frequent where the own word is none.", "held", "%.1f&nbsp;%% against %.1f&nbsp;%%" % (100 * S["officer_black_share_where_own_none"], 100 * S["officer_black_share_where_own_given"])),
]
held = sum(p[2] == "held" for p in preds)
assert held == 9
G, NS, WY = B["never_differ"]["of_these_no_difference"], B["all"]["not_stated_only"], B["looked_at"]
assert [(g[0], g[1]) for g in G] == [("gloucestershire", str(y)) for y in range(2019, 2026)] and NS["force_years"] == len(X["force_years"])
assert WY["west-yorkshire 2024 written Black"]["blank"] < .01 and .7 < WY["west-yorkshire 2025 written Black"]["blank"] < .8 and .045 < WY["west-yorkshire 2025 written White"]["blank"] < .055
ptab = "\n".join('<tr><td>%s</td><td>%s</td><td class="%s">%s</td><td>%s</td></tr>' % (a, html.escape(b), c, c, d) for a, b, c, d in preds)
ctab = "\n".join("<tr><td>%s &ndash; %s</td>%s</tr>" % (*map(html.escape, k.split(" | ")), "".join("<td>%s</td>" % (f(c[w]) if w in c else "0") for w in WORDS + ("none",))) for k, c in X["phrases"].items())

page = open(os.path.join(H, "template.html"), encoding="utf-8").read()
vals = dict(
    persons=f(S["searches_of_a_person"]), files=f(S["files"]), forces=str(S["forces"]),
    same="%.0f" % (100 - 100 * cor["D"]), offpresent="%.0f" % (100 * S["officer_present_where_own_given"]),
    first=group(("White", "Black", "Asian", "Other")), mixed=group(("Mixed",)),
    law=f(pairs["Black"]["White"]), rev=f(pairs["White"]["Black"]),
    mtot=f(mtot), mB=f(mx["Black"]), mW=pc(mx["White"], mtot, 0), mA=pc(mx["Asian"], mtot, 0), mO=pc(mx["Other"], mtot, 0), mM=pc(mx["Mixed"], mtot, 0),
    rep=f(X["exact_duplicate_rows_within_a_file"]), repshare=pc(X["exact_duplicate_rows_within_a_file"], X["persons"]),
    offmixed=f(X["officer_mixed"]["total"]), offmixedforces=str(X["officer_mixed"]["forces_ever"]),
    forcesvg=fsvg, nforces=str(len(F)), lo=lo.title(), hi=hi.title(), lov="%.0f" % (100 * F[lo]), hiv="%.0f" % (100 * F[hi]),
    lomixed=f(X["officer_mixed"]["by_force_100_or_more"][lo]), none=f(S["own_none"]), noneshare=pc(S["own_none"], S["searches_of_a_person"], 0), both=f(own["none"]["without_own_word"]),
    nB="%.1f" % (100 * own["Black"]["share"]), nW="%.1f" % (100 * own["White"]["share"]), nA="%.1f" % (100 * own["Asian"]["share"]), nO="%.1f" % (100 * own["Other"]["share"]),
    fy=str(like["Black"]["force_years"]), fyhi=str(like["Black"]["higher_than_White"]), fylo=str(like["Black"]["lower"]), fyeq=str(like["Black"]["equal"]),
    obs="%.1f" % (100 * like["Black"]["share_without_own_word"]), exp="%.1f" % (100 * like["Black"]["share_if_as_often_as_White_in_same_force_and_year"]),
    afy=str(like["Asian"]["force_years"]), afyhi=str(like["Asian"]["higher_than_White"]),
    glos=f(sum(g[2] for g in G)), nshi=str(NS["higher_written_Black"]), nsgap="%.0f" % NS["median_gap_points"],
    scatter=scatter(), ptab=ptab, check=C["equal"], ctab=ctab,
    fy24=f(X["searches_by_financial_year"]["2023/24"]), dropped=f(S["own_phrases"]["Chinese or other ethnic group - Any other ethnic group (O9)"]))
for k, v in vals.items():
    assert "{%s}" % k in page, k
    page = page.replace("{%s}" % k, v)
import re
assert not re.search(r"\{[a-zA-Z0-9]+\}", re.sub(r"(?s)<style>.*?</style>", "", page)), re.findall(r"\{[a-zA-Z0-9]+\}", re.sub(r"(?s)<style>.*?</style>", "", page))
open(os.path.join(H, "index.html"), "w", encoding="utf-8").write(page)
print("ok", len(page), "held", held)

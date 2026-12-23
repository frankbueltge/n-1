#!/usr/bin/env python3
"""Builds the study page index.html from session1.json, explore1.json, explore1b.json, check1.json (session 1), session2.json, explore2.json,
check2.json and values2.json (session 2). Stdlib only."""
import json, os, html
H = os.path.dirname(os.path.abspath(__file__))
S, X, C, B = (json.load(open(os.path.join(H, n))) for n in ("session1.json", "explore1.json", "check1.json", "explore1b.json"))
S2, X2, C2, V2 = (json.load(open(os.path.join(H, n))) for n in ("session2.json", "explore2.json", "check2.json", "values2.json"))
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

L2, P2 = S2["same_force_year_gender_age"]["black"], S2["and_same_place"]["black"]
def steps():
    """Six questions, one line each, twelve points wide: above, the same phrase by the officer's word; below, both words the same."""
    rows = [("weapons", "Searched for a weapon", 10), ("theft", "Searched for stolen goods or tools for theft", 8), ("arrest", "Arrested", 11), ("drugs", "Searched for drugs", 57),
            ("nothing", "Nothing further done", 61), ("clothes", "More than outer clothing removed", 0)]
    W, L, RH, SP = 640, 14, 112, 12
    o = ['<svg class="ch" id="steps" viewBox="0 0 %d %d" role="img" aria-label="Of 100 searches of people who gave the same phrase, by the word the officer wrote. For a weapon: written White %.1f, written Black %.1f. For stolen goods: %.1f and %.1f. Arrested: %.1f and %.1f.">'
         % ((W, RH * len(rows)) + tuple(100 * L2[k]["rate"][g] for k in ("weapons", "theft", "arrest") for g in ("MW", "MX")))]
    for i, (k, name, lo) in enumerate(rows):
        r, n = L2[k]["rate"], L2[k]["searches"]; y = i * RH + 66
        xs = lambda v: L + (100 * v - lo) / SP * (W - 2 * L)
        assert all(lo + 1.6 < 100 * r[g] < lo + SP - 1.6 for g in r), (k, r)
        o.append('<text class="q" x="%d" y="%d">%s</text><line class="ln" x1="%d" x2="%d" y1="%d" y2="%d"/>' % (L, y - 40, name, L, W - L, y, y))
        for a, b_, cls, dy in (("MW", "MX", "lb b", -13), ("WW", "XX", "lb", 27)):
            lab = {a: "White", b_: "Black"}; left, right = sorted((a, b_), key=lambda g: r[g])
            if cls == "lb b": o.append('<line class="mb" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/>' % (xs(r[left]), xs(r[right]), y, y))
            for g, anchor, dx in ((left, "end", -1), (right, "start", 1)):
                x = xs(r[g]); who = "gave the phrase, written" if cls == "lb b" else "both words"
                tip = "<title>%s %s: %.1f of 100, %s searches</title>" % (who, lab[g], 100 * r[g], f(n[g]))
                o.append('<circle class="md" cx="%.1f" cy="%d" r="6">%s</circle>' % (x, y, tip) if cls == "lb b" else '<line class="pl" x1="%.1f" x2="%.1f" y1="%d" y2="%d">%s</line>' % (x, x, y - 4, y + 11, tip))
                o.append('<text class="%s" x="%.1f" y="%d" text-anchor="%s">%s %.1f</text>' % (cls, x + 3 * dx, y + dy, anchor, lab[g], 100 * r[g]))
    return "\n".join(o + ["</svg>"])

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
z = lambda q, D=L2: D[q]["z"]
pt = lambda v, d=1: ("%.*f" % (d, abs(100 * v)))
sg = lambda v: ("%+.1f" % (100 * v)).replace("-", "&minus;") if abs(v) >= .0005 else "0.0"
dif = [q for q in L2 if abs(z(q)) > 3]; assert dif == ["weapons", "theft", "arrest"]
car = {q: L2[q]["carried"] for q in ("drugs", "weapons", "theft", "section60") if "carried" in L2[q]}; assert set(car) == {"weapons", "theft"}
mwall = S2["groups"]["black"]["MW"]; used = L2["drugs"]["searches"]["MW"]
shrink = [q for q in dif if abs(P2[q]["gap"]) < abs(L2[q]["gap"])]
gz = lambda q: "%s points, %.1f standard errors" % (sg(L2[q]["gap"]), abs(z(q)))
h = lambda c: "held" if c else "failed"
preds2 = [
    ("P1", "More than 80 % of the searches written White find their like.", h(used / mwall > .8), pc(used, mwall)),
    ("P2", "Stolen goods: more often where the officer wrote White.", h(z("theft") < -3), gz("theft")),
    ("P3", "Weapons: more often where the officer wrote Black.", h(z("weapons") > 3), gz("weapons")),
    ("P4", "Section 60: more often where the officer wrote Black.", h(z("section60") > 3), gz("section60")),
    ("P5", "Drugs: more often where the officer wrote Black.", h(z("drugs") > 3), gz("drugs")),
    ("P6", "Nothing further done: under 3 points apart, either way.", h(abs(L2["nothing"]["gap"]) < .03), "%s points" % sg(L2["nothing"]["gap"])),
    ("P7", "Arrest: more often where the officer wrote Black.", h(z("arrest") > 3), gz("arrest")),
    ("P8", "More than outer clothing removed: more often where the officer wrote Black.", h(z("clothes") > 3), gz("clothes")),
    ("P9", "For most of the reasons, more than half of the distance goes with the officer's word.", h(sum(v > .5 for v in car.values()) > len(car) / 2), "stolen goods %.0f&nbsp;%%, weapons %.0f&nbsp;%%: one of two" % (100 * car["theft"], 100 * car["weapons"])),
    ("P10", "In the same place too, every difference keeps its direction, and more than half of them shrink.", h(all(P2[q]["gap"] * L2[q]["gap"] > 0 for q in dif) and len(shrink) > len(dif) / 2), "all three keep it; %d of 3 shrinks" % len(shrink)),
    ("P11", "White and Asian: stolen goods more often where the officer wrote White, there too.", h(S2["same_force_year_gender_age"]["asian"]["theft"]["gap"] < 0), "%s points" % sg(S2["same_force_year_gender_age"]["asian"]["theft"]["gap"])),
]
held2 = sum(p[2] == "held" for p in preds2); assert held2 == 5 and shrink == ["theft"]
assert abs(z("theft", P2)) < 3 < z("weapons", P2) and X2["by_year"]["weapons"] == {"above_0": 12, "below_0": 0, "of": 12}
nm, ap, rf, cf = X2["without_the_metropolitan_police"], X2["one_phrase_at_a_time"]["any"], X2["reason_first_share_written_Black"]["weapons (a), theft (b)"], X2["clothing_field"]
mcf = X2["metropolitan_clothing_field"]; assert mcf["files"][0] == "2015-04" and mcf["first_month_filled"] == "2024-02" and not mcf["empty_from_then_on"]
fill = {w: (X2["officers_word_held_still"][a]["clothes"]["rate"][i]) for w, a, i in (("Black", "written Black: says Black (a), says White and Black (b)", 0), ("White", "written White: says White and Black (a), says White (b)", 1))}
assert fill["Black"] > 2 * fill["White"] and L2["clothes"]["rate"]["XX"] > 2 * L2["clothes"]["rate"]["WW"]      # "most often yes"
assert max(L2["arrest"]["rate"][g] for g in ("XX", "WW")) < min(L2["arrest"]["rate"][g] for g in ("MX", "MW"))
G, NS, WY = B["never_differ"]["of_these_no_difference"], B["all"]["not_stated_only"], B["looked_at"]
assert [(g[0], g[1]) for g in G] == [("gloucestershire", str(y)) for y in range(2019, 2026)] and NS["force_years"] == len(X["force_years"])
assert WY["west-yorkshire 2024 written Black"]["blank"] < .01 and .7 < WY["west-yorkshire 2025 written Black"]["blank"] < .8 and .045 < WY["west-yorkshire 2025 written White"]["blank"] < .055
tab = lambda ps: "\n".join('<tr><td>%s</td><td>%s</td><td class="%s">%s</td><td>%s</td></tr>' % (a, html.escape(b), c, c, d) for a, b, c, d in ps)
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
    scatter=scatter(), ptab=tab(preds), check=C["equal"], ctab=ctab,
    steps=steps(), ptab2=tab(preds2), held2={5: "Five"}[held2], check2=C2["equal"], mxn=f(L2["drugs"]["searches"]["MX"]), mwn=f(used), unmatched=f(mwall - used), mwall=f(mwall),
    s60b="%.1f" % (100 * L2["section60"]["rate"]["MX"]), s60w="%.1f" % (100 * L2["section60"]["rate"]["MW"]),
    wpole=pt(L2["weapons"]["poles"]), wgap=pt(L2["weapons"]["gap"]), tpole=pt(L2["theft"]["poles"]), tgap=pt(L2["theft"]["gap"]), nmw=pt(nm["weapons"]["gap"]), nmt=pt(nm["theft"]["gap"]),
    plw=pt(P2["weapons"]["gap"]), plt=pt(P2["theft"]["gap"]), anyn=f(sum(ap["weapons"]["searches"])), anyw=pt(ap["weapons"]["gap"]), anyt=pt(ap["theft"]["gap"]),
    rfw="%.0f" % (100 - 100 * rf["rate"][0]), rft="%.0f" % (100 - 100 * rf["rate"][1]), cempty=f(V2["counts_all_searches_of_a_person"]["clothes"][""]), metempty=f(mcf["searches_before_all_empty"]),
    ceB="%.0f" % (100 * cf["Black"]["empty"]), ceW="%.0f" % (100 * cf["White"]["empty"]), omA="%.0f" % (100 * X2["own_word_missing_by_outcome"]["arrest"]), omN="%.0f" % (100 * X2["own_word_missing_by_outcome"]["nothing"]),
    fy24=f(X["searches_by_financial_year"]["2023/24"]), dropped=f(S["own_phrases"]["Chinese or other ethnic group - Any other ethnic group (O9)"]))
for k, v in vals.items():
    assert "{%s}" % k in page, k
    page = page.replace("{%s}" % k, v)
import re
assert not re.search(r"\{[a-zA-Z0-9]+\}", re.sub(r"(?s)<style>.*?</style>", "", page)), re.findall(r"\{[a-zA-Z0-9]+\}", re.sub(r"(?s)<style>.*?</style>", "", page))
open(os.path.join(H, "index.html"), "w", encoding="utf-8").write(page)
print("ok", len(page), "held", held, held2)

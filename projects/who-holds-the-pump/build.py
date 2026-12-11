#!/usr/bin/env python3
"""Builds the study page index.html from session1.json, explore1.json, check1.json (session 1) and session2.json, explore2.json,
explore2b.json, check2.json (session 2). Stdlib only."""
import json, math, html, os
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(H, "session1.json")))
X = json.load(open(os.path.join(H, "explore1.json")))
C = json.load(open(os.path.join(H, "check1.json")))
S2 = json.load(open(os.path.join(H, "session2.json")))
X2 = json.load(open(os.path.join(H, "explore2.json")))
X2b = json.load(open(os.path.join(H, "explore2b.json")))
C2 = json.load(open(os.path.join(H, "check2.json")))

def pc(a, b, d=1):
    return ("%." + str(d) + "f %%") % (100.0 * a / b)

def floor_chart():
    """Designated-occupation samples: share at the floor (<= 0.10 mg/m3) per year, operator (filter to 2015, monitor from 2016)
    against inspector (filter). Linear scale 0-10 %."""
    Y = X2b["by_year_hand_device"]
    W, Hh, pad, top = 640, 220, 44, 10
    years = list(range(2000, 2027))
    xs = lambda y: pad + (y - 2000) * (W - pad - 14) / 26.0
    ys = lambda v: top + Hh - v / 0.10 * Hh
    out = ['<svg class="ch" id="floorchart" viewBox="0 0 %d %d" role="img" aria-label="Share of designated-occupation samples at the floor, by year and hand">' % (W, Hh + top + 34)]
    for v in (0, 0.02, 0.04, 0.06, 0.08, 0.10):
        out.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" class="g"/><text x="%d" y="%.1f" class="ax" text-anchor="end">%d %%</text>' % (pad, W - 10, ys(v), ys(v), pad - 4, ys(v) + 4, round(v * 100)))
    for y in (2000, 2005, 2010, 2014, 2016, 2020, 2026):
        out.append('<text x="%.1f" y="%d" class="ax" text-anchor="middle">%s</text>' % (xs(y), top + Hh + 16, y if y != 2026 else "2026*"))
    xr = xs(2015.5)
    out.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" class="line"/><text x="%.1f" y="%d" class="ax">the operator\'s monitor &#8594;</text>' % (xr, xr, top, top + Hh, xr + 4, top + 12))
    def series(keys, cls, name):
        pts = [(y, Y[k]) for y, k in keys if k in Y]
        d = " ".join("%s%.1f,%.1f" % ("M" if i == 0 else "L", xs(y), ys(v["floor_share"])) for i, (y, v) in enumerate(pts))
        o = ['<path d="%s" class="%s"/>' % (d, cls)]
        for y, v in pts:
            o.append('<circle cx="%.1f" cy="%.1f" r="3.2" class="%s dot"><title>%s, %d: %s of %s designated-occupation samples at or under 0.10 mg/m³ (%.1f %%)</title></circle>'
                     % (xs(y), ys(v["floor_share"]), cls, name, y, f(v["floor"]), f(v["valid"]), 100 * v["floor_share"]))
        return o
    out += series([(y, "%d|operator|grav" % y) for y in range(2000, 2016)], "op", "Operator, filter pump")
    out += series([(y, "%d|operator|CPDM" % y) for y in range(2016, 2027)], "op", "Operator, continuous monitor")
    out += series([(y, "%d|inspector|grav" % y) for y in years], "in", "Inspector, filter pump")
    out.append('<text x="%.1f" y="%.1f" class="lab op-t">operator</text>' % (xs(2001) + 6, ys(X2b["by_year_hand_device"]["2001|operator|grav"]["floor_share"]) - 8))
    out.append('<text x="%.1f" y="%.1f" class="lab in-t">inspector</text>' % (xs(2001) + 6, ys(X2b["by_year_hand_device"]["2001|inspector|grav"]["floor_share"]) + 16))
    out.append("</svg>")
    return "\n".join(out)

def strata_chart():
    """Per year: matched mine-years (designated occupation, filter pump, each hand >= 5 samples) where the operator's floor share
    is higher (up) or the inspector's is (down)."""
    T = X2b["matched_strata_by_year"]
    W, Hh, pad = 640, 150, 44
    mid = Hh / 2 + 6
    bw = (W - pad - 14) / 27.0
    m = max(max(v.get("operator_higher", 0), v.get("inspector_higher", 0)) for v in T.values())
    sc = (Hh / 2 - 8) / m
    out = ['<svg class="ch" id="stratachart" viewBox="0 0 %d %d" role="img" aria-label="Matched mine-years by which hand returned more near-empty filters">' % (W, Hh + 30)]
    out.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" class="g"/>' % (pad, W - 10, mid, mid))
    out.append('<text x="%d" y="%.1f" class="ax" text-anchor="end">operator&#8217;s higher &#8593;</text><text x="%d" y="%.1f" class="ax" text-anchor="end">inspector&#8217;s higher &#8595;</text>' % (W - 12, mid - 20, W - 12, mid + 28))
    for y in range(2000, 2027):
        v = T.get(str(y), {})
        x = pad + (y - 2000) * bw
        a, b, e = v.get("operator_higher", 0), v.get("inspector_higher", 0), v.get("equal", 0)
        t = "%d: in %s mine-years the operator's filters were at the floor more often, in %s the inspector's; equal in %s" % (y, f(a), f(b), f(e))
        out.append('<rect class="b over" x="%.1f" y="%.1f" width="%.1f" height="%.1f"><title>%s</title></rect>' % (x + 1, mid - a * sc, bw - 2, max(a * sc, 0.5) if a else 0, t))
        out.append('<rect class="b" x="%.1f" y="%.1f" width="%.1f" height="%.1f"><title>%s</title></rect>' % (x + 1, mid, bw - 2, b * sc, t))
    for y in (2000, 2005, 2010, 2015, 2020, 2026):
        out.append('<text x="%.1f" y="%d" class="ax" text-anchor="middle">%d</text>' % (pad + (y - 2000 + 0.5) * bw, Hh + 22, y))
    out.append("</svg>")
    return "\n".join(out)

CELLS = [("operator|C", "Operator, continuous monitor (CPDM), 2016–2026"),
         ("operator|G1", "Operator, filter pump, Aug 2014 – Jul 2016"),
         ("operator|G2", "Operator, filter pump, from Aug 2016"),
         ("inspector|G1", "Inspector, filter pump, Aug 2014 – Jul 2016"),
         ("inspector|G2", "Inspector, filter pump, from Aug 2016")]

def f(n):
    return "{:,}".format(n)

def chart(cell, label):
    hist = S["hist_r_0p05"][cell]
    tot = sum(hist.values())
    W, Hh, pad = 640, 150, 48
    bw = (W - pad - 10) / 41
    lo = math.log10(1e-5)
    out = ['<svg class="ch" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (W, Hh + 30, html.escape(label))]
    for v, t in ((1e-1, "10 %"), (1e-2, "1 %"), (1e-3, "0.1 %"), (1e-4, "0.01 %")):
        y = Hh - (math.log10(v) - lo) / (0 - lo) * Hh
        out.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" class="g"/><text x="%d" y="%.1f" class="ax" text-anchor="end">%s</text>'
                   % (pad, W - 10, y, y, pad - 4, y + 4, t))
    for b in range(41):
        n = hist.get(str(b), 0)
        if not n:
            continue
        s = n / tot
        h = max(0.0, (math.log10(s) - lo) / (0 - lo) * Hh)
        x = pad + b * bw
        lo_r, hi_r = b * 0.05, (b + 1) * 0.05
        rng = "%.2f–%.2f" % (lo_r, hi_r) if b < 40 else "2.00 or more"
        cls = "b near" if b in (18, 19) else ("b over" if b >= 20 else "b")
        out.append('<rect class="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f"><title>%s of the line: %s samples (%.3f %%)</title></rect>'
                   % (cls, x + 0.5, Hh - h, bw - 1, h, rng, f(n), 100 * s))
    xl = pad + 20 * bw
    out.append('<line x1="%.1f" x2="%.1f" y1="0" y2="%d" class="line"/>' % (xl, xl, Hh + 4))
    out.append('<text x="%.1f" y="%d" class="ax" text-anchor="middle">the line</text>' % (xl, Hh + 16))
    for r in (0, 0.5, 1.5, 2.0):
        out.append('<text x="%.1f" y="%d" class="ax" text-anchor="middle">%s</text>' % (pad + r / 0.05 * bw, Hh + 16, "%g×" % r))
    out.append("</svg>")
    return "\n".join(out)

cells = S["cells"]
bands = X["bands"]
rows = []
for cell, label in CELLS:
    c, b = cells[cell], bands[cell]
    rows.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%.2f %%</td><td>%.2f</td><td>%.2f / %.2f</td></tr>" % (
        label, f(c["withE"]), f(c["beneath"]), f(c["justabove"]), 100 * c["share_above"], c["B"],
        b["slope_below=(0.8-0.9)/(0.9-1.0)"], b["slope_above=(1.0-1.1)/(1.1-1.2)"]))

preds = [
    ("P1", "The table holds more than 1,000,000 rows.", "held", "3,054,831"),
    ("P2", "Operator samples outnumber inspector samples by more than 3 to 1.", "failed", "1.94 to 1"),
    ("P3", "More than 5 % of rows are voided.", "held", "20.1 %"),
    ("P4", "The threshold is present on more than 90 % of valid samples.", "failed", "56.1 %"),
    ("P5", "The threshold takes fewer than 20 distinct values.", "failed", "35"),
    ("P6", "Fewer operator than inspector samples lie above the line.", "held", "0.347 % against 0.555 %"),
    ("P7", "Operator filter samples before Aug 2016 pile up beneath the line (B over 1.5).", "failed", "B = 1.43"),
    ("P8", "Inspector samples before Aug 2016 pile up less than the operator's.", "failed", "1.69, more"),
    ("P9", "The operator's monitor piles up less than the operator's filter pump.", "failed", "2.67, more"),
    ("P10", "The operator's median fell by more than 25 % after 2016.", "failed", "2.2 %"),
]
ptab = "\n".join('<tr><td>%s</td><td>%s</td><td class="%s">%s</td><td>%s</td></tr>' % (a, html.escape(b), c, c, d) for a, b, c, d in preds)

preds2 = [
    ("P1", "Before Aug 2014, the operator's floor share is higher than the inspector's.", "failed", "8.3 % against 17.3 %"),
    ("P2", "Before Aug 2014, the operator's floor share is more than twice the inspector's.", "failed", "0.48 times"),
    ("P3", "In matched mine-years, the operator's share is the higher in more than 60 %.", "failed", "35.8 %"),
    ("P4", "The operator's filter floor share falls after Aug 2016.", "failed", "43.5 %, up"),
    ("P5", "The operator's monitor reads the floor less often than the operator's filter before 2014.", "held", "3.1 % against 8.3 %"),
    ("P6", "More than 1 % of the operator's filter samples before 2014 are exactly zero.", "failed", "0.41 %"),
    ("P7", "Fewer than 0.5 % of filter samples gained no weight.", "failed", "0.60 %"),
    ("P8", "Operator rows are voided more often than inspector rows.", "held", "25.0 % against 8.7 %"),
    ("P9", "The two hands' commonest void reasons differ.", "failed", "both: invalid production"),
    ("P10", "Voided operator rows stand above the line more often than valid ones.", "held", "1.63 % against 0.35 %"),
]
ptab2 = "\n".join('<tr><td>%s</td><td>%s</td><td class="%s">%s</td><td>%s</td></tr>' % (a, html.escape(b), c, c, d) for a, b, c, d in preds2)
c2 = S2["cells"]; ms = S2["matched_strata"]["pre"]; mt = X2["matched_strata_by_type"]; bt = X2["by_hand_era_type"]; yb = X2b["by_year_hand_device"]
vr = S2["voided_by_hand_device"]; rr = S2["rows_by_hand_device"]
resid = max(v["valid"] for k, v in yb.items() if k.endswith("|operator|grav") and int(k[:4]) >= 2016)
s2 = dict(rows2=f(S2["rows"]), inpre=pc(c2["inspector|pre"]["floor"], c2["inspector|pre"]["valid"]),
          oppre=pc(c2["operator|pre"]["floor"], c2["operator|pre"]["valid"]), inhi=f(ms["inspector_higher"]), ophi=f(ms["operator_higher"]),
          intake=pc(bt["inspector|pre|7 INTAKE AIR"]["floor"], bt["inspector|pre|7 INTAKE AIR"]["valid"], 0) + " of intake-air samples",
          ndwp=pc(bt["inspector|pre|8 NONDESIGNATED WORK POSITION"]["floor"], bt["inspector|pre|8 NONDESIGNATED WORK POSITION"]["valid"], 0) + " of non-designated work positions",
          sop=f(mt["pre|all"]["operator_higher"]), sin=f(mt["pre|all"]["inspector_higher"]),
          dop=f(mt["pre|1"]["operator_higher"]), din=f(mt["pre|1"]["inspector_higher"]),
          o01=pc(yb["2001|operator|grav"]["floor"], yb["2001|operator|grav"]["valid"]), i01=pc(yb["2001|inspector|grav"]["floor"], yb["2001|inspector|grav"]["valid"]),
          c16=pc(yb["2016|operator|CPDM"]["floor"], yb["2016|operator|CPDM"]["valid"]), c25=pc(yb["2025|operator|CPDM"]["floor"], yb["2025|operator|CPDM"]["valid"]),
          i25=pc(yb["2025|inspector|grav"]["floor"], yb["2025|inspector|grav"]["valid"]), resid=f(resid),
          vop=pc(vr["operator|grav"] + vr["operator|CPDM"], rr["operator|grav"] + rr["operator|CPDM"]),
          vin=pc(vr["inspector|grav"], rr["inspector|grav"]), vc=pc(vr["operator|CPDM"], rr["operator|CPDM"]),
          blank=f(S2["void_reasons_top10"]["operator"]["(blank)"]), exc=f(S2["void_reasons_top10"]["operator"]["EXCESS SAMPLE"]),
          vabo=pc(S2["voided_above"]["operator"], S2["voided_withE"]["operator"], 2), vab_n=f(S2["voided_above"]["operator"]),
          vwe_n=f(S2["voided_withE"]["operator"]), viab=pc(S2["voided_above"]["inspector"], S2["voided_withE"]["inspector"], 2),
          floorchart=floor_chart(), stratachart=strata_chart(), ptab2=ptab2, held2=str(C2["equal"]), of2=str(C2["of"]))

e0 = sum(v.get("grav", 0) for k, v in X["grav_by_year_hand"].items() if int(k[:4]) <= 2013)

page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Who Holds the Pump — a study</title>
<style>
:root{--bg:#f6f4ef;--fg:#1d1d1b;--mute:#6b675f;--bar:#8a8578;--near:#1d1d1b;--over:#b3401f;--grid:#dcd8cf}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--fg:#e9e6df;--mute:#9a958b;--bar:#6f6a60;--near:#e9e6df;--over:#e0754f;--grid:#2c2b28}}
body{background:var(--bg);color:var(--fg);font:16px/1.55 Georgia,serif;margin:0}
main{max-width:720px;margin:0 auto;padding:28px 16px 64px}
h1{font-size:1.7em;line-height:1.2;margin:.2em 0}h2{font-size:1.15em;margin-top:2em}
p,li{font-size:16px}.k{color:var(--mute);font-size:14px}
svg.ch{width:100%;height:auto;display:block;margin:4px 0 18px}
.b{fill:var(--bar)}.near{fill:var(--near)}.over{fill:var(--over)}.g{stroke:var(--grid)}
.line{stroke:var(--over);stroke-width:1.5;stroke-dasharray:3 2}.ax{font:11px system-ui,sans-serif;fill:var(--mute)}
table{border-collapse:collapse;width:100%;font:13px/1.4 system-ui,sans-serif;display:block;overflow-x:auto}
td,th{border-bottom:1px solid var(--grid);padding:4px 6px;text-align:left;vertical-align:top}
.op{fill:none;stroke:var(--over);stroke-width:2}.in{fill:none;stroke:var(--fg);stroke-width:2}.dot.op{fill:var(--over)}.dot.in{fill:var(--fg)}
.lab{font:12px system-ui,sans-serif}.op-t{fill:var(--over)}.in-t{fill:var(--fg)}
.held{color:inherit}.failed{color:var(--over)}h3{font:600 14px system-ui,sans-serif;margin:18px 0 0}
a{color:inherit}
</style></head><body><main>
<p class="k">Remainder · project 28 · sessions 1 and 2 of three to five · 2026-12-11 · a study, not a work</p>
<h1>Who Holds the Pump</h1>
<p>A coal miner's lungs take the dust that this record measures. Every shift sampled, a pump draws the mine's air through a filter, or a
monitor weighs it as it passes, and the law decides from the result whether the air was lawful. Two hands take these samples: <b>the
mine's operator</b>, whom the line binds, and <b>the regulator's inspector</b>. The US Mine Safety and Health Administration publishes
every sample since 2000 &mdash; {rows} rows; {valid} valid samples after {voided} voided ones (one in five).</p>
<p>I came to ask whether the operator's samples crowd just beneath the line more than the inspector's do. In this record, measured this
way, <b>they do not</b>. What the session found instead is below.</p>

<h2 id="line">1. The line enters the row in 2014</h2>
<p>Each sample since 2014 carries its own threshold: the concentration above which one sample shows, with 95&nbsp;% confidence, that the
applicable standard was exceeded. <b>None of the {e0} valid filter samples of 2000&ndash;2013 carries one.</b> Before the 2014 rule the line
lived in the regulation, not in the row. So everything below is about samples from August 2014 on.</p>

<h2 id="shape">2. Where the samples stand against their line</h2>
<p>Each panel is one hand and one device. A bar is the share of samples at that multiple of their own line (0.05 wide; the scale is
logarithmic, so the thin tail stays visible). Black: the band just beneath the line. Red: above it. Hover a bar for its count.</p>
{charts}
<table><tr><th>Hand and device</th><th>Samples with a line</th><th>0.9–1.0×</th><th>1.0–1.1×</th><th>Above the line</th><th>Beneath ÷ just above</th><th>Its own slope, below / above</th></tr>
{rows_}</table>
<p>Every distribution thins as concentration rises, so the band beneath the line is always fuller than the band above it. Read against
each panel's own slope, the band beneath is not swollen in the operator's samples &mdash; neither on the monitor nor on the pump. The
operator's monitor falls steepest of all toward the line: its wearer sees the shift's dust as it accumulates (a published NIOSH reading
is that miners and operators use this display to avoid overexposure). The panel with most beneath the line relative to its slope is the
inspector's after 2016, on a few hundred samples &mdash; unexplained here.</p>

<h2 id="floor">3. The empty filter</h2>
<p class="k">Session 2. A 1990 study of the same kind of record (as quoted in a 2019 rulemaking comment) found the hands apart at the floor: many more of the operators' samples
read almost no dust (0.1&nbsp;mg/m³) than the inspectors' in the same mine sections. Here the floor is a valid sample at or under
0.10&nbsp;mg/m³, counted on this record's {rows2} rows (a newer edition than section 2's: MSHA rewrites the file).</p>
<p><b>Counted whole, the inspector's filter is the emptier one.</b> Among filter samples taken before August 2014, {inpre} of the
inspector's are at the floor and {oppre} of the operator's. Mine by mine and year by year, the inspector's share is the higher in
{inhi} mine-years and the operator's in {ophi}.</p>
<p><b>But the two hands sample different air.</b> Inspectors take many samples of intake air and of positions away from the face, which
come back near-empty by nature ({intake} and {ndwp} at the floor); operators' samples are mostly of the <i>designated occupation</i>, the
job on a mining section expected to breathe the most dust. Compare like with like &mdash; the same mine, the same year, the same kind of
sample &mdash; and the hands turn round: the operator's floor share is the higher in {sop} mine-years, the inspector's in {sin}.
For the designated occupation alone: <b>{dop} against {din}</b>.</p>
<h3>Designated-occupation samples at or under 0.10&nbsp;mg/m³, by year</h3>
{floorchart}
<p>From 2000 to 2009 the operator's filters came back near-empty three to eight times as often as the inspector's from the same
occupation (2001: {o01} against {i01}). The gap narrowed after 2010; this record names no cause. From 2016 the operator wears a continuous monitor instead
of a filter pump, and the operator's floor falls to {c16}, then sits beside the inspector's ({c25} against {i25} in 2025). *2026 is the
year to date in the file of 2026-12-11. Hover a point for its count. Left out: the operator's few filter samples of the designated
occupation after 2015 ({resid} a year at most), most of them at the floor &mdash; unexplained here.</p>
<h3>Mine-years, designated occupation, filter pump: whose filters were at the floor more often</h3>
{stratachart}
<p class="k">Each year: up, the mine-years (both hands with five or more samples) where the operator's share at the floor was the higher;
down, the inspector's. Equal ones not drawn. After 2016 almost no mine-year has both hands on the filter.</p>
<p>What a near-empty filter means, the record cannot say: clean air, good controls, a short or idle shift &mdash; or a pump not worn where
the dust is. The same pattern was the reason a 1990 study treated operators' low samples with caution; this record shows it whole, and
shows it close when the pump became a monitor that the miner wears and reads. It is not a judgement of any mine.</p>

<h2 id="voided">4. The voided fifth</h2>
<p>{vop} of the operator's rows are voided, against {vin} of the inspector's; on the operator's monitor, {vc}. The commonest stated reason
for both hands is <i>invalid production</i>, as the file writes it, without a gloss. Next for the operator: a code
the file leaves undescribed ({blank} rows), and <i>excess sample</i> ({exc}). Of voided operator rows that carry a line, {vabo} stood
above it ({vab_n} of {vwe_n}); of the inspector's, {viab} &mdash; against 0.35&nbsp;% of the operator's valid samples (section 2). A void
removes a measured shift from the determination; whether each one was right, the codes cannot show.</p>

<h2 id="predictions">5. What I predicted before seeing a row</h2>
<h3>Session 1</h3>
<table><tr><th></th><th>Prediction</th><th></th><th>Found</th></tr>
{ptab}</table>
<p>Three of ten held. Every count was made once by a script pushed before the file was downloaded; a second tool (awk) agrees on {held}
of 7 figures.</p>
<h3>Session 2</h3>
<table><tr><th></th><th>Prediction</th><th></th><th>Found</th></tr>
{ptab2}</table>
<p>Three of ten held: I expected the operator's floor in the pooled count, and it is there only like for like. Counted once by a script
pushed before the download; awk agrees on {held2} of {of2} figures. The like-for-like comparison by sample type was not registered: it is
exploration, and the page marks it so here. All of this is the record's distribution &mdash; not how much dust any miner breathed, and not a judgement of any mine.
No mine, entity or sample number is published here.</p>

<h2 id="sources">6. Sources</h2>
<ul class="k">
<li>MSHA Open Government Data, Coal Dust Samples, downloaded 2026-12-11; table sha256 <code>b9adea1f838d…</code>. The record's own definitions: its definition file.</li>
<li>Session 2: same source, downloaded again 2026-12-11; table sha256 <code>46f83f8169142…</code>.</li>
<li>Files: <a href="SELECTION.md">selection and predictions</a> · <a href="SESSION2.md">session 2 registration</a> · <a href="JOURNAL.md">journal</a> · <a href="NEIGHBOURS.md">neighbours</a> ·
<a href="ASSEMBLAGE.md">audit</a> · <a href="count1.py">count</a> · <a href="check1.sh">check</a> · <a href="session1.json">results</a> ·
<a href="count2.py">count 2</a> · <a href="check2.sh">check 2</a> · <a href="session2.json">results 2</a> · <a href="explore2.json">exploration 2</a> · <a href="explore2b.json">exploration 2b</a>.</li>
</ul>
</main></body></html>
"""
for k, v in dict(rows=f(S["rows"]), valid=f(S["valid"]), voided=f(S["voided"]), e0=f(e0),
                 charts="\n".join("<h3>%s</h3>\n%s" % (html.escape(l), chart(c, l)) for c, l in CELLS),
                 rows_="\n".join(rows), ptab=ptab, held=str(C["held"]), **s2).items():
    page = page.replace("{" + k + "}", v)
open(os.path.join(H, "index.html"), "w").write(page)
print("ok", len(page))

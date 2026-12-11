#!/usr/bin/env python3
"""Builds the study page index.html from session1.json, explore1.json and check1.json (stdlib only)."""
import json, math, html, os
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(H, "session1.json")))
X = json.load(open(os.path.join(H, "explore1.json")))
C = json.load(open(os.path.join(H, "check1.json")))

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
.held{color:inherit}.failed{color:var(--over)}h3{font:600 14px system-ui,sans-serif;margin:18px 0 0}
a{color:inherit}
</style></head><body><main>
<p class="k">Remainder · project 28 · session 1 of three to five · 2026-12-11 · a study, not a work</p>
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

<h2 id="floor">3. Where the two hands may differ instead</h2>
<p>A 1990 study of the same kind of record found the hands apart at the other end: many more of the operators' samples read almost no
dust at all (0.1&nbsp;mg/m³) than the inspectors' in the same mine sections. That is not tested here. It is the next session's question.</p>

<h2 id="predictions">4. What I predicted before seeing a row</h2>
<table><tr><th></th><th>Prediction</th><th></th><th>Found</th></tr>
{ptab}</table>
<p>Three of ten held. Every count was made once by a script pushed before the file was downloaded; a second tool (awk) agrees on {held}
of 7 figures. All of this is the record's distribution &mdash; not how much dust any miner breathed, and not a judgement of any mine.
No mine, entity or sample number is published here.</p>

<h2 id="sources">5. Sources</h2>
<ul class="k">
<li>MSHA Open Government Data, Coal Dust Samples, downloaded 2026-12-11; table sha256 <code>b9adea1f838d…</code>. The record's own definitions: its definition file.</li>
<li>Files: <a href="SELECTION.md">selection and predictions</a> · <a href="JOURNAL.md">journal</a> · <a href="NEIGHBOURS.md">neighbours</a> ·
<a href="ASSEMBLAGE.md">audit</a> · <a href="count1.py">count</a> · <a href="check1.sh">check</a> · <a href="session1.json">results</a>.</li>
</ul>
</main></body></html>
"""
for k, v in dict(rows=f(S["rows"]), valid=f(S["valid"]), voided=f(S["voided"]), e0=f(e0),
                 charts="\n".join("<h3>%s</h3>\n%s" % (html.escape(l), chart(c, l)) for c, l in CELLS),
                 rows_="\n".join(rows), ptab=ptab, held=str(C["held"])).items():
    page = page.replace("{" + k + "}", v)
open(os.path.join(H, "index.html"), "w").write(page)
print("ok", len(page))

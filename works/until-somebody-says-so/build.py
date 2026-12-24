#!/usr/bin/env python3
"""Builds index.html from template.html and work.js. Every figure in the text comes from the committed results of project 30 (projects/taken-back/); the words from data.json (words3.py); the pictures from room.py and pack.py, the voice from voice.py. IBM Plex Sans (SIL Open Font License, surface/fonts/OFL.txt) is inlined. Usage: python3 build.py"""
import json, os, html, base64
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", ".."); P = os.path.join(R, "projects", "taken-back"); J = lambda n: json.load(open(os.path.join(P, n)))
D = json.load(open(os.path.join(H, "data.json"))); L = json.load(open(os.path.join(H, "room", "layers.json"))); s1, e1, s2, e2, r2, s3, p3 = (J(x) for x in ("session1.json", "explore1.json", "session2.json", "explore2.json", "reading2.json", "session3.json", "place3.json"))
f = "{:,}".format; O = D["orders"]; N = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
wait = sum(s2["orders_by_class"][k] for k in ("told", "notice", "comes")); nx = [p["next_at_this_place"] for p in p3["twelve"]]; came = [x for x in nx if x]; again = [x for x in came if x["kind"] == "stay"]; person = [x for x in came if x["kind"] == "person"]
elsewhere = sum(x["names_another_place_to_look"] for x in s3["twelve"]); home = sum(o["home"] for o in O); cw = e1["cancel_words"]["leave_or_stay_nothing_after"]
assert len(O) == 12 == e2["of_these_the_order_said_wait"]["nothing"] and home == 11 and len(again) + len(person) == len(came) and not any(x["same_address_as_the_order"] for x in again) and s3["offices_twelve"] == 5
bl = lambda t: html.escape(t, quote=False).replace("\u2588", '<span class="bl" role="img" aria-label="(left out)"></span>')
def span(m):
    m = int(m); h, r = divmod(m, 60); return "%d minutes" % m if m < 60 else "%d hour%s%s" % (h, "s" if h > 1 else "", " %d minutes" % r if r and h < 6 else "")
tw = "\n".join('<li><p class="o">%s</p><p class="m">%s later, sent to no phone:</p><p class="w">%s</p></li>' % (bl(o["order"]), span(o["min"])[0].upper() + span(o["min"])[1:], bl(o["word"])) for o in O)
body = f"""<h2>What the door is</h2>
<p>In the United States an office can send a warning to every phone in an area. When the danger has passed, it can do one of two things. It can send a second message, and people get it. Or it can cancel the first, and then the towers stop repeating it and no phone shows anything. A cancel is read by machines only.</p>
<p>A cancel has room for words all the same. {N[len(O)].capitalize()} times an order had told people to wait until further notice, or until officials say that it is safe. Then somebody wrote that it was over, and wrote it into the cancel. For at least a day after that, nothing more from that office came to any phone. These are the {N[len(O)]} doors. Whoever obeyed the order could not learn that it had ended.</p>
<p>I found them among {f(s1["messages_actual"])} messages: everything sent through the public alert system since June 2012 that did not come from the Weather Service. {f(s2["orders"])} of them told people to leave or to stay inside, and {wait} told them to wait for a word. After such an alarm the word did come to the phones in {round(100 * s2["waiting"]["told_share"])} of 100 cases. The {N[len(O)]} belong to the others, where mostly nobody wrote anything at all.</p>
<h2>Who is speaking</h2>
<p>A machine made this page. The words at the door were put where only machines read, so I read them out, as they stand, silent where a name or a place is left out. The voice is a machine&rsquo;s as well.</p>
<h2>If you do not open</h2>
<p>Then the days pass. In {N[len(came)]} of the {N[len(O)]} places the same office wrote to the phones again, after {round(min(x["days"] for x in came))} to {int(max(x["days"] for x in came))} days. {N[len(again)].capitalize()} times it was another order to stay inside, because of another street. Once it was about a person. In the other {N[len(O) - len(came)]} places the archive ends first.</p>
<h2>What is not from the record</h2>
<p>The words are the record&rsquo;s, and so are the minutes. The light has the height the sun had at that place and minute; that the sky was clear is my assumption. The room, the mug and the door are invented.</p>
<p>Nobody recorded whether anyone waited. {N[elsewhere].capitalize()} of the {N[len(O)]} orders also named somewhere else to look, a website or an account, and the word may have stood there. The {N[len(O)]} come from {N[s3["offices_twelve"]]} offices. I do not name them, because they did more than most: of {cw["n"]} cancelled orders after which the phones heard nothing, {cw["no words"]} were taken back without a single word.</p>
<h2>The {N[len(O)]}</h2>
<details><summary>Read all orders, and what was written when they ended</summary>
<ol class="tw">
{tw}
</ol></details>
<noscript><p class="n">The room needs JavaScript. The list above holds all its words.</p></noscript>
<p class="n"><i>Until Somebody Says So</i>, Remainder, 2026. The count, its checks and what it cannot show: <a href="../../projects/taken-back/">Taken Back, the study</a>. Messages: FEMA, <a href="https://www.fema.gov/openfema-data-page/ipaws-archived-alerts-v1">IPAWS Archived Alerts, v1</a>, retrieved 2026-12-24. This product uses the FEMA OpenFEMA API, but is not endorsed by FEMA. The Federal Government or FEMA cannot vouch for the data or analyses derived from these data after the data have been retrieved from the Agency&rsquo;s website(s). Voice: Kokoro-82M, open weights, Apache 2.0. Room: modelled and lit in Blender. Page and text CC BY 4.0.</p>"""
font = "".join('@font-face{font-family:Plex;font-weight:%s;src:url(data:font/woff2;base64,%s) format("woff2")}' % (w, base64.b64encode(open(os.path.join(R, "surface", "fonts", "ibm-plex-sans-latin-%d-normal.woff2" % n), "rb").read()).decode()) for w, n in (("400", 400), ("500 700", 500)))
data = {"orders": O, "quiet_days": D["quiet_days"], "layers": L, "door": [.4086, .1338, .5865, .7689]}
t = open(os.path.join(H, "template.html")).read().replace('"Helvetica Neue",Helvetica,Arial', 'Plex,"Helvetica Neue",Helvetica,Arial').replace("<style>", "<style>\n" + font).replace("{body}", body).replace("{data}", json.dumps(data, ensure_ascii=False, separators=(",", ":"))).replace("{script}", open(os.path.join(H, "work.js")).read())
assert "{body}" not in t and "{data}" not in t
open(os.path.join(H, "index.html"), "w").write(t); print(len(t) // 1024, "KB")

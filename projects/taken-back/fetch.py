#!/usr/bin/env python3
"""Fetches the public alert archive (OpenFEMA, IpawsArchivedAlerts) into a scratch folder, without the Weather Service's messages.
  fetch.py shape <scratch>            one day, prints field names and the sender column only; writes shape1.json
  fetch.py get <scratch> <sender ...> everything, without the senders named; writes <scratch>/<YYYY>.jsonl.gz and fetch_log.json
The documented field `references`, which says what a cancel takes back, is not in the table the API serves (it answers 400 when asked for it);
it stands only inside the original XML message. So the original is fetched and read here, and its fields are written in the shape count1.py expects.
Kept beside them: the XML itself without polygons, circles and signature, for the second tool. Stdlib only."""
import sys, os, re, json, gzip, time, hashlib, urllib.request, urllib.parse, collections, datetime
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

API = "https://www.fema.gov/api/open/v1/IpawsArchivedAlerts"
SEL = "id,identifier,sender,sent,status,msgType,cogId,originalMessage"
H = os.path.dirname(os.path.abspath(__file__))
TOP = 1000

def call(**q):
    url = API + "?" + urllib.parse.urlencode({"$" + k: v for k, v in q.items()}, quote_via=urllib.parse.quote)
    err = None
    for a in range(7):
        try:
            r = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
            with urllib.request.urlopen(r, timeout=300) as f:
                b = f.read()
                if f.headers.get("Content-Encoding") == "gzip": b = gzip.decompress(b)
            return json.loads(b)
        except Exception as e:
            err = e; time.sleep(3 * (a + 1))
    raise err

def paths(o, p="", out=None):
    out = collections.Counter() if out is None else out
    if isinstance(o, dict):
        for k, v in o.items(): paths(v, p + "." + k if p else k, out)
    elif isinstance(o, list):
        for v in o: paths(v, p + "[]", out)
    else: out[p + ":" + type(o).__name__] += 1
    return out

def shape(dst):
    d = call(filter="sent ge '2022-06-15T00:00:00.000Z' and sent lt '2022-06-16T00:00:00.000Z'", select=SEL, top=TOP, count="true", orderby="id")
    rows = [slim(r) for r in d["IpawsArchivedAlerts"]]
    for r in rows: r.pop("xml")
    out = {"day": "2022-06-15", "count": d["metadata"].get("count"), "rows": len(rows), "paths": dict(paths(rows)),
           "senders": collections.Counter(r["sender"] if "noaa.gov" in r["sender"] or "nws" in r["sender"].lower() else "(others: many are a person's work address, not written here)" for r in rows).most_common(12),
           "statuses": collections.Counter(r["status"] for r in rows), "types": collections.Counter(r["msgType"] for r in rows)}
    json.dump(out, open(os.path.join(H, "shape1.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))

def windows(days=5):
    """Five-day windows: over a whole month the archive's own server runs out of time (503)."""
    d, end = datetime.date(2012, 6, 1), datetime.datetime.now(datetime.timezone.utc).date() + datetime.timedelta(1)
    while d < end:
        e = min(d + datetime.timedelta(days), end); yield d.isoformat(), e.isoformat(); d = e

def slim(r):
    x = r.pop("originalMessage", None) or ""
    x = re.sub(r"(?s)<((?:\w+:)?(?:polygon|circle|derefUri))\b[^>]*>.*?</\1>", "", x)
    x = re.sub(r"(?s)<((?:\w+:)?Signature)\b.*?</\1>", "", x)
    r["xml"] = x
    loc = lambda e: e.tag.rsplit("}", 1)[-1]
    txt = lambda e: (e.text or "").strip()
    try: root = ET.fromstring(x.encode("utf8"))
    except ET.ParseError as e:
        r["xml_error"] = str(e)[:80]; r["references"], r["info"], r["note"] = "", [], ""
        return r
    if loc(root) != "alert": root = next((e for e in root.iter() if loc(e) == "alert"), root)
    top = {}
    for e in root:
        if loc(e) != "info": top.setdefault(loc(e), txt(e))
    r["references"], r["note"] = top.get("references", ""), top.get("note", "")
    r["info"] = []
    for i in (e for e in root if loc(e) == "info"):
        d = {"eventCode": [], "parameter": [], "area": []}
        for e in i:
            k = loc(e)
            if k in ("eventCode", "parameter"):
                v = {loc(c): txt(c) for c in e}
                d[k].append({"valueName": v.get("valueName", ""), "value": v.get("value", "")})
            elif k == "area":
                g = [{loc(c): txt(c) for c in e2} for e2 in e if loc(e2) == "geocode"]
                d["area"].append({"areaDesc": next((txt(c) for c in e if loc(c) == "areaDesc"), ""), "geocode": [q.get("value", "") for q in g]})
            elif k != "resource": d.setdefault(k, txt(e))
        r["info"].append(d)
    return r

def window(dst, a, b, senders):
    p = os.path.join(dst, "win", a + ".json.gz")
    if os.path.exists(p): return
    f = "sent ge '%sT00:00:00.000Z' and sent lt '%sT00:00:00.000Z'" % (a, b) + "".join(" and sender ne '%s'" % s for s in senders)
    ids, rows, skip, want = set(), [], 0, None
    while True:
        d = call(filter=f, select=SEL, top=TOP, skip=skip, count="true", **({"orderby": "id"} if skip else {}))
        got = d["IpawsArchivedAlerts"]
        if want is None:
            want = d["metadata"]["count"]
            if want > TOP: skip = 0; got = call(filter=f, select=SEL, top=TOP, skip=0, orderby="id")["IpawsArchivedAlerts"]
        for r in got:
            if r["id"] not in ids: ids.add(r["id"]); rows.append(slim(r))
        if len(got) < TOP: break
        skip += TOP
    with gzip.open(p + ".part", "wt", encoding="utf8") as g: json.dump({"from": a, "count_by_api": want, "rows": rows}, g, ensure_ascii=False)
    os.rename(p + ".part", p)
    if want != len(rows): print(a, "api says", want, "got", len(rows), flush=True)

def get(dst, senders):
    os.makedirs(os.path.join(dst, "win"), exist_ok=True)
    w = list(windows())
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda t: window(dst, *t, senders), w))
    by, want = collections.defaultdict(dict), collections.Counter()
    for a, _ in w:
        d = json.load(gzip.open(os.path.join(dst, "win", a + ".json.gz"), "rt", encoding="utf8"))
        want["all"] += d["count_by_api"]
        for r in d["rows"]: by[r["sent"][:4]][r["id"]] = r
    res = {}
    for y, rows in sorted(by.items()):
        rows = sorted(rows.values(), key=lambda r: (r["sent"], r["id"]))
        data = "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows).encode()
        with open(os.path.join(dst, y + ".jsonl.gz"), "wb") as g, gzip.GzipFile(fileobj=g, mode="wb", mtime=0) as z: z.write(data)
        res[y] = {"rows": len(rows), "xml_unreadable": sum("xml_error" in r for r in rows), "sha256": hashlib.sha256(data).hexdigest()}
    json.dump({"api": API, "fetched_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "without_senders": senders, "windows": len(w),
               "count_by_api": want["all"], "rows": sum(v["rows"] for v in res.values()), "years": res}, open(os.path.join(H, "fetch_log.json"), "w"), indent=1)
    print("done", want["all"], sum(v["rows"] for v in res.values()), flush=True)

if __name__ == "__main__":
    shape(sys.argv[2]) if sys.argv[1] == "shape" else get(sys.argv[2], sys.argv[3:])

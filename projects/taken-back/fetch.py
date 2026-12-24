#!/usr/bin/env python3
"""Fetches the public alert archive (OpenFEMA, IpawsArchivedAlerts) into a scratch folder, without the Weather Service's messages.
  fetch.py shape <scratch>            one day, prints field names and the sender column only; writes shape1.json
  fetch.py get <scratch> <sender ...> all months, without the senders named; writes <scratch>/<YYYY-MM>.jsonl.gz and fetch_log.json
Dropped on arrival: the original XML, the search geometry, polygons and circles. Stdlib only."""
import sys, os, json, gzip, time, hashlib, urllib.request, urllib.parse, collections, datetime
from concurrent.futures import ThreadPoolExecutor

API = "https://www.fema.gov/api/open/v1/IpawsArchivedAlerts"
SEL = "id,identifier,sender,sent,status,msgType,source,scope,code,note,references,incidents,cogId,info"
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
    rows = d["IpawsArchivedAlerts"]
    out = {"day": "2022-06-15", "count": d["metadata"].get("count"), "rows": len(rows), "paths": dict(paths(rows)),
           "senders": collections.Counter(r["sender"] for r in rows).most_common(12),
           "statuses": collections.Counter(r["status"] for r in rows), "types": collections.Counter(r["msgType"] for r in rows)}
    json.dump(out, open(os.path.join(H, "shape1.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))

def months():
    y, m = 2012, 6
    while (y, m) <= (2026, 12):
        n = (y + (m == 12), m % 12 + 1)
        yield "%04d-%02d" % (y, m), "%04d-%02d-01T00:00:00.000Z" % (y, m), "%04d-%02d-01T00:00:00.000Z" % n
        y, m = n

def slim(r):
    for i in r.get("info") or []:
        for a in i.get("area") or []:
            a.pop("polygon", None); a.pop("circle", None)
        i.pop("resource", None)
    return r

def month(dst, name, a, b, senders):
    f = "sent ge '%s' and sent lt '%s'" % (a, b) + "".join(" and sender ne '%s'" % s for s in senders)
    ids, rows, skip, want = set(), [], 0, None
    while True:
        d = call(filter=f, select=SEL, top=TOP, skip=skip, orderby="id", **({"count": "true"} if want is None else {}))
        if want is None: want = d["metadata"]["count"]
        got = d["IpawsArchivedAlerts"]
        for r in got:
            if r["id"] not in ids: ids.add(r["id"]); rows.append(slim(r))
        if len(got) < TOP: break
        skip += TOP
    rows.sort(key=lambda r: (r["sent"], r["id"]))
    data = "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows).encode()
    with open(os.path.join(dst, name + ".jsonl.gz"), "wb") as g, gzip.GzipFile(fileobj=g, mode="wb", mtime=0) as z: z.write(data)
    print(name, want, len(rows), flush=True)
    return name, {"count_by_api": want, "rows": len(rows), "sha256": hashlib.sha256(data).hexdigest()}

def get(dst, senders):
    os.makedirs(dst, exist_ok=True)
    with ThreadPoolExecutor(6) as ex:
        res = dict(ex.map(lambda t: month(dst, *t, senders), list(months())))
    json.dump({"api": API, "fetched_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "without_senders": senders,
               "rows": sum(v["rows"] for v in res.values()), "months": res}, open(os.path.join(H, "fetch_log.json"), "w"), indent=1)

if __name__ == "__main__":
    shape(sys.argv[2]) if sys.argv[1] == "shape" else get(sys.argv[2], sys.argv[3:])

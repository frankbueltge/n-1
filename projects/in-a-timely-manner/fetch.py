#!/usr/bin/env python3
"""Fetches the full texts of the nursing-home inspection reports (CMS, Full Statement of Deficiencies) into a scratch folder.
  fetch.py get   <scratch> [url]   downloads the archive, logs size and sha256 in fetch_log.json
  fetch.py shape <scratch>         names of the workbooks, their header rows and row counts; no text is printed; writes shape1.json
  fetch.py read  <scratch>         every row as one JSON line, <scratch>/rows/<n>.jsonl.gz, in the shape count1.py expects
The reader is written here from the format of the files (zip of zips of XML), stdlib only. Names and addresses of homes are not carried over;
a home is its certification number, kept in scratch only."""
import sys, os, re, io, json, gzip, zipfile, hashlib, urllib.request, collections, datetime
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

URL = "https://downloads.cms.gov/files/full-statement-of-deficiencies-november-2026.zip"
H = os.path.dirname(os.path.abspath(__file__))
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
WANT = {"home": r"^(facility_?id|provnum|provider|ccn|federal provider|cms cert)", "state": r"^(provider )?state$", "date": r"^(inspection|survey)_?\s?date|surveydate",
        "tag": r"(deficiency_?\s?tag|^tag|deficpref|_tag)", "grade": r"scope", "complaint": r"^complaint", "standard": r"^standard", "event": r"event", "text": r"(inspection_?\s?text|_text|narrative|^text)"}

def get(dst, url=URL):
    p = os.path.join(dst, "sod.zip"); h = hashlib.sha256(); n = 0
    with urllib.request.urlopen(url, timeout=600) as f, open(p, "wb") as o:
        head = dict(f.headers)
        while b := f.read(1 << 20): o.write(b); h.update(b); n += len(b)
    log = {"url": url, "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "bytes": n, "sha256": h.hexdigest(), "last_modified": head.get("Last-Modified") or head.get("last-modified")}
    json.dump(log, open(os.path.join(H, "fetch_log.json"), "w"), indent=1); print(log)

def books(dst):
    z = zipfile.ZipFile(os.path.join(dst, "sod.zip"))
    os.makedirs(os.path.join(dst, "books"), exist_ok=True)
    out = []
    for i in z.infolist():
        if i.filename.lower().endswith(".xlsx"):
            p = os.path.join(dst, "books", re.sub(r"\W+", "_", os.path.basename(i.filename)[:-5]) + ".xlsx")
            if not os.path.exists(p) or os.path.getsize(p) != i.file_size: open(p, "wb").write(z.read(i))
            out.append(p)
    return sorted(out), [i.filename for i in z.infolist()]

def col(ref):
    n = 0
    for c in ref:
        if c.isalpha(): n = n * 26 + ord(c.upper()) - 64
        else: break
    return n - 1

def rows(path):
    """(sheet name, list of cells) for every row of every sheet."""
    z = zipfile.ZipFile(path); names = z.namelist(); shared = []
    if "xl/sharedStrings.xml" in names:
        for _, e in ET.iterparse(z.open("xl/sharedStrings.xml")):
            if e.tag == NS + "si": shared.append("".join(t.text or "" for t in e.iter(NS + "t"))); e.clear()
    for s in sorted(n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)):
        for _, e in ET.iterparse(z.open(s)):
            if e.tag != NS + "row": continue
            r = []
            for c in e:
                k = col(c.get("r")) if c.get("r") else len(r)
                while len(r) <= k: r.append("")
                t = c.get("t"); v = c.find(NS + "v")
                if t == "inlineStr": r[k] = "".join(x.text or "" for x in c.iter(NS + "t"))
                elif v is not None and v.text is not None: r[k] = shared[int(v.text)] if t == "s" else v.text
            yield s, r
            e.clear()

def mapping(header):
    m = {}
    for k, pat in WANT.items():
        for i, h in enumerate(header):
            if re.search(pat, str(h).strip().lower()) and i not in m.values(): m[k] = i; break
    return m

def shape1(p):
    n = collections.Counter(); heads = {}
    for s, r in rows(p):
        if s not in heads: heads[s] = r
        else: n[s] += 1
    return os.path.basename(p), {s: {"header": heads[s], "rows": n[s], "mapping": mapping(heads[s])} for s in heads}

def shape(dst):
    b, all_ = books(dst)
    with ProcessPoolExecutor(3) as ex: out = {"files": all_, "books": dict(ex.map(shape1, b))}
    out["rows"] = sum(s["rows"] for v in out["books"].values() for s in v.values())
    json.dump(out, open(os.path.join(H, "shape1.json"), "w"), indent=1); print(json.dumps(out, indent=1))

def day(v):
    v = str(v).strip()
    if re.fullmatch(r"\d+(\.\d+)?", v): return (datetime.date(1899, 12, 30) + datetime.timedelta(int(float(v)))).isoformat()
    for f in ("%m/%d/%Y", "%Y-%m-%d"):
        try: return datetime.datetime.strptime(v[:10], f).date().isoformat()
        except ValueError: pass
    return v

def read1(a):
    p, q = a; head = {}; n = 0
    with gzip.open(q, "wt", compresslevel=3) as o:
        for s, r in rows(p):
            if s not in head: head[s] = mapping(r); continue
            m = head[s]
            if "text" not in m: continue
            d = {k: (r[i] if i < len(r) else "") for k, i in m.items()}
            d["date"] = day(d.get("date", "")); o.write(json.dumps(d) + "\n"); n += 1
    return n

def read(dst):
    b, _ = books(dst); os.makedirs(os.path.join(dst, "rows"), exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        n = list(ex.map(read1, [(p, os.path.join(dst, "rows", f"{i:02d}.jsonl.gz")) for i, p in enumerate(b)]))
    print(n, sum(n))

if __name__ == "__main__":
    {"get": get, "shape": shape, "read": read}[sys.argv[1]](*sys.argv[2:])

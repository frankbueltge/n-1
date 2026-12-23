#!/usr/bin/env python3
"""Fetches only the stop-and-search members of data.police.uk monthly archives, by HTTP range requests, into a scratch folder.
Usage: fetch.py <scratch folder>. Writes <scratch>/<force>/<YYYY-MM>.csv and fetch_log.json beside this script (one sha256 per file,
summarised per archive). Where two archives hold the same force and month, the newer archive's file is used. Stdlib only."""
import sys, os, io, re, json, hashlib, struct, zlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
import zipfile

ARCHIVES = ["2026-10", "2023-11", "2020-11", "2017-11"]      # newest first
BASE = "https://policeuk-data.s3.amazonaws.com/archive/%s.zip"  # where data.police.uk/data/archive/<month>.zip redirects
H = os.path.dirname(os.path.abspath(__file__))

def rng(url, a, b):
    for attempt in range(4):
        try:
            r = urllib.request.Request(url, headers={"Range": "bytes=%d-%d" % (a, b)})
            with urllib.request.urlopen(r, timeout=90) as f:
                assert f.status == 206
                d = f.read()
                assert len(d) == b - a + 1
                return d
        except Exception as e:
            err = e
    raise err

class Tail(io.RawIOBase):
    """A read-only file over a URL, enough for zipfile to read the central directory from the tail."""
    def __init__(self, url, size, tail=16_000_000):
        self.url, self.size, self.pos = url, size, 0
        self.start = max(0, size - tail)
        self.buf = rng(url, self.start, size - 1)
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, o, w=0):
        self.pos = o if w == 0 else (self.pos + o if w == 1 else self.size + o)
        return self.pos
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        a = self.pos
        d = self.buf[a - self.start:a - self.start + n] if a >= self.start else rng(self.url, a, a + n - 1)
        self.pos += len(d)
        return d

def member(url, zi):
    end = zi.header_offset + 30 + len(zi.filename) + 400 + zi.compress_size
    d = rng(url, zi.header_offset, end)
    assert d[:4] == b"PK\3\4"
    n, x = struct.unpack("<HH", d[26:30])
    body = d[30 + n + x:30 + n + x + zi.compress_size]
    out = zlib.decompress(body, -15) if zi.compress_type == 8 else body
    assert len(out) == zi.file_size and zlib.crc32(out) == zi.CRC
    return out

def main(dst):
    seen, log = set(), {}
    for arch in ARCHIVES:
        url = BASE % arch
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as f:
            size, mod = int(f.headers["Content-Length"]), f.headers["Last-Modified"]
        z = zipfile.ZipFile(Tail(url, size))
        ms = [zi for zi in z.infolist() if zi.filename.endswith("-stop-and-search.csv")]
        jobs = []
        for zi in ms:
            m = re.match(r".*?(\d{4}-\d{2})-(.+)-stop-and-search\.csv$", os.path.basename(zi.filename))
            key = (m.group(2), m.group(1))
            if key in seen: continue
            seen.add(key); jobs.append((key, zi))
        def one(j):
            (force, month), zi = j
            out = member(url, zi)
            os.makedirs(os.path.join(dst, force), exist_ok=True)
            with open(os.path.join(dst, force, month + ".csv"), "wb") as f: f.write(out)
            return "%s/%s %s" % (force, month, hashlib.sha256(out).hexdigest())
        with ThreadPoolExecutor(16) as ex:
            hs = sorted(ex.map(one, jobs))
        months = sorted({k[1] for k, _ in jobs})
        log[arch] = {"url": "https://data.police.uk/data/archive/%s.zip" % arch, "bytes": size, "last_modified": mod,
                     "members_in_archive": len(z.infolist()), "stop_and_search_files": len(ms), "files_used": len(jobs),
                     "months_used": [months[0], months[-1]] if months else None,
                     "sha256_of_sorted_file_hashes": hashlib.sha256("\n".join(hs).encode()).hexdigest()}
        print(arch, json.dumps(log[arch]), flush=True)
    json.dump(log, open(os.path.join(H, "fetch_log.json"), "w"), indent=1)

if __name__ == "__main__":
    main(sys.argv[1])

#!/usr/bin/env python3
"""Project 30, session 1, exploratory: what stands in the cancels that took back an order to leave or to stay inside, where the phones got nothing more and the cancel has words of its own.
Usage: read1b.py <folder> [write]. Prints the words to the terminal of the session that reads them; `write` keeps only the judgements (reading1b.json)."""
import os, sys, json, collections, statistics, count1
from explore1 import kind_of, norm
rows, _ = count1.load(sys.argv[1]); res, g = count1.analyse(rows)
def own_words(w, k):
    own, was = norm(k.own + " " + k.phone), norm(w.own + " " + w.phone)
    return own and not (norm(k.own) == norm(w.own) and (not k.phone or norm(k.phone) == norm(w.phone))) and own != was
xs = [(w, k, d) for w, k, d, a in g["cancelled"] if a == "nothing" and kind_of(w) in ("leave", "stay") and own_words(w, k)]
# S a sentence that says it is over, lifted or safe - C only the word cancel, cancellation or close, alone or before the old words - N neither
JUDGED = "CCCCCCCSCSCCSSSSSSSSSSSSCCCSSSSSSSSSSSNSNSSSSSCSSSSS"
assert len(xs) == len(JUDGED) == 52
if sys.argv[2:] != ["write"]:
    for n, (w, k, d) in enumerate(xs, 1): print(n, JUDGED[n - 1], "|", w.phone.replace("\n", "/")[:120], "\n     cancel, phone text:", k.phone.replace("\n", "/")[:300], "\n     cancel, other text:", k.own.replace("\n", "/")[:300])
else:
    s = [x for x, j in zip(xs, JUDGED) if j == "S"]
    out = {"note": "Exploratory, judged by one reader, the session itself. No text, office or place is kept here.", "letters": JUDGED, "n": len(xs), **collections.Counter(JUDGED), "sentences_in_the_field_for_phones": sum(bool(k.phone) for _, k, _ in s),
           "sentences_in_two_lengths": sum("\n" in k.phone for _, k, _ in s), "sentences_minutes_to_cancel_median": round(statistics.median(d / 60 for *_, d in s), 1), "sentences_offices": len({w.cog for w, *_ in s}), "sentences_by_year": dict(sorted(collections.Counter(w.year for w, *_ in s).items()))}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reading1b.json"), "w"), indent=1); print(json.dumps(out, indent=1))

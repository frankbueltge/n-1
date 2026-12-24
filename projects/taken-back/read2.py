#!/usr/bin/env python3
"""Project 30, session 2: the readings registered in SESSION2.md. Usage: read2.py <folder> cancels|waits|words [from [to]] prints the words to the terminal of the session that reads them; read2.py <folder> write keeps only the judgements (reading2.json).
What mentions a missing person or an age is sorted out before anything is printed; telephone numbers, addresses and names after a title are masked."""
import sys, os, re, json, random, collections, statistics, count1, count2
from count2 import HORIZON
HERE = os.path.dirname(os.path.abspath(__file__))
AGE = re.compile(r"\b\d{1,2}[- ]?(?:yo|y/o|yoa|yrs?|years?)\b|\bage[ds]? \d|\b(?:suspect|male|female|juvenile|wearing|license plate|lic(?:ense)? ?#|amber alert)\b", re.I)
def mask(t):
    t = re.sub(r"https?://\S+|\bwww\.\S+|\b[\w.+-]+@[\w.-]+|\b[\w-]+\.(?:com|org|gov|net|us)\S*", "<link>", t)
    t = re.sub(r"(?:\+?1[ .-]?)?\(?\b\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b", "<phone>", t)
    t = re.sub(r"\b(Mr|Mrs|Ms|Dr|Sheriff|Chief|Deputy|Sgt|Lt|Capt|Captain|Officer|Mayor)\.? (?:[A-Z][\w'-]+ ?){1,3}", r"\1 <name> ", t)
    return " ".join(t.split())
norm = lambda t: " ".join(re.sub(r"\W+", " ", t.lower()).split())
def words(c, w):
    """What the cancel says in its own words: the parts that the warning does not have word for word."""
    was = {norm(x) for x in (w.own + "\n" + w.phone).split("\n")}
    parts = [x.strip() for x in (c.phone + "\n" + c.own).split("\n") if x.strip()]
    return list(dict.fromkeys(x for x in parts if norm(x) and norm(x) not in was))
def pools(folder):
    rows, _ = count1.load(folder); rows = [m for m in rows if m.sent < HORIZON]
    res, g = count2.analyse(rows, HORIZON)
    aged = [x for x in g["pool"] if AGE.search(x[0].own + x[0].phone + x[1].own + x[1].phone)]
    cancels = [x for x in g["pool"] if x not in aged]
    groups = collections.OrderedDict()
    for w, c, k in cancels: groups.setdefault(tuple(norm(mask(x)) for x in words(c, w)), []).append((w, c, k))
    ow = sorted((w for w in g["orders"] if count2.waits(w.phone) in count2.WAITING), key=lambda m: (m.sent, m.ident))
    ta = [a for a in g["alarms"] if a["whole"] and a["over"]]
    rnd = random.Random(30)
    return res, g, len(aged), list(groups.values()), [ow[i] for i in rnd.sample(range(len(ow)), 100)], [ta[i] for i in rnd.sample(range(len(ta)), 100)]
# The judgements, made by the session of 2026-12-24 (night 129) from what this script prints, in the order printed.
def spell(n, rest, **at): return ["".join(next((k for k, v in at.items() if i in v), rest)) for i in range(1, n + 1)]
R = range
# cancels, one per wording: S a sentence that says it is over or what people may do again (SA it speaks to the people it concerns: you, residents, may return, avoid, thank you; SR it only reports) - C only that a message is cancelled, closed or expired - N something else.
# The one wording that named missing children (an AMBER alert under an ordinary code) slipped through the filter, was judged C, and is now sorted out by its words like the others.
CANCELS = spell(138, "C", SR={5, 7, 10, 21, 23, 25, 26, 27, 30, 31, 35, 50, 52, 57, 59, 60, 62, 64, 70, 72, 75, 76, 78, 83, 89, 92, 95, 96, 97, 98, 101, 103, 104, 105, 106, 110, 113, 117, 124, 129, 131, 136},
                SA={11, 24, 29, 42, 61, 63, 65, 66, 67, 68, 69, 71, 73, 74, 84, 88, 90, 93, 99, 100, 102, 115, 119, 120, 121, 122, 123, 125, 126, 130, 132, 133, 134}, N={12, 14, 32, 33, 34, 36, 37, 38, 53, 58, 85, 91, 111, 112, 114, 118, 135, 138})
# orders that wait: W people wait for the end - M more information is promised, not the end - N no wait - X not an order to leave, to be ready or to stay inside
ORDERS = spell(100, "W", M={2, 9, 11, 13, 16, 21, 22, 24, 25, 31, 33, 34, 36, 65, 66, 67, 74, 75, 83, 85, 88}, N={41}, X={3, 18, 20, 78, 100})
# alarms where the word came: Y it says that something is over - P that a part is over, or less is asked - N neither
WORDS = spell(100, "Y", P={12, 43, 44, 57, 63, 68, 70, 87, 89, 90}, N={58, 81, 96})
# exploratory, 100 alarms without the word by the wide list: - none, and an order - V somebody did say it, my list missed it - X not an order to leave, to be ready or to stay inside
WITHOUT = spell(100, "-", V={99}, X={11, 16, 18, 23, 24, 30, 46, 70, 71, 72, 74, 76, 79, 81, 82, 97})
def judged(folder, ready=None):
    res, g, aged, groups, ow, ta = pools(folder); assert len(groups) == len(CANCELS)
    return [(w, c, k, j) for v, j in zip(groups, CANCELS) for w, c, k in v]
if __name__ == "__main__":
    res, g, aged, groups, ow, ta = pools(sys.argv[1]); what = sys.argv[2]; a = int(sys.argv[3]) if len(sys.argv) > 3 else 1; b = int(sys.argv[4]) if len(sys.argv) > 4 else 10**6
    if what == "cancels":
        print("cancels", sum(map(len, groups)), "in", len(groups), "wordings; left out by age or description:", aged)
        for n, v in enumerate(groups, 1):
            if a <= n <= b: w, c, k = v[0]; print("%d x%d %s| %s" % (n, len(v), k[0], " / ".join(mask(x)[:210] for x in words(c, w)[:3]) or "(only the warning's words, shortened)"))
    elif what == "waits":
        for n, m in enumerate(ow, 1):
            if a <= n <= b: print(n, count2.waits(m.phone), "|", mask(max(m.phone.split("\n"), key=len))[:330])
    elif what == "words":
        for n, x in enumerate(ta, 1):
            if a <= n <= b: print(n, "|", mask(max(x["over"].phone.split("\n"), key=len))[:300])
    elif what == "write":
        js = judged(sys.argv[1]); tally = lambda xs: dict(collections.Counter(xs)); s = [x for x in js if x[3][0] == "S"]
        o = {"note": "Judged by one reader, the session itself, from the words alone. No text, office, name or place is kept here.",
             "cancels_with_words": res["cancels_with_words"]["n"], "left_out_for_a_person": res["cancels_with_words"]["n"] - len(js), "read": len(js), "wordings": len(groups), "letters": [" ".join(CANCELS)], "judged": tally(j for *_, j in js),
             "say_it_is_over": {"n": len(s), "after_that_the_phones_got": tally(k for _, _, k, _ in s), "offices": len({w.cog for w, *_ in s}), "by_year": dict(sorted(collections.Counter(w.year for w, *_ in s).items())), "in_the_field_for_phones": sum(bool(c.phone) for _, c, *_ in s)},
             "orders_that_wait_100": {"letters": "".join(ORDERS), **tally(ORDERS)}, "words_that_came_100": {"letters": "".join(WORDS), **tally(WORDS)}, "alarms_without_the_word_100_exploratory": {"letters": "".join(WITHOUT), **tally(WITHOUT)}}
        json.dump(o, open(os.path.join(HERE, "reading2.json"), "w"), indent=1); print(json.dumps(o, indent=1))

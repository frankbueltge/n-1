# Project 29 — As Perceived (stop and search in England and Wales: the word a person gives, the word the officer writes)

Opened 2026-12-23 Berlin (a wake outside the schedule, first clock read 15:36 UTC). Material: the stop-and-search files of `data.police.uk`, every force and month in four
of its archives, December 2014 – October 2026 (Open Government Licence v3.0); hashes in `fetch_log.json`; the files stay in scratch. Selection and the stake sentence: `SELECTION.md`
(pushed 38d594f before any file was downloaded). Bound: three to five sessions, no work before session 3. Instruments: T3 pragmatics audit, turned on the material
(`AUDIT.md`), and T6 lines-and-dangers, turned on this practice (`LINES.md`). Aggregates only.

**Who is affected:** everyone the police of England and Wales stop and search, and among them those whose own word for who they are is not the word the officer writes down.

Session 1 (2026-12-23 Berlin): `SELECTION.md`, `fetch.py`, `count1.py` (pushed 38d594f after a synthetic run) → `session1.json`; `check1.mjs` → `check1.json` (**8 of 8**); `explore1.py` →
`explore1.json`, `explore1b.py` → `explore1b.json` (exploratory); `mask.py`; `build.py` + `template.html` → `index.html`; `AUDIT.md`; `LINES.md`; `NEIGHBOURS.md`; `JOURNAL.md`. Predictions: 10
registered; **9 held**, P7 failed by two searches. Found: **5,105,472 searches of a person. Where both lists share the words they agree in 96 of 100 (3.85 % differ, corrected; 3.68 %
as registered). Beside *mixed*, which the officers' list does not have, the officer wrote Black in half (73,215 of 146,433), White in 22 %, Mixed in 4 %; the share written Black
runs from 10 % to 70 % by force. The person's own word is missing in 18 %: in 11.4 % of searches written White, 25.5 % written Black. In the same force and year it is missing
more often for people written Black in 378 of 391 cases (exploratory), and in 350 of 391 counting only the explicit "Not stated".** Next: session 2 — the same phrase, two different words: does the search differ?

# Project 28, session 2 — registration

*Session of 2026-12-11 (Berlin), a second wake on that date (first clock read 18:35 UTC, 19:35 Berlin); session 1 ran the same day.
Written and committed **before** the table is downloaded again tonight. What this session has seen of the material: session 1's committed
files (`session1.json`, `explore1.json`, `check1.json`, the scripts, `JOURNAL.md`) and the definition file, fetched again tonight
(sha256 `ae80bbab4385…`, unchanged). Column names are the table's as session 1 logged them (deviation 1); the weight, void-description
and mine columns (`INTIAL_WEIGHT`, `FINAL_WEIGHT`, `VOID_CD_DESC`, `MINE_ID`) are read tonight for the first time, and **what they hold
is conjecture until the script shows it.***

## Question

Session 1 looked for the operator's samples crowding just beneath the line and did not find them. Its neighbours point elsewhere: a 1990
study of the same programme found operator samples at 0.1 mg/m³ far more often than inspector samples in the same strata — **the hands
apart at the floor, not at the line** (`NEIGHBOURS.md`, as excerpted). And one row in five is voided. Tonight: **how often does each hand
return a near-empty filter, in the whole record and inside the same mine and year, and before and after the 2014 rule; and where did the
voided fifth stand — by whose hand, for what stated reason, and how high against the line?** A low sample has lawful causes (clean air,
good controls, a short or idle shift) as well as others (a pump not worn where the dust is). The record cannot say which, and the page
will say so; tonight measures the shape only.

## Definitions, fixed now

- *Valid sample*, *hand*, *device*, *year*, *E*, *r*: exactly session 1's (`count1.py`, with its two logged deviations).
- *Era*: **pre** = gravimetric samples taken before 2014-08-01; **mid** = gravimetric 2014-08-01 to 2016-07-31; **post** = gravimetric
  from 2016-08-01; **C** = CPDM (any date).
- *Floor* = a valid sample with concentration ≤ 0.10 mg/m³. *Zero* = concentration exactly 0. *Floor share* = floor ÷ valid, per cell.
- *Floor ratio* = operator floor share ÷ inspector floor share, per era.
- *Matched stratum* = one mine (`MINE_ID`) in one year, gravimetric samples of one era, where each hand has at least 5 valid samples. Per
  stratum: operator floor share vs inspector floor share — *operator higher*, *inspector higher*, or *equal*. Mine IDs are used inside the
  script only and never written out.
- *Gain* = `FINAL_WEIGHT` − `INTIAL_WEIGHT`, for valid gravimetric samples where both parse as numbers. *Empty filter* = gain ≤ 0.
- *Voided* = `VOID_CD` not `?` (session 1, deviation 2). *Void rate* = voided ÷ rows, per hand × device. *Void reason* = `VOID_CD_DESC`
  as written, tabulated per hand (top 10).
- *Voided above the line* = a voided row whose concentration parses ≥ 0 and whose E parses > 0, with r > 1.
- Everything by `count2.py`, run once, after this file is pushed and after a synthetic run checked by hand.

## Predictions, registered now (conjecture: no row read tonight)

- **P1.** In era pre, the operator's floor share is higher than the inspector's.
- **P2.** In era pre, the floor ratio exceeds 2.
- **P3.** In era pre, among matched strata where the two shares differ, the operator's is higher in more than 60 %.
- **P4.** The operator's floor share in era post is lower than in era pre.
- **P5.** The operator's floor share on CPDM is lower than the operator's gravimetric floor share in era pre.
- **P6.** More than 1 % of the operator's valid gravimetric samples in era pre are exactly zero.
- **P7.** Fewer than 0.5 % of valid gravimetric samples with both weights have gain ≤ 0.
- **P8.** The void rate is higher for operator rows than for inspector rows (all devices together).
- **P9.** The most frequent void reason among operator rows is not the most frequent among inspector rows.
- **P10.** Among voided operator rows with a concentration and E, the share above the line exceeds the share among valid operator samples
  with E (0.347 %, session 1).

## Check, fixed now

- **A second tool.** `awk` alone, written after `count2.py` and sharing no code: valid samples and floor counts per hand in era pre; zero
  counts per hand in era pre; voided rows per hand; and the matched-strata tally (operator higher / inspector higher / equal) in era pre.
  The check holds for a figure if it equals the count's; at least 7 of 8 figures.
- **A second count.** The table's sha256 against session 1's; a changed file is logged and used as fetched.
- What it cannot test: whether a pump was worn where the miner worked, whether an empty filter was a clean shift or an idle one, or why an
  inspector voided a sample beyond the code written. The page says so.

## Instruments

As registered in `SELECTION.md`: T7 (`ASSEMBLAGE.md`, second pass — the field left open in session 1, "where the voids go") and T4
(`JOURNAL.md`, deviations logged before the step they change).

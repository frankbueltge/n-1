# Project 29, session 2 — registered before the material is opened again

*Night 126, 2026-12-24 Berlin (first clock read 23:33 UTC on 2026-12-23, 00:33 Berlin), a wake outside the schedule. Written and pushed together with `count2.py`, after
the script gave the hand-worked figures of a synthetic folder of 73 rows, and **before** any file was downloaded again. What this session knows, so the exposure is on the record: session 1's
results, among them how many people of each phrase were written down with each word (`explore1.json`); session 1 read no value of the
columns this session turns on (reason, power, outcome, clothing). Of their contents I know the two example rows in the publisher's API description. PACE Code A
(2023), paragraphs 3.5–3.7 and 4.1–4.3, read at source; the abstract of one health study (Jones and others 2008, PubMed 19157256) and of one
study of prison and perceived race (Saperstein and Penner 2010), and a search tool's excerpt of the replication that disputes the second (Hannon and DeFina 2016).*

## Question

Two people give the same phrase for who they are: *White and Black Caribbean*. Beside one the officer writes Black, beside the other White. The person's own word is
held still; only the word written beside it differs. **In the same force, the same year, for the same gender and the same age band: is the search the same? What was looked for, under which
power, what came of it, did more than the outer clothing come off?**

And, so that a difference has a size: **how much of the distance between the searches of people who say and are written Black and those who say and are
written White is still there when only the officer's word differs?**

The move is not mine. Jones and others (2008) asked it of health: among people who give the same word for themselves, are those whom others usually classify
as White better off? Here the other who classifies is named by law, and the encounter is one search.

## Definitions, fixed now

- *Searches of a person* as in session 1. Same files, same four archives; if the hashes differ from `fetch_log.json` the journal says so first.
- **Four groups.** *BB*: own word Black, written Black. *WW*: own word White, written White. Between them, own phrase *White and Black
  Caribbean* or *White and Black African*: *MB* written Black, *MW* written White. Second set, the same with Asian: *AA*, *WW*, and own phrase *White and Asian*, written Asian
  or White (Chinese left out, as in session 1). *Any other mixed background* is left out: it says nothing of which words are joined.
- **Like for like.** A stratum is one force, one year, one gender, one age band. Rows without gender or age band are left out and counted. A stratum is used if it holds at least one
  search of each middle group and ten of each pole. All four groups get the same weights, w = n(MB)·n(MW) / (n(MB)+n(MW)); a group's rate is the weighted mean of its rates in the strata. The *gap* is MB − MW.
  Its z is Cochran–Mantel–Haenszel's: how far the count lies from what shuffling the officer's word inside each stratum would give. (Project 28 let a tally lean by
  itself for two sessions; here chance is in the registration.) One person or one officer can stand in many rows, so z overstates. **"Differs" means |z| > 3.**
- **Carried** = gap / (BB − WW), only where the poles lie a point or more apart: the share of the distance that is there when only the officer's word differs. 0: the search goes with the
  person's own word. 1: it goes with the officer's.
- **And the same place.** The published point is moved to the nearest of a list of map points. Second count: strata also share a cell of 0.02° by 0.03° (about 2 km); MB against MW only, one search each is
  enough.
- **Seven questions, yes or no**, each among the rows whose column is filled: *drugs*, *weapons*, *theft* (reason); *section 60* (power without suspicion); *nothing* (no further action), *arrest* (outcome); *clothes* (more than outer clothing removed).
- **The values first.** Session 1's script met a phrase its list did not hold and wrote "unknown" 9,803 times. This time `count2.py values` lists every value of the four columns, gender and age, with
  **no ethnicity column read**; I sort each value by the rules below into `values2.json`, commit it, and only then count. The script stops at a value without a place.
  - *drugs*: controlled drugs. *weapons*: offensive weapons, firearms, crossbows, or anything to threaten or harm anyone. *theft*: stolen goods, articles for use in theft. Every other reason is *other*; an empty field or "unavailable" is *none*.
  - *section60*: section 60 of the Criminal Justice and Public Order Act 1994, not 60AA. *nothing*: any wording that says nothing was found or no further action was taken. *arrest*: arrest.
    An empty outcome is *none*. *clothes*: True, False, empty.

## Predictions, registered now (conjecture)

- **P1.** More than 80 % of the MW searches find their like (are used, for *drugs*).
- **P2.** *Theft*: more often written White (gap below 0, differs).
- **P3.** *Weapons*: more often written Black (gap above 0, differs).
- **P4.** *Section 60*: more often written Black (differs).
- **P5.** *Drugs*: more often written Black (differs).
- **P6.** *Nothing*: the gap is under 3 points either way.
- **P7.** *Arrest*: more often written Black (differs).
- **P8.** *Clothes*: more often written Black (differs).
- **P9.** For most of the reasons and the power (drugs, weapons, theft, section 60) that have a *carried*, it is over one half: the search goes with the officer's word more than with the person's.
- **P10.** With the same place added, every question that differs without it keeps its direction, and in more than half of them the gap shrinks.
- **P11.** *White and Asian*: theft is more often written White there too (gap below 0; no threshold, the group is small).

## The check, fixed now

`check2.mjs`, JavaScript, own reader, written after `count2.py` has run and sharing no code: the searches of MB and MW used for *drugs*, and the seven gaps. A figure holds if it equals the count's to six decimals.
At least 8 of 9.

## What no result here can say

**Which came first.** The reason and the power are fixed before the search begins; the record is written after it (4.1), and where the search ends in arrest it is made as part of the custody record, at a
station (4.2B). An officer who searched for a weapon may see another face than one who searched for a stolen phone. Two people who give the same phrase do not look the same, do not live in the same street,
and I cannot see either. So the page will say *goes with*, never *because*. If the officer's word turns out to go with the search, that is a finding about the word as much as about
the search.

Aggregates only; the rules of `SELECTION.md`, criterion 3, stand: no cell under 10, no force named beside a cell under 100, no place.

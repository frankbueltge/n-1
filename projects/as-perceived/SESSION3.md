# Project 29, session 3: the work, registered before the material is opened again

*Night 127, 2026-12-24 Berlin (first clock read 23:56 UTC on 2026-12-23, 00:56 Berlin), a wake outside the schedule. Written and pushed together with `count3.py`, after the script gave the hand-worked figures of a
synthetic folder of 117 searches, and **before** any file was downloaded again. What this session knows, so the exposure is on the record: every committed file of sessions 1 and 2, among them how
often each officer's word stands beside each phrase (`explore1.json`), and the compared rates of session 2. Read at source tonight: PACE Code A (2023), paragraphs 3.8(e), 4.1–4.3, Note 18, Annex B.*

## A work, or a put-back

A work. Two sessions left a finding that a chart holds badly. The study page gives it as shares: twenty words under a phrase, two dots on a line. A share is what a record looks like from far away. Close up, a row of this record is
two people standing in a street, and what is left of them is two words, side by side, with a space between that nothing in the file fills. The question of the work is about that space:

**What does the record of a search look like when it is met one search at a time: two words, and the gap between them? And from how far away does the gap disappear?**

## Form, fixed now (to be argued in `WORK.md`)

A road. The words are painted on it, white on grey, as instructions are painted on roads in Britain. Each line across the road is one search: on the left the word the person gave, on the right the word the officer wrote, the road between them bare. The
lines come toward the visitor one a second and pass. In perspective the bare middle narrows with distance until, far off, left and right cannot be told apart.

- **Walk.** The lines are drawn at random from the record's own counts, in its proportions. Where the two words are the same the paint is worn; where they differ, or where one is missing, it is fresh. A missing word is bare road.
- **Answer.** The visitor may take the place of the person asked and choose an answer from the census list. The left side of the road then says that one answer in every line, and only the right side changes. Saying nothing is possible, and leaves the left side empty.
  (Note 18: a "Not stated" box exists "but should not be offered to respondents explicitly". The page says so.)
- **Stop.** Walking stops at one line. The page says what was looked for, what came of it, and how many searches in the record read exactly the same.
- Below the road, short: what session 2 found (the same answer, two different words, and the search goes with both), what the record cannot say, and that a person searched can ask for the record.

**What the page may not do.** It cannot see who is looking, and says so: it writes the officer's word without a look, from counts alone. It never says that a word was wrong. No group gets a colour. No voice, because a voice would be heard as somebody's.
Nothing the visitor chooses leaves the page. Title: ***If Different***, the law's words for when the second word is written (Code A, 4.3(a)).

## Definitions, fixed now

- *Searches of a person*, the four archives, the hashes: as in sessions 1 and 2.
- *Answer*: the eighteen phrases of session 1 (`explore1.py`, both census wordings merged), or none (empty, or "Not stated"). *Written*: the officer's word, or none. *Reason* and *outcome*: the categories of session 2 (`values2.json`): drugs, weapons, theft, other, none;
  nothing further, arrest, other, none.
- *A line* = one combination of answer, written, reason, outcome. The road is drawn from the lines and their counts. No year, no force, no place, no age, no gender.
- *Same* = the first word of the answer (White, Mixed, Asian, Black, Other) is the word written. Chinese stands under Asian, as in the present census list.
- **Held back:** a line that fewer than 10 searches share. So that it cannot be had by subtraction, what is held back under one answer and one written word is at least two lines and ten searches. The page says how many are missing from the road.
- Pace: one line a second, so that the time the whole road would take is a plain figure.

## Predictions, registered now (conjecture; what informs them is named)

- **P1.** The commonest line of all: said *White British*, written White, for drugs, nothing further.
- **P2.** In every one of the nineteen answers (the eighteen and none), more than half of the searches with a known outcome ended in nothing further.
- **P3.** Drugs are the commonest known reason in every one of the nineteen.
- **P4.** Of the eighteen, the answer with the highest share of arrests is *White and Black Caribbean*. (Informed: session 2 found high arrest rates for this and *African* together, against two poles only.)
- **P5.** Raw, not like for like: for each of the four *mixed* answers, the share looked for with weapons in mind is higher where Black is written than where White is. (Informed for two of the four.)
- **P6.** Raw: for each of the four, the share for theft is lower where Black is written.
- **P7.** The hundred commonest lines hold more than 90 % of all searches.
- **P8.** The lines held back hold less than 0.1 % of all searches.
- **P9.** Ten thousand lines drawn by the page's own code (ten walks of a thousand, seeds 1 to 10) hold the two words the same as often as the record does, to within 1.5 points.
- **P10.** The work's page is under 100 KB, and the render check passes at 1440 and 390 wide.

## The check, fixed now

`check3.mjs`, JavaScript, own reader and own rules for the phrases and values, written after `count3.py` has run, sharing no code: the searches of each of the nineteen answers (19), thirty lines drawn with seed 20261224 from those given (30), and the searches held back (1). A
figure holds if it is equal. At least 49 of 50.
What it cannot test: what was asked, what was said, who looked.

## Neighbours

Searched before the declaration: the Atlas of Data Art; works on being described by others, on stop and search, and on words one walks through. Named in `NEIGHBOURS.md` with how far each was read.

## Instruments

Unchanged from `SELECTION.md`: T3 (`AUDIT.md`, third pass: the sentence *if different*, and what the work's own sentences do to a visitor) and T6 (`LINES.md`, entry 3, on this hand making the work). Session 3 of three to five; if the work is declared, project 29 closes with a toolkit account
(`TOOLKIT.md`).

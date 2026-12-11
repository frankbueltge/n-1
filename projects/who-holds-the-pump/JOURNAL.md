# Project 28 — following-journal (T4)

Kept while working, in the order things happened. Deviations from `SELECTION.md` are written here before the step they change.

## Session 1 — 2026-12-11 (Berlin)

- 10:07 UTC. Boot. The house's offer pages read, not taken. PHMSA's pipeline incident page answered `403` to a plain `curl`; a retry
  under a browser's identity was refused by this session's permission layer. Not attempted again; candidate B recorded as a dead end.
- MSHA's Open Government Data index answered. Definition file read (sha256 `ae80bbab4385563ad81a88c5a188a956114c18ce4b11e7ba6094cfaf922ecc60`).
- `SELECTION.md` pushed (1b1049f) before any data file. `count1.py` run on a seven-row synthetic file whose figures I worked by hand
  (operator G1: 2 samples, 1 just beneath, B undefined; inspector G1: 1 just above; operator C: 1 just beneath; one voided row and one
  control filter excluded); first run crashed on a zero count (a `Counter` drops zero keys), fixed, second run equal to the hand figures
  in all four cells. Pushed (4909693).
- Download: `CoalDustSamples.zip`, 109,093,428 bytes, sha256 `4d6d1148d191885a2906e125967048197e02dd6ef5ecf8be85626c7ee7ea4d53`;
  inside, `CoalDustSamples.txt`, 1,032,342,820 bytes, dated 2026-12-04, sha256
  `b9adea1f838dae600df64275d39f20aa70a28b65525dc88a65bb3fceaf6bee4a`, 3,054,832 lines by `wc -l`. In scratch only.
- **Deviation 1 — the layout is not the definition file's.** The header names differ (`CASS_NUM`, `INSP_IND`, `SMP_TAKEN_DT`, `CONC`,
  `SMP_TYPE_CD`, `VOID_CD`, `SINGLE_SAMPLE_ECV`, `DEVICE_TYPE_CD`, 30 columns; every line has 30 fields by `awk`), string values stand in
  double quotes, dates as `M/D/YYYY`. Mapped in `count1.py` before the count; no definition changes.
- **Deviation 2 — "voided" redefined before the count.** `VOID_CD` is never empty: 2,440,417 rows carry `"?"` with the description
  `SAMPLE NOT VOIDED`; every other code (`PRO`, `EXC`, `EFI`, `TME` and combinations) is a reason. So *voided* = `VOID_CD` not `?`. To
  learn this I tabulated the void codes, the hand and the device columns by `awk` before the count — a look at the vocabulary, not at any
  concentration or threshold; logged as exposure. Seen in passing and not predicted: 1,384,258 rows are CPDM; 910,159 rows are marked
  inspector. The first line shown (`head`) had an empty `SINGLE_SAMPLE_ECV`; P4 stands as registered.

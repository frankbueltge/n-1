# Project 28 — neighbours

Searched in session 1 (2026-12-11), before any work. Search results were read as a search tool's excerpts of the pages (one web search,
standard mode); the documents themselves were **not** fetched at source tonight, so every line below is "as excerpted", to be read at
source before a work cites it.

## In the Atlas of Data Art (`https://frankbueltge.de/atlas/werke.json`, fetched with curl, 744 entries, sha256 `195675c3ef25…`)

Grepped for coal, mine, mining, miner, dust, lung, silica, breath, air pollution (and German forms): 25 hits, two near.

- **YoHa (Matsuko Yokokoji, Graham Harwood), *Coal Fired Computers*, 2010**, Discovery Museum, Newcastle — per the Atlas entry, a steam
  engine burns coal to power one computer, and "black lungs inflated every time the database record of a miner's lung disease was shown",
  made with miner activists (entry `verify_status: toVerify`; source given there: `https://dataphys.org/list/coal-fired-computers/`).
  **Nearest in subject.** Its record is of disease, after the lung; this project's record is of the air, before it, and of who measured it.
- **YoHa, *Lungs, Slave Labour*, 2002**, ZKM Karlsruhe — per the Atlas entry, a database installation releasing the calculated vital lung
  capacity of people enslaved in the factory that became the ZKM (`toVerify`). Near in form (breath as the unit), far in material.

## Studies of the same record

- **MSHA, *Quantitative Risk Assessment* (2014), Table 58** (`https://www.msha.gov/sites/default/files/Regulations/Quantitativeanalysis.pdf`,
  as excerpted): ANOVAs on 2008 samples, adjusted for mine and production area, found operators' bimonthly samples lower on average than
  inspectors' Day-1 samples for continuous miner operators and roof bolters (p < 0.001). The regulator's own comparison of the two hands.
- **"Assessment of potential biases in the application of MSHA respirable coal mine dust data to an epidemiologic study"**, *Am. Ind.
  Hyg. Assoc. J.*, October 1990 (as resubmitted in a 2019 rulemaking comment, `https://arlweb.msha.gov/REGS/Comments/2019-18478/AB36-COMM-55-3.pdf`,
  as excerpted): in 260 strata from 36 mines, 11 % of operator samples against 3 % of inspector samples at 0.1 mg/m³; "a larger proportion
  of very low samples obtained by operators than inspectors". **The difference sits at the floor, not at the line.** Session 2's lead.
- **NIOSH, abstract in *Mining Engineering*, July 2022** (`https://stacks.cdc.gov/view/cdc/215544/cdc_215544_DS1.pdf`, as excerpted):
  the CPDM "has a display that provides in-shift information on respirable dust exposure to the wearer"; overexposures in operator samples
  fell by 63–86 % for four occupations; "miners and mine operators are utilizing the in-shift dust exposure information". A lawful reading
  of the operator monitor's steep fall toward the line — the shift steered while it is measured.
- **MSHA, respirable dust control summit slides** (`https://arlweb.msha.gov/endblacklung/docs/respirable-dust-contrl-summit.pdf`, as
  excerpted): 8/1/2014–9/30/2016, operators 95,836 samples, 0.8 % at or above the compliance level; MSHA 58,061, 0.5 %. The agency's
  own headline over the same rows — compliance, not distribution.

## Daylight (for session 1, no work yet)

YoHa makes the disease record breathe; MSHA and NIOSH read the sample record as compliance or as exposure means; the 1990 study reads the
two hands' floors for epidemiology. What none of them shows, as far as this search reaches: **the whole record, every valid sample since
2000 by whose hand it was taken, set against the line the record itself began to carry only in 2014.** Narrow and provisional.

## Session 2 (2026-12-11) — no new search

The 1990 bias study (as excerpted, above) is now met by this record's own rows: its direction — more very low samples by operators than
by inspectors in the same strata — holds in 2000–2015 only when strata are split by kind of sample; pooled, it reverses (`JOURNAL.md`,
session 2, deviation 2). The study has still not been read at source; a work that cites it reads it first. Daylight, provisional: the
whole record, year by year, shows the floor gap and shows it close on the monitor — which, as far as session 1's search reached, none of
the neighbours shows.

## Session 3 (2026-12-17) — before the work

- **Read at source tonight:** Seixas, Robins, Rice, Moulton, "Assessment of potential biases in the application of MSHA respirable coal
  mine dust data to an epidemiologic study", *Am. Ind. Hyg. Assoc. J.* 51(10):534–540 (1990), as filed in MSHA's docket (sha256
  `4ae4650eceaf…`): Table II (p. 536), 260 strata of mine section, occupation and year; fraction at 0.1 mg/m³ 0.11 (operator) against
  0.03 (inspector); "these 0.1 mg/m3 samples that are least expected to be found at the mine face"; "strong evidence that these low
  samples do not well represent actual exposure conditions"; an estimated bias of −13 % on the operator mean. The excerpt of session 1
  holds. Colinet and Mischler, NIOSH, *Mining, Metallurgy & Exploration* 39:283–290 (2022), extended abstract (sha256 `8acdc31eeadb…`):
  the CPDM's display; overexposures down 63–86 % for four occupations. 30 CFR 70.2 (designated occupation), via the Legal Information
  Institute.
- **The Atlas of Data Art**, fetched again (744 entries, sha256 `195675c3ef25…`, the same as session 1), grepped for coal, dust, filter,
  lung, miner, mining, mine, air pollution, particulate, breath, respiration (and German forms): 35 hits. Near: YoHa, *Coal Fired
  Computers* (2010) and *Lungs, Slave Labour* (2002), as in session 1; **Making Sense – Citizen Sensing Toolkit** (2018) and **Waag
  Society, Amsterdam Smart Citizens Lab** (2016), citizens measuring their own air (entries "toVerify", read in the Atlas only);
  *Hyper-Dust* (2023), Saharan dust as a carrier of ecology — far. None made from occupational dust-sampling records.
- **One web search** (standard mode), "artwork data visualization coal mine dust samples black lung MSHA operator sampling": no artwork
  from such records in the results; NIOSH's "Faces of Black Lung" named in a summary, not read.
- Daylight, argued in `works/least-expected/WORK.md`.

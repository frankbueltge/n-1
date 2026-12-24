#!/usr/bin/env node
/* Render verification of the practice's surfaces — the standing procedure of
 * REGISTER.md (form revision 2026-08-20), as committed code.
 *
 * First committed night 18 (record 43, 2026-09-01), after the in-session
 * verification script mis-queried the pages' class names on two consecutive
 * nights (nights 17 and 18, both caught before commit, both logged under T4):
 * a procedure that recurs nightly and errs twice the same way becomes code,
 * per the case law of the scan (night 16) and the asking script (nights 16-18).
 *
 * Checks, at 1440x900 and 390x844, for each surface: zero page errors, zero
 * console errors, no horizontal overflow — plus per-page structural counts
 * against the pages' real markup. Exits nonzero on any failure.
 *
 * Run: a static server on the repository root (e.g. python3 -m http.server
 * 8471), then `node render-check.js` [BASE=http://127.0.0.1:8471]. Needs the
 * browser-automation library (playwright) resolvable from the working
 * directory — installed per session into the scratchpad, never committed
 * (REGISTER.md, procedures).
 */
const BASE = process.env.BASE || 'http://127.0.0.1:8471';
// resolve the automation library from the working directory (the session's
// scratchpad install), not from this script's own directory in the repository
const { createRequire } = require('module');
const requireFromCwd = createRequire(require('path').join(process.cwd(), 'noop.js'));
const { chromium } = requireFromCwd('playwright');

const PAGES = [
  { path: 'index.html', probe: () => ({}) },
  { path: 'record.html', probe: () => ({}) },
  {
    path: 'works/below-the-threshold/index.html',
    probe: () => ({
      asking_entries: document.querySelectorAll('ul.askings li').length,
      ledger_error_shown: !!document.querySelector('ul.askings .err'),
    }),
    ok: (r) => r.asking_entries > 0 && !r.ledger_error_shown,
  },
  {
    path: 'works/two-nights-deep/index.html',
    probe: () => ({
      glyphs: document.querySelectorAll('ul.nights .glyph').length,
      seam_lines: document.querySelectorAll('li.seam').length,
      unwritten: document.querySelectorAll('ul.nights li.unwritten').length,
      resaid_lines: document.querySelectorAll('ul.nights .retold').length,
      legend_shown: !!document.querySelector('.legend'),
      // the readings replay (form addendum night 20): drawn and captioned
      readings_shown: !!document.getElementById('readings') &&
        !document.getElementById('readings').hidden,
      reading_marks: document.querySelectorAll('#rd-svg circle').length,
      reading_captioned:
        (document.getElementById('rd-caption') || { textContent: '' })
          .textContent.length > 0,
    }),
    ok: (r) => r.glyphs > 0 && r.seam_lines === 1 && r.legend_shown &&
      r.readings_shown && r.reading_marks > 0 && r.reading_captioned,
  },
  {
    // project 1, session 3 (night 37): the first study, built by
    // projects/earth-rotation/study-1/build.py
    path: 'projects/earth-rotation/study-1/index.html',
    probe: () => ({
      bars: document.querySelectorAll('svg.strip rect').length,
      leaps: document.querySelectorAll('svg.strip line.leap').length,
      nos: document.querySelectorAll('svg.strip line.no').length,
      play_shown: !!document.getElementById('play') &&
        getComputedStyle(document.querySelector('.controls')).display !== 'none',
    }),
    ok: (r) => r.bars > 0 && r.leaps === 26 && r.nos === 40 && r.play_shown,
  },
  {
    // project 1, session 4 (night 38): the study promoted to a work, built by
    // works/the-days-end-to-end/build.py; the same strips as the study
    path: 'works/the-days-end-to-end/index.html',
    probe: () => ({
      bars: document.querySelectorAll('svg.strip rect').length,
      leaps: document.querySelectorAll('svg.strip line.leap').length,
      nos: document.querySelectorAll('svg.strip line.no').length,
      play_shown: !!document.getElementById('play') &&
        getComputedStyle(document.querySelector('.controls')).display !== 'none',
    }),
    ok: (r) => r.bars > 0 && r.leaps === 26 && r.nos === 40 && r.play_shown,
  },
  {
    // project 7, session 3 (night 58): the work Corrected Silently, built by
    // projects/transcribers-notes/build_work.py; one square per book, and the
    // readout must answer a click
    path: 'projects/transcribers-notes/silently/index.html',
    probe: () => {
      const t = document.querySelectorAll('.field .t');
      const before = document.getElementById('r').textContent;
      if (t.length) t[t.length - 1].click();
      return {
        squares: t.length,
        listed: document.querySelectorAll('.field .t.l').length,
        hover: document.querySelectorAll('.field .t.h').length,
        none: document.querySelectorAll('.field .t.s').length,
        readout_changed: document.getElementById('r').textContent !== before,
      };
    },
    ok: (r) => r.squares === 384 && r.listed === 126 && r.hover === 17 && r.none === 241 && r.readout_changed,
  },
  {
    // project 8, session 1 (night 59): I will write, built by
    // projects/will-write/build.py; one mark per promise, twenty lanes, and
    // the sentence panel must answer a click; session 2 (night 60) adds the
    // 179 marks with a letter on their bill filed within sixty days; session 3
    // (night 61) adds the 'Outside the bills' section, no marks
    path: 'projects/will-write/index.html',
    probe: () => {
      const m = document.querySelectorAll('.ms .m');
      const before = document.getElementById('say').textContent;
      if (m.length) m[m.length - 1].click();
      return {
        marks: m.length,
        library: document.querySelectorAll('.ms .m.l').length,
        back: document.querySelectorAll('.ms .m.b').length,
        lanes: document.querySelectorAll('.lane').length,
        panel_changed: document.getElementById('say').textContent !== before,
        outside: !!document.getElementById('outside'),
      };
    },
    ok: (r) => r.outside && r.marks === 2645 && r.library === 113 && r.back === 179 && r.lanes === 20 && r.panel_changed,
  },
  {
    // project 9, session 1 (night 62): Named into the sky, built by
    // projects/minor-planet-names/build.py; one dot per honouree, living and
    // dead; the panel must answer a click; no link on any under-18 dot
    path: 'projects/minor-planet-names/index.html',
    probe: () => {
      const d = document.querySelectorAll('.d');
      const before = document.getElementById('say').textContent;
      if (d.length) d[d.length - 1].click();
      const liv = document.querySelectorAll('#liv .d');
      return {
        dots: d.length,
        living: liv.length,
        dead: document.querySelectorAll('#dead .d').length,
        year_bars: document.querySelectorAll('#yrs .yb').length,
        panel_changed: document.getElementById('say').textContent !== before,
        redated_lines: (document.querySelectorAll('svg.sl')[0] || document).querySelectorAll('.ln').length,
        lag_lines: (document.querySelectorAll('svg.sl')[1] || document).querySelectorAll('.ln').length,
      };
    },
    // session 2 (night 63): dots placed by the year of naming (12 living and 4 dead whose naming year is unknown set
    // aside, so 34 years of naming carry a citation, not 30); two line charts, 156 re-dated citations and the
    // competition-to-naming pairs
    ok: (r) => r.dots === 1719 && r.living === 1340 && r.dead === 379 && r.year_bars === 34 && r.panel_changed
      && r.redated_lines === 156 && r.lag_lines > 20,
  },
  {
    // project 9, session 3 (night 64): the work Named into the Sky, built by
    // projects/minor-planet-names/work_build.py; the age distribution alone; the panel must answer a click
    path: 'projects/minor-planet-names/named-into-the-sky/index.html',
    probe: () => {
      const d = document.querySelectorAll('.d');
      const before = document.getElementById('say').textContent;
      if (d.length) d[0].click();
      return {
        living: document.querySelectorAll('#liv .d').length,
        dead: document.querySelectorAll('#dead .d').length,
        panel_changed: document.getElementById('say').textContent !== before,
      };
    },
    ok: (r) => r.living === 1340 && r.dead === 379 && r.panel_changed,
  },
  {
    // project 10, sessions 1-3: Within sight of itself (the study), built by projects/light-characters/build.py;
    // the map is a canvas; the panel must name a pair and change when "Another pair" is pressed
    path: 'projects/light-characters/index.html',
    probe: () => {
      const before = document.getElementById('who').textContent;
      document.getElementById('next').click();
      return {
        canvas: !!document.querySelector('canvas#map'),
        lamps: document.querySelectorAll('.lamp').length,
        named: /every .* s, \d+ km apart/.test(before),
        panel_changed: document.getElementById('who').textContent !== before,
        not_for_navigation: /not for navigation/i.test(document.body.textContent),
        // session 2: the field inset and the arcs sentence
        field: !!document.querySelector('canvas#field'),
        arcs_said: /(seen together over \d+ %|never meet)/.test(document.getElementById('who').textContent),
      };
    },
    ok: (r) => r.canvas && r.lamps === 2 && r.named && r.panel_changed && r.not_for_navigation && r.field && r.arcs_said,
  },
  {
    // project 10, session 3: the work, Within Sight of Itself, built from the same template without the study's blocks;
    // the bar of five states must sum to 624 and the first pair shown must be one nothing tells apart
    path: 'projects/light-characters/within-sight-of-itself/index.html',
    probe: () => {
      const who = document.getElementById('who').textContent;
      const cells = [...document.querySelectorAll('.bar div')].map((d) => +d.style.flexGrow || +d.style.flex.split(' ')[0]);
      return {
        canvas: !!document.querySelector('canvas#map'),
        bar_sum: cells.reduce((a, b) => a + b, 0),
        first_is_remainder: /Nothing the list says tells them apart/.test(who),
        study_hidden: !/What the list says/.test(document.body.textContent),
        not_for_navigation: /not for navigation/i.test(document.body.textContent),
      };
    },
    ok: (r) => r.canvas && r.bar_sum === 624 && r.first_is_remainder && r.study_hidden && r.not_for_navigation,
  },
  {
    // project 11, sessions 1-3: After the drogue (the study), built by projects/drifters/build.py;
    // the map is a canvas; the panel must describe a drifter and change when "Another drifter" is pressed;
    // session 2 adds two bars (before/after the re-dating), the shift canvas and the re-dated map mode; session 3 a third bar
    path: 'projects/drifters/index.html',
    probe: () => {
      const before = document.getElementById('who').textContent;
      document.getElementById('next').click();
      return {
        canvas: !!document.querySelector('canvas#map'),
        bar_cells: document.querySelectorAll('.bar div').length,
        described: /days following the water, \d+ days carried/.test(before),
        panel_changed: document.getElementById('who').textContent !== before,
        shift_canvas: !!document.querySelector('canvas#shift'),
        re_mode: (() => { document.getElementById('b-re').click(); const ok = !document.getElementById('lg-re').hidden; document.getElementById('b-end').click(); return ok; })(),
        version_cells: document.querySelectorAll('table tr:nth-child(2) td').length >= 18,
      };
    },
    ok: (r) => r.canvas && r.bar_cells === 9 && r.described && r.panel_changed && r.shift_canvas && r.re_mode && r.version_cells,
  },
  {
    // project 11, session 3: the work, After the Drogue, built from the same template without the study's blocks;
    // session 3 adds a bar of the 1,022 (three cells) and a fourth map mode, the 970 dated by hand and now unreadable
    path: 'projects/drifters/after-the-drogue/index.html',
    probe: () => {
      const before = document.getElementById('who').textContent;
      document.getElementById('b-u').click();
      document.getElementById('next').click();
      const u = document.getElementById('who').textContent;
      document.getElementById('b-end').click();
      return {
        canvas: !!document.querySelector('canvas#map'),
        bar_cells: document.querySelectorAll('.bar div').length,
        described: /days following the water, \d+ days carried/.test(before),
        u_mode: /cannot be read/.test(u),
        study_hidden: !/What was predicted/.test(document.body.textContent) && !document.querySelector('table tr:nth-child(2) td:nth-child(18)'),
      };
    },
    ok: (r) => r.canvas && r.bar_cells === 9 && r.described && r.u_mode && r.study_hidden,
  },
  {
    // project 12, session 1: Depending on who's counting (the study), built by projects/worldviews/build.py;
    // the map is a canvas; choosing the Taiwan edition must report drawn-otherwise pieces; 34 editions in the select and the bars
    path: 'projects/worldviews/index.html',
    probe: () => {
      const sel = document.getElementById('ed');
      sel.value = 'twn'; sel.dispatchEvent(new Event('change'));
      const said = document.getElementById('say').textContent;
      sel.value = 'default'; sel.dispatchEvent(new Event('change'));
      return {
        canvas: !!document.querySelector('canvas#map'),
        options: sel.options.length,
        bars: document.querySelectorAll('#eb .b').length,
        twn_said: /Taiwan: \d+ pieces/.test(said),
        preds: document.querySelectorAll('table tr').length,
        // session 2: the second map, "named by no one"
        ncanvas: !!document.querySelector('canvas#nmap'),
      };
    },
    // session 3 adds a third table (six predictions): 16 rows become 23, and a link to the work
    ok: (r) => r.canvas && r.ncanvas && r.options === 34 && r.bars === 33 && r.twn_said && r.preds === 23,
  },
  {
    // project 12, session 3: the work, Each by Its Own Map, built by projects/worldviews/build_work.py;
    // two mirror canvases (China, Taiwan) and one panel per other country its own edition draws larger (13); no predictions
    path: 'projects/worldviews/each-by-its-own-map/index.html',
    probe: () => ({
      mirror: !!document.querySelector('canvas#m-chn') && !!document.querySelector('canvas#m-twn'),
      panels: document.querySelectorAll('#grid canvas').length,
      captioned: /in its own edition: [\d,]+ km²/.test(document.getElementById('c-twn').textContent),
      study_hidden: !/predict/i.test(document.body.textContent.replace(/what was predicted and what failed are on/, '')) && !document.querySelector('table'),
    }),
    ok: (r) => r.mirror && r.panels === 13 && r.captioned && r.study_hidden,
  },
  {
    // project 13, session 1: Where each game leaves (the study), built by projects/departures/build.py;
    // two inline SVG charts (36 and 37 bars), three tables, no account names.
    // Session 2 (2026-10-20): the month as one figure (coast.png, 600x1000, loaded), its first-move labels
    // and ply axis; the figure's own text is held to at least 11 CSS px (SESSION2.md, form criteria)
    path: 'projects/departures/index.html',
    probe: () => {
      const fig = document.querySelector('.fig');
      const img = fig && fig.querySelector('img');
      const txt = fig ? [...fig.querySelectorAll('span, small')] : [];
      return {
        charts: document.querySelectorAll('svg.ch').length,
        bars: [...document.querySelectorAll('svg.ch')].map((s) => s.querySelectorAll('rect').length),
        tables: document.querySelectorAll('table').length,
        figure_loaded: !!img && img.complete && img.naturalWidth === 600 && img.naturalHeight === 1000,
        figure_labels: fig ? fig.querySelectorAll('.lab > span').length : 0,
        figure_min_font: txt.length ? Math.min(...txt.map((e) => parseFloat(getComputedStyle(e).fontSize))) : 0,
        figure_labels_inside: fig ? [...fig.querySelectorAll('.lab > span')].every((e) => e.getBoundingClientRect().left >= 0) : false,
      };
    },
    ok: (r) => r.charts === 2 && r.bars[0] === 36 && r.bars[1] === 37 && r.tables === 3 &&
      r.figure_loaded && r.figure_labels >= 5 && r.figure_min_font >= 11 && r.figure_labels_inside,
  },
  {
    // project 13, session 3 (2026-10-20): Against the month, a prototype (SESSION3.md, form criteria). Plays a scripted
    // line through the page and compares the shown count with the tree's own; an illegal tap (e2 to e5) must not move;
    // then a line off the tree must say "fewer than 2"; the page's own text is held to at least 11 CSS px.
    path: 'projects/departures/piece/index.html',
    probe: () => {
      const P = window.__piece;
      if (!P) return { loaded: false };
      const cells = document.querySelectorAll('#board button').length;
      document.querySelector('[data-sq="e2"]').click(); document.querySelector('[data-sq="e5"]').click();
      const illegal_refused = !document.getElementById('moves').textContent.trim();
      const line = ['e4', 'e5', 'Nf3', 'Nc6', 'Bb5', 'a6'];
      let node = P.tree.tree, expect = 0;
      for (const s of line) { const v = node[s]; expect = Array.isArray(v) ? v[0] : v; node = Array.isArray(v) ? v[1] : {}; }
      line.forEach((s) => P.play(s));
      const shown = parseInt(document.getElementById('count').textContent.replace(/,/g, ''), 10);
      const next_buttons = document.querySelectorAll('#next button').length;
      ['h4', 'h5', 'Rh3', 'Rh6', 'Rg3'].forEach((s) => P.play(s));
      const off = document.getElementById('count').textContent === 'fewer than 2' && /left the month/.test(document.getElementById('say').textContent);
      const txt = [...document.querySelectorAll('main p, main div, main button, main span')].filter((e) => e.textContent.trim() && !e.closest('#board'));
      return {
        loaded: true, cells, illegal_refused, expect, shown, next_buttons, off,
        min_font: Math.min(...txt.map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.loaded && r.cells === 64 && r.illegal_refused && r.expect > 1 && r.shown === r.expect &&
      r.next_buttons > 0 && r.off && r.min_font >= 11,
  },
  {
    // project 14, session 1 (2026-10-20): Translations of translations (the study), built by projects/indirect/build.py;
    // one inline SVG chart (two bars), three tables, fifteen chains each with its word of two readings marked.
    // Session 2 (2026-10-21) added a second chart (twelve bars, one per thing standing between a French and a Russian translation)
    // and six example cards, each an English "you" sentence with four translations (five links per card).
    path: 'projects/indirect/index.html',
    probe: () => ({
      charts2: document.querySelectorAll('svg.ch2').length,
      bars2: document.querySelectorAll('svg.ch2 rect').length,
      cards: document.querySelectorAll('.xs .xc').length,
      charts: document.querySelectorAll('svg.ch').length,
      bars: document.querySelectorAll('svg.ch rect').length,
      tables: document.querySelectorAll('table').length,
      marks: document.querySelectorAll('mark').length,
      links: document.querySelectorAll('a[href^="https://tatoeba.org/en/sentences/show/"]').length,
      min_font: Math.min(...[...document.querySelectorAll('main p, main td, main th')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
    }),
    ok: (r) => r.charts === 1 && r.bars === 2 && r.tables === 3 && r.marks === 15 && r.links === 117 && r.charts2 === 1 &&
      r.bars2 === 12 && r.cards === 6 && r.min_font >= 11,
  },
  {
    // project 14, session 3 (2026-10-21): the work Which You, built by works/which-you/build.py; thirty English "you" sentences,
    // one shown at a time with its translations in two columns and the links people made drawn between them. Probed on sentence 11
    // (13 links, 2 across the choice), reached by the next button.
    path: 'works/which-you/index.html',
    probe: async () => {
      for (let k = 0; k < 10; k++) document.getElementById('next').click();
      await new Promise((r) => setTimeout(r, 50));
      const st = document.getElementById('stage').getBoundingClientRect();
      const cards = [...document.querySelectorAll('#stage .card')];
      return {
        count: document.getElementById('count').textContent,
        cards: cards.length,
        paths: document.querySelectorAll('#lines path').length,
        cross: document.querySelectorAll('#lines path.x').length,
        inside: cards.every((c) => { const b = c.getBoundingClientRect(); return b.left >= st.left - 1 && b.right <= st.right + 1; }),
        min_font: Math.min(...[...document.querySelectorAll('main p, .card a, .card .lg')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.count === '11 / 30' && r.cards === 9 && r.paths === 13 && r.cross === 2 && r.inside && r.min_font >= 11,
  },
  {
    // project 15, session 1 (2026-10-22): What is held back (the study), built by projects/held-back/build.py; nine treaties, one
    // inline SVG strip each, one column (a group of three rects) per coded provision, 567 in all; six predictions listed.
    // Session 2 (2026-10-22, outside the schedule's hour): a tenth SVG, the years after 2014, with one titled group per arrival (38),
    // inside a scrolling wrapper; five more predictions (11 in all).
    path: 'projects/held-back/index.html',
    probe: () => ({
      strips: document.querySelectorAll('svg.ch').length,
      cols: document.querySelectorAll('svg.ch g').length,
      preds: document.querySelectorAll('ul.pr li').length,
      min_font: Math.min(...[...document.querySelectorAll('main p, main li, h3.tt')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
    }),
    ok: (r) => r.strips === 10 && r.cols === 605 && r.preds === 11 && r.min_font >= 11,
  },
  {
    // project 15, session 3 (2026-10-22, outside the schedule's hour): the work The Common Treaty, built by
    // works/the-common-treaty/build.py; nine rows of squares, one per coded provision (567), lit when every party holds itself to it.
    // Opens on 2014; probed one step later, October 2026 read from the pages: 44 outlined (common in 2014, held back now), 2 given
    // back, 47 dots for parties with a general reservation (statements made only on signing left out).
    path: 'works/the-common-treaty/index.html',
    probe: async () => {
      const first = document.getElementById('yr').textContent;
      document.getElementById('next').click();
      await new Promise((r) => setTimeout(r, 50));
      return {
        first,
        yr: document.getElementById('yr').textContent,
        rows: document.querySelectorAll('#rows .row').length,
        cells: document.querySelectorAll('#rows .c').length,
        on: document.querySelectorAll('#rows .c.on').length,
        gone: document.querySelectorAll('#rows .c.gone').length,
        back: document.querySelectorAll('#rows .c.back').length,
        gen: document.querySelectorAll('#rows .g').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, .head small, .head .n')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.first === '2014' && r.yr === 'October 2026' && r.rows === 9 && r.cells === 567 && r.on === 261 && r.gone === 44 &&
      r.back === 2 && r.gen === 47 && r.fits && r.min_font >= 11,
  },
  {
    // project 16, session 1 (2026-10-22): Why stopped (the study), built by projects/why-stopped/build.py; two inline SVGs: 142 month
    // columns (2015-01 to 2026-10), and 94 lines for reasons naming a pandemic on studies the register ends before 2020; six predictions.
    path: 'projects/why-stopped/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        months: s[0] ? s[0].querySelectorAll('g').length : 0,
        lines: s[1] ? s[1].querySelectorAll('g line').length : 0,
        late: s[2] ? s[2].querySelectorAll('g').length : 0,
        preds: document.querySelectorAll('ul.pr li').length,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    // session 2 (2026-10-23): a third SVG, 20 rows for the late lines (late2.json); a second list of six predictions.
    ok: (r) => r.svgs === 3 && r.months === 142 && r.lines === 94 && r.late === 20 && r.preds === 12 && r.min_font >= 11,
  },
  {
    // project 16, session 3 (2026-10-24 Berlin, outside the schedule's hour): the work Came and Went, built by
    // works/came-and-went/build.py from projects/why-stopped/session3.json; one SVG field of squares (one per stopped study with an end
    // whose reason names the pandemic: came above the axis, went and the rest below), each a link to the study in the register; a strip
    // for the 198 suspended; a table by year.
    path: 'works/came-and-went/index.html',
    probe: () => {
      const f = document.querySelector('svg.field'), s = document.querySelector('svg.strip');
      return {
        field: f ? f.querySelectorAll('a rect').length : 0,
        strip: s ? s.querySelectorAll('a rect').length : 0,
        rows: document.querySelectorAll('table tbody tr').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.field > 2000 && r.strip === 198 && r.rows > 5 && r.fits && r.min_font >= 11,
  },
  {
    // project 17, session 1 (2026-10-24 Berlin): Looked for (the study), built by projects/looked-for/build.py from session1.json and
    // result1.json; three SVGs: absences by source (ten segments and the rest), the absent share by year (77 columns, 1950-2026),
    // the check (40 squares); six predictions.
    path: 'projects/looked-for/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        sources: s[0] ? s[0].querySelectorAll('g').length : 0,
        years: s[1] ? s[1].querySelectorAll('g').length : 0,
        check: s[2] ? s[2].querySelectorAll('g').length : 0,
        units: s[3] ? s[3].querySelectorAll('g').length : 0,
        years3: s[4] ? s[4].querySelectorAll('g').length : 0,
        fits: document.documentElement.scrollWidth <= innerWidth,
        preds: document.querySelectorAll('ul.pr li').length,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    // session 2 (night 88): a fourth SVG, 60 units (20 per source), and five more predictions.
    // session 3 (night 89): a fifth SVG, 26 years in two rows (52 marks), six more predictions; the page must not overflow.
    ok: (r) => r.svgs === 5 && r.sources === 11 && r.years === 77 && r.check === 40 && r.units === 60 && r.years3 === 52 && r.preds === 17 && r.fits && r.min_font >= 11,
  },
  {
    // project 18, session 1 (2026-10-25 Berlin): How full the disc (the study), built by projects/full-disc/build.py from
    // session1.json, check1.json and explore1.json; three SVGs: every disc in 540 ten-second columns, and two panels of 120
    // one-second columns before each ceiling; eight predictions.
    // session 2 (night 91): two more SVGs, 600 one-frame columns either side of 74:00:00 and 80:00:00; a table of five rows;
    // eight more predictions.
    // session 3 (night 92): a sixth SVG, the 70 sets that hold a disc ending at 74:00:00, one square per disc (681); eight more
    // predictions; the page must not overflow.
    path: 'projects/full-disc/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        cols: s[0] ? s[0].querySelectorAll('g').length : 0,
        a: s[1] ? s[1].querySelectorAll('g').length : 0,
        b: s[2] ? s[2].querySelectorAll('g').length : 0,
        f74: s[3] ? s[3].querySelectorAll('g').length : 0,
        f80: s[4] ? s[4].querySelectorAll('g').length : 0,
        rows: document.querySelectorAll('table.tb tbody tr').length,
        discs: s[5] ? s[5].querySelectorAll('g').length : 0,
        preds: document.querySelectorAll('ul.pr li').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 6 && r.cols === 540 && r.a === 120 && r.b === 120 && r.f74 === 600 && r.f80 === 600 && r.rows === 5 && r.discs === 681 && r.preds === 24 && r.fits && r.min_font >= 11,
  },
  {
    // project 19, session 1 (2026-10-27 Berlin): On the grid (the study), built by projects/on-the-grid/build.py from session1.json,
    // session1b.json, check1.json, explore1.json and explore1b.json; four SVGs: declared calories by tenths (40-130), declared fat by
    // hundredths (3-10 g), three bars of six kinds (18 segments), the 4-4-9 gap in 21 bins; eight predictions.
    // Session 2 (2026-10-28 Berlin): two lattices (34 lawful calorie rows by 121 serving sizes), the predicted one drawn in runs,
    // the held one with one titled cell per combination present in session2_cells.json (3,645); eight more predictions.
    // Session 3 (2026-10-29 Berlin): three bars (calories, fat, sodium) of four fates each, 12 titled segments; eight more predictions
    // (five held, three not made).
    // Session 4 (2026-10-29 Berlin, second wake): no new figure; six more predictions (all held).
    path: 'projects/on-the-grid/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        cal: s[0] ? s[0].querySelectorAll('g').length : 0,
        segs: s[2] ? s[2].querySelectorAll('g').length : 0,
        bins: s[3] ? s[3].querySelectorAll('g').length : 0,
        runs: s[4] ? s[4].querySelectorAll('rect').length : 0,
        held: s[5] ? s[5].querySelectorAll('g').length : 0,
        fates: s[6] ? s[6].querySelectorAll('g').length : 0,
        preds: document.querySelectorAll('ul.pr li').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 7 && r.cal > 100 && r.segs === 18 && r.bins === 21 && r.runs > 34 && r.held === 3645 && r.fates === 12 && r.preds === 30 && r.fits && r.min_font >= 11,
  },
  {
    // project 19, session 4 (2026-10-29 Berlin, second wake): the work As Printed, built by works/as-printed/build.py from
    // projects/on-the-grid/session3.json, panels3.json and session4.json; 120 panels (96 given back, 24 with a gap), each a link to
    // the food in FoodData Central; one bar of four fates; three tables (fates by source, by nutrient, the blind reading of packages).
    path: 'works/as-printed/index.html',
    probe: () => ({
      panels: document.querySelectorAll('a.panel').length,
      lost: document.querySelectorAll('a.panel.lost').length,
      gaps: document.querySelectorAll('a.panel.lost .row.cal .n.gap').length,
      bar: document.querySelectorAll('svg.bar rect').length,
      tables: document.querySelectorAll('table').length,
      fits: document.documentElement.scrollWidth <= innerWidth,
      min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
    }),
    ok: (r) => r.panels === 120 && r.lost === 24 && r.gaps === 24 && r.bar === 4 && r.tables === 3 && r.fits && r.min_font >= 11,
  },
  {
    // project 20, session 3 (2026-10-31 Berlin): the work Between the Keys, built by works/between-the-keys/build.py from
    // projects/the-nominal/session3.json and explore3.json; one raster (75 rows: 74 decades and a no-year row, cells drawn where rings
    // stand), one table, a Play button that sounds the rings against A = 440 (pressed here; the page must not throw).
    path: 'works/between-the-keys/index.html',
    probe: async () => {
      document.getElementById('play').click();
      await new Promise((r) => setTimeout(r, 600));
      const on = document.querySelectorAll('.rb.on').length;
      document.getElementById('stop').click();
      return {
        rows: document.querySelectorAll('svg.raster rect.rb').length,
        cells: document.querySelectorAll('svg.raster rect.c').length,
        trs: document.querySelectorAll('table tbody tr').length,
        row_lit_on_play: on,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.rows === 75 && r.cells > 2000 && r.trs === 75 && r.row_lit_on_play === 1 && r.fits && r.min_font >= 11,
  },
  {
    // project 20, session 1 (2026-10-29 Berlin, third wake): The nominal (the study), built by projects/the-nominal/build.py from
    // session1.json, check1_compare.json and explore1.json; three SVGs: rings' and bells' cents (density, 59 titled bars), medians by
    // fifty-year era (two polylines), bells by year 1300-1599; ten predictions; seven numbered sections.
    // Session 2 (2026-10-30 Berlin): a fourth SVG (rings by position between the keys, 100 titled one-cent bars), eight more
    // predictions, section 8 with one table.
    // Session 3 (2026-10-31 Berlin): section 9 (decade by decade, and the work), prose and a link; no new figure.
    path: 'projects/the-nominal/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        bars: s[0] ? s[0].querySelectorAll('g').length : 0,
        lines: s[1] ? s[1].querySelectorAll('polyline').length : 0,
        years: s[2] ? s[2].querySelectorAll('g').length : 0,
        cents: s[3] ? s[3].querySelectorAll('g').length : 0,
        tables: document.querySelectorAll('main table').length,
        preds: document.querySelectorAll('ul.pr li').length,
        sections: document.querySelectorAll('h2[id]').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 4 && r.bars > 40 && r.lines === 2 && r.years > 100 && r.cents === 100 && r.tables === 1 && r.preds === 18 && r.sections === 9 && r.fits && r.min_font >= 11,
  },
  {
    // project 21, session 1 (2026-11-01 Berlin, the schedule's wake): The number on the concrete (the study), built by
    // projects/the-number-on-the-concrete/build.py from session1.json, check1.json, explore1.json and explore1b.json; two SVGs:
    // agreement with the field of each year 1900-2026 (four polylines), out-of-step runways by last right decade (13 titled bars);
    // one table; eleven predictions; seven numbered sections.
    // Session 2 (2026-11-02 Berlin) adds session2.json, check2.json, explore2.json: a third SVG (the United States' fit with the
    // crowd's and the regulator's numbers, two polylines), a second table (declared years), ten more predictions, sections 8 and 9.
    // Session 3 (2026-11-03 Berlin) adds session3.json and check3.json: section 9 (the year each place says, and the work), prose and
    // a link; nine more predictions; the predictions become section 10. No new figure.
    path: 'projects/the-number-on-the-concrete/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        lines: s[0] ? s[0].querySelectorAll('polyline').length : 0,
        bars: s[1] ? s[1].querySelectorAll('g').length : 0,
        us: s[2] ? s[2].querySelectorAll('polyline').length : 0,
        tables: document.querySelectorAll('main table').length,
        preds: document.querySelectorAll('ul.pr li').length,
        sections: document.querySelectorAll('h2[id]').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 3 && r.lines === 4 && r.bars === 13 && r.us === 2 && r.tables === 2 && r.preds === 30 && r.sections === 10 && r.fits && r.min_font >= 11,
  },
  {
    // project 21, session 3 (2026-11-03 Berlin): the work The Year on the Concrete, built by works/the-year-on-the-concrete/build.py
    // from projects/the-number-on-the-concrete/cells3.json and session3.json; one map (262 five-degree squares of ten or more
    // runways, no coastline), one line (world share by year, two polylines: record and forecast), one table (13 decades + no year).
    // Play is pressed (the year must move off 2026), the second reading is switched on (squares recoloured), a square is clicked.
    path: 'works/the-year-on-the-concrete/index.html',
    probe: async () => {
      document.getElementById('play').click();
      await new Promise((r) => setTimeout(r, 500));
      const moved = document.getElementById('year').textContent !== '2026';
      document.getElementById('play').click();
      document.getElementById('mode').click();
      const fills = new Set([...document.querySelectorAll('#map .cell')].map((e) => e.getAttribute('fill'))).size;
      document.querySelectorAll('#map .cell')[0].dispatchEvent(new MouseEvent('click', { bubbles: true }));
      return {
        cells: document.querySelectorAll('#map rect.cell').length,
        lines: document.querySelectorAll('svg polyline').length,
        trs: document.querySelectorAll('table tr').length,
        year_moved_on_play: moved,
        fills_in_second_reading: fills,
        info: document.getElementById('info').textContent.includes('runways'),
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.cells === 262 && r.lines === 2 && r.trs === 15 && r.year_moved_on_play && r.fills_in_second_reading > 20 && r.info && r.fits && r.min_font >= 11,
  },
  {
    // project 22, session 1 (2026-11-04 Berlin): the study page "Standing", built by projects/standing/build.py from session1.json,
    // explore1.json, explore1b.json and check1.json; two SVGs: every year's species names 1753-2026 stacked by verdict (274 titled
    // groups), decades' share standing and share moved (two polylines); one table (28 decades); eleven predictions; seven sections.
    // Session 2 (2026-11-05) added section 8: a third SVG (28 decades, two polylines, 28 titled point pairs), a flow table (12 rows)
    // and a step table (6 rows), eleven more predictions. Session 3 (2026-11-06) added section 9: eleven more predictions, no figure.
    path: 'projects/standing/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        years: s[0] ? s[0].querySelectorAll('g').length : 0,
        lines: s[1] ? s[1].querySelectorAll('polyline').length : 0,
        decades3: s[2] ? s[2].querySelectorAll('g').length : 0,
        lines3: s[2] ? s[2].querySelectorAll('polyline').length : 0,
        trs: document.querySelectorAll('main table tbody tr').length,
        preds: document.querySelectorAll('ul.pr li').length,
        sections: document.querySelectorAll('h2[id]').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 3 && r.years === 274 && r.lines === 2 && r.decades3 === 28 && r.lines3 === 2 && r.trs === 46 && r.preds === 33 && r.sections === 9 && r.fits && r.min_font >= 11,
  },
  {
    // project 27, session 1 (2026-11-25 Berlin): the study page "The Lowest Code", built by projects/the-lowest-code/build.py from
    // session1.json, session1-per.json.gz, explore1.json, explore1b.json, explore2.json and check1.json; one SVG (545 rows, one per
    // bridge Poor in the 2025 file, drawn as 2063 rects including a seven-swatch legend), one table (ten predictions), four sections.
    // Session 2 (2026-11-26 Berlin) adds section 5 from session2.json, explore3.json and check2.json: a second SVG (32 titled bars,
    // the yearly share of silent rises 1994-2025), a second table (nine predictions); five sections.
    path: 'projects/the-lowest-code/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        rects: s[0] ? s[0].querySelectorAll('rect').length : 0,
        bars: s[1] ? s[1].querySelectorAll('rect title').length : 0,
        trs: document.querySelectorAll('main table tr').length,
        sections: document.querySelectorAll('main h2').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 2 && r.rects === 2063 && r.bars === 32 && r.trs === 21 && r.sections === 5 && r.fits && r.min_font >= 11,
  },
  {
    // project 26, session 1 (2026-11-21 Berlin): the study page "Counted as One", built by projects/counted-as-one/build.py from
    // session1.json, session1-per.json.gz, check1.json, explore1.json and explore1b.json; one SVG (770 titled squares binning
    // 12,007 overflows by hours and counted spills, one dashed trigger line, three marked overflows), one table (ten predictions),
    // four sections.
    // Session 2 (2026-11-23 Berlin) adds section 5 from session2.json, check2.json, explore2.json and explore2b.json: a second SVG
    // (three rows of daily discharge hours, 947 bars, one shaded bathing season), two more tables (the nineteen
    // bathing-named long overflows under the trigger; nine predictions); five sections.
    path: 'projects/counted-as-one/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        bins: s[0] ? s[0].querySelectorAll('rect.bn').length : 0,
        marks: s[0] ? s[0].querySelectorAll('circle.mk').length : 0,
        trigger: s[0] ? s[0].querySelectorAll('line.tg').length : 0,
        days: s[1] ? s[1].querySelectorAll('rect.db').length : 0,
        season: s[1] ? s[1].querySelectorAll('rect.ss').length : 0,
        trs: document.querySelectorAll('main table tr').length,
        sections: document.querySelectorAll('main h2').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 2 && r.bins === 770 && r.marks === 3 && r.trigger === 1 && r.days === 947 && r.season === 1 && r.trs === 41 && r.sections === 5 && r.fits && r.min_font >= 11,
  },
  {
    // project 25, session 1 (2026-11-18 Berlin): the study page "Before the Report", built by projects/before-the-report/build.py
    // from session1.json, check1.json and explore1.json; one SVG (three panels, six polylines: Class I and Class II per centre,
    // 15 report years each, 90 titled dots), two tables (centre by class; ten predictions), four sections.
    // Session 2 (2026-11-19 Berlin) adds section 5 from session2.json and check2.json: a second SVG (nine stacked bars, one per
    // centre and class, 34 titled segments for the non-empty notice groups), one more table (ten predictions); five sections.
    path: 'projects/before-the-report/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        lines: s[0] ? s[0].querySelectorAll('polyline').length : 0,
        dots: s[0] ? s[0].querySelectorAll('circle').length : 0,
        segs: s[1] ? s[1].querySelectorAll('rect').length : 0,
        tables: document.querySelectorAll('main table').length,
        trs: document.querySelectorAll('main table tr').length,
        sections: document.querySelectorAll('main h2').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 2 && r.lines === 6 && r.dots === 90 && r.segs === 34 && r.tables === 3 && r.trs === 27 && r.sections === 5 && r.fits && r.min_font >= 11,
  },
  {
    // project 24, session 1 (2026-11-11 Berlin): the study page "First Terms", built by projects/first-terms/build.py from
    // session1.json, check1.json and explore1.json; one SVG (42 titled bars: identifying lengths 1-40, 41+, and one red bar for the
    // never parted), two tables (six six-term beginnings; eleven predictions), six sections.
    // Session 2 (2026-11-13 Berlin) adds section 6 from session2.json, check2.json, explore2.json and explore2c.json: a second SVG
    // (three curves, M, B and L, with twelve titled dots), two more tables (eight known sequences; eleven more predictions); seven sections.
    // Session 3 (2026-11-15 Berlin) adds section 7 from session3.json, check3.json and explore3.json: a third SVG (seven titled bars,
    // the share never found alone by how often other entries name a sequence), two more tables (eight most-held entries; eleven more
    // predictions); eight sections.
    path: 'projects/first-terms/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        bars: s[0] ? s[0].querySelectorAll('rect').length : 0,
        never: s[0] ? s[0].querySelectorAll('rect.np').length : 0,
        curves: s[1] ? s[1].querySelectorAll('polyline').length : 0,
        dots: s[1] ? s[1].querySelectorAll('circle').length : 0,
        named: s[2] ? s[2].querySelectorAll('rect.np').length : 0,
        tables: document.querySelectorAll('main table').length,
        trs: document.querySelectorAll('main table tr').length,
        sections: document.querySelectorAll('main h2').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 3 && r.bars === 42 && r.never === 1 && r.curves === 3 && r.dots === 12 && r.named === 7 && r.tables === 6 && r.trs === 61 && r.sections === 8 && r.fits && r.min_font >= 11,
  },
  {
    // project 23, session 1 (2026-11-07 Berlin): the study page "Notice", built by projects/notice/build.py from session1.json,
    // explore1.json, explore1b.json, explore1c.json and check1.json; one SVG (581 titled dots: changes of offset 1997-2026 known less
    // than a year ahead or late by less than a year), one table (30 years), eleven predictions, six sections.
    // Session 2 (2026-11-09 Berlin) adds section 7 from session2.json and check2.json: a second SVG (505 titled bars, one per stretch
    // in which the newest release showed a region an offset the final release says was wrong; 144 of them news), three kinds listed,
    // eleven more predictions; seven sections.
    // Session 3 (2026-11-10 Berlin) adds section 8 from session3.json, check3.json and check3b.json: eleven more predictions, no
    // figure (the figure is the work's); eight sections.
    path: 'projects/notice/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        dots: s[0] ? s[0].querySelectorAll('circle').length : 0,
        late_news: s[0] ? s[0].querySelectorAll('circle.nw').length : 0,
        bars: s[1] ? s[1].querySelectorAll('rect').length : 0,
        bars_news: s[1] ? s[1].querySelectorAll('rect.nw').length : 0,
        trs: document.querySelectorAll('main table tbody tr').length,
        preds: document.querySelectorAll('ul.pr li').length,
        sections: document.querySelectorAll('h2[id]').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 2 && r.dots === 581 && r.late_news === 114 && r.bars === 505 && r.bars_news === 144 && r.trs === 30 && r.preds === 39 && r.sections === 8 && r.fits && r.min_font >= 11,
  },
  {
    // project 22, session 3 (2026-11-06 Berlin): the work The Court Still Sits, built by works/the-court-still-sits/build.py from
    // projects/standing/session3.json; one canvas (a dot per changed verdict, by year of the name and interval between issues), one
    // table (six intervals + the sum). Play is pressed (the rows must drop to fewer than six), the record switch is turned on (more dots,
    // mode 'record'), a year is clicked (the info line names it). 27,423 dots at rest, 41,605 with the re-descriptions (the six and
    // ten changes on names with no readable year cannot be placed and are not drawn). dataset.dots counts the names represented;
    // a re-description column deeper than 200 is drawn to 200 and its number written beside it.
    path: 'works/the-court-still-sits/index.html',
    probe: async () => {
      const cv = document.getElementById('court');
      const rest = +cv.dataset.dots;
      document.getElementById('play').click();
      await new Promise((r) => setTimeout(r, 300));
      const playing_rows = +cv.dataset.rows;
      await new Promise((r) => setTimeout(r, 7000));
      const after_play = +cv.dataset.dots;
      document.getElementById('mode').click();
      const record = +cv.dataset.dots;
      const b = cv.getBoundingClientRect();
      cv.dispatchEvent(new MouseEvent('click', { bubbles: true, clientX: b.left + b.width * 0.5, clientY: b.top + 40 }));
      return {
        rest_dots: rest, playing_rows, after_play, record_dots: record, mode: cv.dataset.mode,
        trs: document.querySelectorAll('table tbody tr').length,
        info: /species names published that year/.test(document.getElementById('info').textContent),
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.rest_dots === 27423 && r.playing_rows < 6 && r.after_play === 27423 && r.record_dots === 41605 && r.mode === 'record' && r.trs === 7 && r.info && r.fits && r.min_font >= 11,
  },
  {
    // project 23, session 3 (2026-11-10 Berlin): the work The Hours Shown Wrong, built by works/the-hours-shown-wrong/build.py from
    // projects/notice/session2.json (the 505 episodes) and session3.json (the hidden curve, by-year counts); two canvases (505 lines
    // by time lived and date set right; the hidden curve), one table (30 years + the sum). At rest every line is drawn and nothing is
    // hidden; the slider is set to 2012-08-01 (the registered count's peak: 423,411 hidden region-hours, drawn faint); Play is pressed
    // (fewer lines while it runs); a point on the Vostok line is hovered (the info line names it).
    path: 'works/the-hours-shown-wrong/index.html',
    probe: async () => {
      const cv = document.getElementById('map'), sl = document.getElementById('t');
      const rest = { lines: +cv.dataset.lines, faint: +cv.dataset.faint, hidden: +cv.dataset.hidden };
      sl.value = Date.UTC(2012, 7, 1) / 1000; sl.dispatchEvent(new Event('input'));
      const peak = { lines: +cv.dataset.lines, faint: +cv.dataset.faint, hidden: +cv.dataset.hidden };
      sl.value = sl.max; sl.dispatchEvent(new Event('input'));
      const b = cv.getBoundingClientRect(), W = b.width;
      const X0 = Date.UTC(1997, 0, 1) / 1000, X1 = Date.UTC(2027, 0, 1) / 1000;
      const sx = (t) => 44 + (t - X0) / (X1 - X0) * (W - 54), sy = (t) => W - 30 - (t - X0) / (X1 - X0) * (W - 40);
      const tm = Date.UTC(2010, 0, 1) / 1000, ty = Date.UTC(2023, 11, 21) / 1000;
      cv.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, clientX: b.left + sx(tm), clientY: b.top + sy(ty) }));
      const info = /Antarctica\/Vostok/.test(document.getElementById('info').textContent);
      document.getElementById('play').click();
      await new Promise((r) => setTimeout(r, 600));
      const playing = +cv.dataset.lines;
      return {
        rest, peak, playing, info,
        trs: document.querySelectorAll('table tbody tr').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.rest.lines === 505 && r.rest.faint === 0 && r.rest.hidden === 0 && r.peak.hidden === 423411 && r.peak.faint > 0 &&
      r.peak.lines < 505 && r.playing < 505 && r.info && r.trs === 31 && r.fits && r.min_font >= 11,
  },
  {
    // project 24, session 4 (2026-11-17 Berlin): the work Never the Only Answer, built by works/never-the-only-answer/build.py from
    // the data file of projects/first-terms/build4.py (data/entries.json, data/h-NN.json). On arrival the box types A146968's run
    // (4, 5, 7) and answers (registered P8: the opening entry's answers appear); then 4, 5, 7 is submitted by hand (the count from the
    // data: holders + 1, with the asked-for entry marked); then the Fibonacci numbers from the row (2 answers, the asked-for
    // one marked and on the first page; Brocard's is beyond the first 200, so it is unmarked there); then 1, 2, 3, 99999 (the "not in this box" line).
    path: 'works/never-the-only-answer/index.html',
    probe: async () => {
      const wait = async (f) => { for (let i = 0; i < 80 && !f(); i++) await new Promise((r) => setTimeout(r, 100)); return f(); };
      const count = () => document.getElementById('count').textContent;
      const opened = await wait(() => /answers/.test(count()));
      const opening = { count: count(), rows: document.querySelectorAll('#res li').length };
      const E = await (await fetch('data/entries.json')).json();
      const broc = E.find((e) => e[0] === 'A146968');
      const q = document.getElementById('q'), f = document.getElementById('f');
      q.value = '4, 5, 7'; f.requestSubmit();
      await wait(() => document.querySelectorAll('#res li').length > 0);
      const typed = { count: count(), rows: document.querySelectorAll('#res li').length, self: document.querySelectorAll('#res li.self').length,
        marks: document.querySelectorAll('#res mark').length };
      document.querySelector('.ask button[data-a="A000045"]').click();
      await wait(() => /^2 answers/.test(count()));
      const fib = { count: count(), rows: document.querySelectorAll('#res li').length, self: document.querySelectorAll('#res li.self').length };
      q.value = '1, 2, 3, 99999'; f.requestSubmit();
      await wait(() => /Not in this box/.test(count()));
      return {
        opened, opening, typed, fib, expect: (broc[3] + 1).toLocaleString('en-US'),
        notin: /Not in this box/.test(count()), rows_after: document.querySelectorAll('#res li').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.opened && r.opening.rows === 200 && r.typed.count.startsWith(r.expect + ' answers') && r.typed.rows === 200 &&
      r.typed.self === 0 && /number \d/.test(r.typed.count) && r.typed.marks === 200 &&
      r.fib.rows === 2 && r.fib.self === 1 && r.notin && r.rows_after === 0 && r.fits && r.min_font >= 11,
  },
  {
    // project 25, session 3 (2026-11-20 Berlin): the work Not Yet on the List, built by works/not-yet-on-the-list/build.py from the
    // data file of projects/before-the-report/build3.py. On arrival the large number is the last year's first day from data.json;
    // played silently for about two seconds it advances and still equals the data's count for the day shown; the year 2013 then opens
    // at its own first day's count (registered P10).
    path: 'works/not-yet-on-the-list/index.html',
    probe: async () => {
      const wait = async (f) => { for (let i = 0; i < 80 && !f(); i++) await new Promise((r) => setTimeout(r, 100)); return f(); };
      const n = () => parseInt(document.getElementById('n').textContent.replace(/,/g, ''), 10);
      await wait(() => !isNaN(n()));
      const D = await (await fetch('data.json')).json();
      const last = String(D.years[D.years.length - 1]);
      const first = n();
      document.getElementById('quiet').click();
      await new Promise((r) => setTimeout(r, 2200));
      document.getElementById('quiet').click();
      const m = document.getElementById('day').textContent.match(/(\d+) (\w+) (\d{4})/);
      const shown = new Date(`${m[1]} ${m[2]} ${m[3]} UTC`);
      const di = Math.round((shown - Date.UTC(+m[3], 0, 1)) / 86400000);
      const played = { di, n: n(), expect: D.backlog[last][di] };
      const sel = document.getElementById('year'); sel.value = '2013'; sel.dispatchEvent(new Event('change'));
      const y13 = n();
      return { first, expect_first: D.backlog[last][0], played, y13, expect13: D.backlog['2013'][0], rows: D.rows.length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))) };
    },
    ok: (r) => r.first === r.expect_first && r.played.di >= 1 && r.played.n === r.played.expect && r.y13 === r.expect13 &&
      r.rows === 27891 && r.fits && r.min_font >= 11,
  },
  {
    // project 26, session 3 (2026-11-24 Berlin): the work Out of Season, built by works/out-of-season/build.py from the data file of
    // projects/counted-as-one/build4.py. 206 calendars on the wall; the large calendar opens on the 206 together; choosing one
    // calendar opens it with as many dots as its count in data.json, and choosing it again returns to all (registered P10).
    path: 'works/out-of-season/index.html',
    probe: async () => {
      const wait = async (f) => { for (let i = 0; i < 80 && !f(); i++) await new Promise((r) => setTimeout(r, 100)); return f(); };
      await wait(() => document.querySelectorAll('.cal').length > 0);
      const D = await (await fetch('data.json')).json();
      const cals = document.querySelectorAll('.cal');
      const title0 = document.getElementById('bigtitle').textContent;
      const o = D.overflows[40];
      cals[40].click();
      const sub = document.getElementById('bigsub').textContent;
      const opened = { title: document.getElementById('bigtitle').textContent.endsWith(o.id),
        dots: (sub.match(/\((\d+) dots\)/) || [])[1], count: o.count, starts: o.starts.length };
      cals[40].click();
      return { cals: cals.length, rows: D.overflows.length, title0, opened, back: document.getElementById('bigtitle').textContent,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p')].map((e) => parseFloat(getComputedStyle(e).fontSize))) };
    },
    ok: (r) => r.cals === 206 && r.rows === 206 && r.title0 === 'All 206 together' && r.opened.title &&
      +r.opened.dots === r.opened.count && r.opened.starts === r.opened.count && r.back === 'All 206 together' && r.fits && r.min_font >= 11,
  },
  {
    // project 28, session 1 (2026-12-11 Berlin): the study page "Who Holds the Pump", built by projects/who-holds-the-pump/build.py
    // from session1.json, explore1.json and check1.json; five SVG panels (205 titled bars, one dashed line each), two tables (five
    // cells; ten predictions), five sections.
    // Session 2 (2026-12-11 Berlin, second wake): two more panels -- the designated-occupation floor by year (54 titled points:
    // operator filter 2000-2015, operator monitor 2016-2026, inspector 2000-2026) and the matched mine-years (27 years x 2 titled
    // bars); a third table (ten predictions); six sections.
    path: 'projects/who-holds-the-pump/index.html',
    probe: () => {
      const s = document.querySelectorAll('svg.ch');
      return {
        svgs: s.length,
        bars: [...s].reduce((a, e) => a + e.querySelectorAll('rect title').length, 0),
        points: document.querySelectorAll('#floorchart circle title').length,
        trs: document.querySelectorAll('main table tr').length,
        sections: document.querySelectorAll('main h2').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
      };
    },
    ok: (r) => r.svgs === 7 && r.bars === 259 && r.points === 54 && r.trs === 28 && r.sections === 6 && r.fits && r.min_font >= 11,
  },
  {
    // project 27, session 3 (2026-11-27 Berlin): the work Set Aside, built by works/set-aside/build.py; data.json by
    // projects/the-lowest-code/build5.py. One canvas field of 6,611 strokes; clicking the field opens one bridge's line and names its
    // structure number; "next rise" moves to the following stroke (registered P9).
    path: 'works/set-aside/index.html',
    probe: async () => {
      const wait = async (f) => { for (let i = 0; i < 80 && !f(); i++) await new Promise((r) => setTimeout(r, 100)); return f(); };
      const F = document.getElementById('field');
      await wait(() => F.width !== 1200 || F.height !== 560);
      const D = await (await fetch('data.json')).json();
      const r = F.getBoundingClientRect();
      F.dispatchEvent(new MouseEvent('click', { clientX: r.left + r.width * 0.3, clientY: r.top + r.height * 0.45, bubbles: true }));
      const t1 = document.getElementById('btitle').textContent;
      document.getElementById('next').click();
      const t2 = document.getElementById('btitle').textContent;
      const bridges = new Set(D.bridges);
      const id1 = (t1.match(/^Structure (\S+),/) || [])[1], id2 = (t2.match(/^Structure (\S+),/) || [])[1];
      return { strokes: D.strokes.length, bridges: D.bridges.length, lines33: D.lines.every((l) => l.length === 33),
        ok1: bridges.has(id1), ok2: bridges.has(id2), moved: t1 !== t2,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('.notes p, .lead, .bridge p')].map((e) => parseFloat(getComputedStyle(e).fontSize))) };
    },
    ok: (r) => r.strokes === 6611 && r.bridges === 5466 && r.lines33 && r.ok1 && r.ok2 && r.moved && r.fits && r.min_font >= 11,
  },
  {
    // project 28, session 3 (2026-12-17 Berlin): the work Least Expected, built by works/least-expected/build.py; data inlined from
    // data.json (projects/who-holds-the-pump/build3.py). 26 years x 2 squares x 100 discs; the switch to "everything" moves the open
    // rings (registered P9).
    path: 'works/least-expected/index.html',
    probe: async () => {
      const rings = () => [...document.querySelectorAll('#years circle')].filter((c) => c.getAttribute('stroke-opacity') === '1').length;
      const n = document.querySelectorAll('#years circle').length, sq = document.querySelectorAll('#years svg').length;
      const same = rings();
      document.getElementById('b-all').click();
      const all = rings(), pressed = document.getElementById('b-all').getAttribute('aria-pressed');
      document.getElementById('b-same').click();
      return { n, sq, same, all, pressed, back: rings(),
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('.notes p, .lead')].map((e) => parseFloat(getComputedStyle(e).fontSize))) };
    },
    ok: (r) => r.n === 5200 && r.sq === 52 && r.same > 0 && r.all > r.same && r.pressed === 'true' && r.back === r.same && r.fits && r.min_font >= 11,
  },
  {
    // project 29, session 1 (2026-12-23 Berlin): the study page "As Perceived", built by projects/as-perceived/build.py from session1.json,
    // explore1.json, explore1b.json and check1.json. Eighteen phrases with twenty written words each; two SVG figures with titled marks
    // (34 forces; 391 force-years); two tables (ten predictions; the closed table of counts); six sections. Session 2 (2026-12-24): one more
    // SVG figure (six questions, two dots and two ticks each, all titled), a table of eleven predictions, two more sections.
    path: 'projects/as-perceived/index.html',
    probe: () => ({
      phrases: document.querySelectorAll('li.ph').length,
      words: document.querySelectorAll('.wrote span').length,
      forces: document.querySelectorAll('#forces circle title').length,
      years: document.querySelectorAll('#silence circle title').length,
      dots: document.querySelectorAll('#steps circle title').length,
      ticks: document.querySelectorAll('#steps line title').length,
      trs: document.querySelectorAll('main table tr').length,
      sections: document.querySelectorAll('main h2').length,
      fits: document.documentElement.scrollWidth <= innerWidth,
      min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
    }),
    ok: (r) => r.phrases === 18 && r.words === 360 && r.forces === 34 && r.years === 391 && r.dots === 12 && r.ticks === 12 && r.trs === 42 && r.sections === 8 && r.fits && r.min_font >= 11,
  },
  {
    // project 29, session 3 (2026-12-24 Berlin): the work If Different, built by works/if-different/build.py; data inlined from data.json
    // (projects/as-perceived/count3.py). Thirty painted lines at a time; nineteen answers; choosing one holds the left side still; Stop reads
    // the front line out. walk: ten walks of a thousand lines drawn by the page's own code, against the record's share (registered P9).
    path: 'works/if-different/index.html',
    probe: async () => {
      const wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), lines = () => [...document.querySelectorAll('#track .ln')];
      const n = lines().length, buttons = document.querySelectorAll('#list button').length, trs = document.querySelectorAll('#tab tbody tr').length;
      const shares = Array.from({ length: 10 }, (_, i) => walk(i + 1, 1000)), drawn = shares.reduce((a, b) => a + b) / 10;
      const record = D.lines.filter(same).reduce((a, l) => a + l[4], 0) / D.lines.reduce((a, l) => a + l[4], 0);
      document.querySelector('#list button[data-a="4"]').click();
      const held = lines().every((e) => e.querySelector('.l').textContent === 'White and BlackCaribbean');
      document.querySelector('#list button[data-a="18"]').click();
      const empty = lines().every((e) => e.querySelector('.l').textContent === '') && lines().some((e) => e.querySelector('.r').textContent !== '');
      document.getElementById('all').click(); document.getElementById('stop').click(); await wait(2500);
      const read = /searches in the record read like this one/.test(document.getElementById('s2').textContent), at = document.querySelectorAll('.ln.front').length;
      document.getElementById('stop').click();
      return { n, buttons, trs, held, empty, read, at, drawn, record, near: Math.abs(drawn - record) <= 0.015,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('.in p, .in td, .ln small')].map((e) => parseFloat(getComputedStyle(e).fontSize))) };
    },
    ok: (r) => r.n === 30 && r.buttons === 19 && r.trs === 19 && r.held && r.empty && r.read && r.at === 1 && r.near && r.fits && r.min_font >= 11,
  },
  {
    // project 30, sessions 1 to 3 (2026-12-24 Berlin): the study page "Taken Back", built by projects/taken-back/build.py from the results of all three.
    // The two sentences of the opening; five SVG figures (two curves by quarter hours; seven kinds of danger, two dots each; a bar of three parts; 341 orders,
    // a dark and a light line each; 21 marks for corrections within the hour, Hawaii's thick); five sentences from cancels; five tables, two of them folded; eleven sections.
    path: 'projects/taken-back/index.html',
    probe: () => ({
      messages: document.querySelectorAll('.msg').length,
      curves: document.querySelectorAll('#curve path').length,
      dots: document.querySelectorAll('#haz .dot').length,
      parts: document.querySelectorAll('#bar rect').length,
      on: document.querySelectorAll('#orders .on').length,
      off: document.querySelectorAll('#orders .off').length,
      marks: document.querySelectorAll('#strip .tick').length,
      hawaii: document.querySelectorAll('#strip .tick.h').length,
      sentences: document.querySelectorAll('#sentences li').length,
      trs: document.querySelectorAll('main table tr').length,
      sections: document.querySelectorAll('main h2').length,
      fits: document.documentElement.scrollWidth <= innerWidth,
      min_font: Math.min(...[...document.querySelectorAll('main p, main li')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
    }),
    ok: (r) => r.messages === 2 && r.curves === 2 && r.dots === 14 && r.parts === 3 && r.on === 341 && r.off === 341 && r.marks === 21 && r.hawaii === 1 && r.sentences === 5 && r.trs === 47 && r.sections === 11 && r.fits && r.min_font >= 11,
  },
  {
    // project 31, session 1 (2026-12-24 Berlin): the study page "In a Timely Manner", built by projects/in-a-timely-manner/build.py.
    // A hundred doors, 40 lit at 60 minutes; one light switched off: 39 lit, still 40 people waiting; after two hours 13; in the state of the logs no count of people.
    // One figure of bars, told above and recorded below; four quoted sentences; thirteen predictions; nine sections.
    path: 'projects/in-a-timely-manner/index.html',
    probe: () => {
      const lit = () => document.querySelectorAll('.d.on').length, out = () => document.getElementById('out').textContent, t = document.getElementById('t');
      const doors = document.querySelectorAll('.d').length, first = lit(); document.getElementById('dark').click(); const off = lit(), said = out();
      t.value = 120; t.dispatchEvent(new Event('input')); const late = lit(); t.value = 60; t.dispatchEvent(new Event('input'));
      document.getElementById('ml').click(); const log = lit(), logSaid = out(); document.getElementById('mt').click();
      return { doors, first, off, said, late, log, logSaid, up: document.querySelectorAll('#mirror .up').length, dn: document.querySelectorAll('#mirror .dn').length,
        quotes: document.querySelectorAll('.said li').length, trs: document.querySelectorAll('#p1 tr').length, sections: document.querySelectorAll('main h2').length,
        fits: document.documentElement.scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, main li, main td')].map((e) => parseFloat(getComputedStyle(e).fontSize))) };
    },
    ok: (r) => r.doors === 100 && r.first === 40 && r.off === 39 && /40 people are still waiting/.test(r.said) && r.late === 13 && r.log === 16 && !/people/.test(r.logSaid) && r.up > 80 && r.dn > 100 && r.quotes === 4 && r.trs === 14 && r.sections === 9 && r.fits && r.min_font >= 11,
  },
  {
    // project 30, session 3 (2026-12-24 Berlin): the work Until Somebody Says So, built by works/until-somebody-says-so/build.py. Twelve orders.
    // For each: a minute before the word the door shows that nobody has said it, a minute after it the word itself, letter for letter from the page's data;
    // at the end of the wait the phone lights up or stays dark. drawn: the canvas is not one flat colour, the pictures of the room have loaded.
    path: 'works/until-somebody-says-so/index.html',
    probe: async () => {
      const wait = (ms) => new Promise((ok) => setTimeout(ok, ms)), R = window.room, word = document.querySelector('#word p'), say = document.getElementById('say');
      const first = document.querySelector('#intro p').textContent, canvas = !document.getElementById('gl').hidden;
      const text = (o) => o.replaceAll('\u2588', ''); let early = 0, late = 0, lit = 0, dark = 0, inDoor = 0;
      for (let n = 0; n < R.O.length; n++) {
        const o = R.O[n];
        R.go(n, o.min - 1); R.open(); if (word.textContent === 'Nobody has said it yet.') early++;
        R.go(n, o.min + 1); R.open(); if (word.textContent === text(o.word)) late++;
        const p = word.parentElement; if (word.scrollHeight <= p.clientHeight + 1 && word.scrollWidth <= p.clientWidth + 1) inDoor++;
        R.go(n, o.min + (o.next ? o.next[0] * 1440 : 70 * 1440) + 1); await wait(120);
        if (o.next ? /lights up/.test(say.textContent) : /still dark/.test(say.textContent)) o.next ? lit++ : dark++;
      }
      return { first, canvas, orders: R.O.length, early, late, inDoor, lit, dark, doors: document.querySelectorAll('#doors button[aria-label]').length, listed: document.querySelectorAll('main ol.tw > li').length,
        fits: document.documentElement.scrollWidth <= innerWidth, bar: document.getElementById('bar').scrollWidth <= innerWidth,
        min_font: Math.min(...[...document.querySelectorAll('main p, #say, #intro p, #order p')].map((e) => parseFloat(getComputedStyle(e).fontSize))) };
    },
    ok: (r) => r.first === 'No warning is in force.' && r.canvas && r.orders === 12 && r.early === 12 && r.late === 12 && r.inDoor === 12 && r.lit === 7 && r.dark === 5 && r.doors === 12 && r.listed === 12 && r.fits && r.bar && r.min_font >= 11,
  },
];

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM || '/opt/pw-browsers/chromium',
    // 2026-09-18 (night 29): this session's pre-installed chromium build has
    // dropped "old" headless, which this playwright version still requests by
    // default against an executablePath override; explicit --headless=new
    // (a later flag overrides an earlier one) launches on both old and new
    // builds and is a no-op where the default already is "new". First found
    // and fixed the same way on an orphaned branch, night 27 by another
    // session's numbering (claude/fervent-hamilton-ym8pey, commit fbd271c,
    // pull request #2) that never reached main — verified independently in
    // this session's own container before porting (nights/55-twenty-ninth-night.md).
    args: ['--headless=new'],
  });
  let failed = false;
  for (const [width, height] of [[1440, 900], [390, 844]]) {
    for (const p of PAGES) {
      const page = await browser.newPage({ viewport: { width, height } });
      const errors = [];
      page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
      page.on('console', (m) => {
        if (m.type() === 'error') errors.push('console: ' + m.text());
      });
      if (process.env.ROOT) {
        // 2026-11-24 (night 118): server-free mode. A local static server was refused in this session's container; with ROOT set
        // (the repository root on disk) every request under BASE is answered from the file it names, so the same probes run.
        const fs = require('fs'), path = require('path');
        const types = { '.html': 'text/html', '.json': 'application/json', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.mp3': 'audio/mpeg' };
        await page.route(`${BASE}/**`, (r) => {
          let f = path.join(process.env.ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
          if (f.endsWith('/')) f += 'index.html';
          if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({ status: 404, body: '' });
          r.fulfill({ status: 200, contentType: types[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f) });
        });
      }
      await page.goto(`${BASE}/${p.path}`, { waitUntil: 'networkidle' });
      await page.waitForTimeout(400);
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth > document.documentElement.clientWidth
      );
      const counts = await page.evaluate(p.probe);
      const structOk = p.ok ? p.ok(counts) : true;
      const bad = errors.length > 0 || overflow || !structOk;
      if (bad) failed = true;
      console.log(
        `${bad ? 'FAIL' : 'ok  '} ${width}x${height} ${p.path}: ` +
          `errors=${errors.length} overflow=${overflow} ${JSON.stringify(counts)}`
      );
      errors.forEach((e) => console.log('     ', e));
      await page.close();
    }
  }
  await browser.close();
  process.exit(failed ? 1 : 0);
})();

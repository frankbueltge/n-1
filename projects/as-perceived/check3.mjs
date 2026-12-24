// Project 29, session 3: the registered check with a second tool. JavaScript, own CSV reader, own rules for phrases and values, written after count3.py had run, no code shared with it.
// Usage: node check3.mjs <folder of force/YYYY-MM.csv>. Compares with ../../works/if-different/data.json; writes check3.json. Fifty figures (SESSION3.md).
import fs from 'node:fs';
import path from 'node:path';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
function* rows(text) {
  const re = /("(?:[^"]|"")*"|[^,\r\n]*)(,|\r?\n|$)/y;
  let row = []; re.lastIndex = text.charCodeAt(0) === 0xfeff ? 1 : 0;
  while (re.lastIndex < text.length) {
    const m = re.exec(text); row.push(m[1].startsWith('"') ? m[1].slice(1, -1).replaceAll('""', '"') : m[1]);
    if (m[2] !== ',') { yield row; row = []; }
  }
}
function said(s) {                                                  // the answer, by its own last words
  if (s === '' || /not stated/i.test(s)) return '';
  const t = s.replace(/ \([A-Z]\d\)$/, ''), last = t.slice(t.indexOf(' - ') + 3);
  if (/^(English|White British)/.test(last)) return 'White/British';
  if (/^(White )?Irish$/.test(last)) return 'White/Irish';
  if (/^Gypsy/.test(last)) return 'White/Gypsy or Irish Traveller';
  if (/^White and /.test(last)) return 'Mixed/' + last;
  if (last === 'Chinese') return 'Asian/Chinese';
  if (/^Any other/i.test(last)) {
    const g = /^Chinese or other/.test(t) ? 'Other' : t.match(/^[A-Za-z]+/)[0];
    return g + '/any other ' + (g === 'Other' ? 'ethnic group' : g + ' background');
  }
  return t.match(/^[A-Za-z]+/)[0] + '/' + last;                      // Indian, Pakistani, Bangladeshi, African, Caribbean, Arab
}
const why = (o) => o === '' || /unavailable/i.test(o) ? 'none' : /drugs/i.test(o) ? 'drugs' : /weapon|firearm|crossbow|threaten or harm/i.test(o) ? 'weapons' : /stolen|theft/i.test(o) ? 'theft' : 'other';
const end = (r) => r === '' ? 'none' : /no further action/i.test(r) ? 'nothing' : /arrest/i.test(r) ? 'arrest' : 'other';
if (!isMainThread) {
  const M = {};
  for (const f of workerData) {
    let h;
    for (const r of rows(fs.readFileSync(f, 'utf8'))) {
      if (!h) { h = Object.fromEntries(r.map((n, i) => [n, i])); continue; }
      if (!/^Person/.test(r[h.Type] ?? '')) continue;
      const g = (n) => r[h[n]].trim();
      const k = [said(g('Self-defined ethnicity')), g('Officer-defined ethnicity') || 'none', why(g('Object of search')), end(g('Outcome'))].join('|');
      M[k] = (M[k] ?? 0) + 1;
    }
  }
  parentPort.postMessage(M);
} else {
  const files = fs.globSync(path.join(process.argv[2], '*', '*.csv')).sort(), K = 4, T = {};
  await Promise.all(Array.from({ length: K }, (_, i) => new Promise((ok, no) => {
    const w = new Worker(fileURLToPath(import.meta.url), { workerData: files.filter((_, j) => j % K === i) });
    w.on('message', (M) => { for (const k in M) T[k] = (T[k] ?? 0) + M[k]; ok(); }); w.on('error', no);
  })));
  const D = JSON.parse(fs.readFileSync(path.join(here, '../../works/if-different/data.json'), 'utf8')), S = JSON.parse(fs.readFileSync(path.join(here, 'session3.json'), 'utf8'));
  const key = (a) => a[0] ? a.join('/') : '', out = [];
  for (const a of D.answers) {
    const mine = Object.entries(T).filter(([k]) => k.split('|')[0] === key(a)).reduce((s, [, n]) => s + n, 0);
    const theirs = S.answers[a[0] ? a.join(' - ') : 'none'].searches; out.push({ figure: 'searches, answer ' + (key(a) || 'none'), check: mine, count: theirs, equal: mine === theirs });
  }
  let x = 20261224; const rnd = () => { x = (x + 0x6d2b79f5) | 0; let t = Math.imul(x ^ (x >>> 15), 1 | x); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const pick = new Set(); while (pick.size < 30) pick.add(Math.floor(rnd() * D.lines.length));
  for (const i of pick) { const [a, w, o, r, n] = D.lines[i], k = [key(D.answers[a]), D.written[w], D.reason[o], D.outcome[r]].join('|'); out.push({ figure: 'line ' + k, check: T[k] ?? 0, count: n, equal: T[k] === n }); }
  const given = new Set(D.lines.map(([a, w, o, r]) => [key(D.answers[a]), D.written[w], D.reason[o], D.outcome[r]].join('|')));
  const held = Object.entries(T).filter(([k]) => !given.has(k)).reduce((s, [, n]) => s + n, 0); out.push({ figure: 'searches held back', check: held, count: D.held_back.searches, equal: held === D.held_back.searches });
  const eq = out.filter((q) => q.equal).length;
  fs.writeFileSync(path.join(here, 'check3.json'), JSON.stringify({ equal: eq, of: out.length, figures: out }, null, 1)); console.log(eq, 'of', out.length); console.log(out.filter((q) => !q.equal));
}

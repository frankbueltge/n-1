"""Build works/if-different/index.html (project 29, session 3) from template.html. data.json is written by projects/as-perceived/count3.py
(registered); the compared rates come from session2.json (registered, session 2). Data and typeface (IBM Plex Sans, SIL Open Font License,
surface/fonts/OFL.txt) are inlined, so the page loads nothing. Usage: python3 build.py"""
import base64, html, json, os

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..', '..')
P = os.path.join(R, 'projects', 'as-perceived')
D = json.load(open(os.path.join(H, 'data.json')))
S3 = json.load(open(os.path.join(P, 'session3.json')))
S2 = json.load(open(os.path.join(P, 'session2.json')))['same_force_year_gender_age']['black']
S1 = json.load(open(os.path.join(P, 'session1.json')))
f = '{:,}'.format
rate = lambda q, g: 100 * S2[q]['rate'][g]                                      # MX written Black, MW written White
assert abs(S2['drugs']['z']) < 3 and all(abs(S2[q]['z']) > 3 for q in ('weapons', 'theft', 'arrest'))
none = S3['answers']['none']['searches']
assert none == S1['own_none'] and D['searches'] == S1['searches_of_a_person'] == sum(l[4] for l in D['lines']) + D['held_back']['searches']
assert min(l[4] for l in D['lines']) >= 10


def row(a, name):
    c = [sum(l[4] for l in D['lines'] if l[0] == a and l[1] == w) for w in range(6)]
    n = sum(c)
    cell = lambda x: '&ndash;' if x / n < .001 else '%.1f' % (100 * x / n)
    return '<tr><td>%s</td><td>%s</td>%s</tr>' % (html.escape(name), f(n), ''.join('<td>%s</td>' % cell(x) for x in c))


rows = '\n'.join(row(i, '%s, %s' % tuple(a) if a[0] else 'nothing on record') for i, a in enumerate(D['answers']))
rep = {'{{WB}}': '%.1f' % rate('weapons', 'MX'), '{{WW}}': '%.1f' % rate('weapons', 'MW'), '{{TB}}': '%.1f' % rate('theft', 'MX'),
       '{{TW}}': '%.1f' % rate('theft', 'MW'), '{{AB}}': '%.1f' % rate('arrest', 'MX'), '{{AW}}': '%.1f' % rate('arrest', 'MW'),
       '{{NOWN}}': f(none), '{{NOWNP}}': '%.0f' % (100 * none / D['searches']), '{{ALL}}': f(D['searches']), '{{FORCES}}': str(S1['forces']),
       '{{BOTH}}': '%.0f' % (100 * S1['officer_present_where_own_given']), '{{HELD}}': f(D['held_back']['searches']), '{{DAYS}}': '%.0f' % (D['searches'] / 86400), '{{ROWS}}': rows,
       '{{FONT}}': base64.b64encode(open(os.path.join(R, 'surface', 'fonts', 'ibm-plex-sans-latin-500-normal.woff2'), 'rb').read()).decode(),
       '{{DATA}}': json.dumps(D, separators=(',', ':'), ensure_ascii=False)}
t = open(os.path.join(H, 'template.html')).read()
for k, v in rep.items():
    assert k in t, k
    t = t.replace(k, v)
assert '{{' not in t
open(os.path.join(H, 'index.html'), 'w').write(t)
print('ok, %d bytes' % len(t.encode()), {k: v for k, v in rep.items() if len(v) < 40})

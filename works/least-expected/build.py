"""Build works/least-expected/index.html (project 28, session 3) from template.html. data.json is written by
projects/who-holds-the-pump/build3.py (registered); the chance figures come from explore3.json (exploratory). Both are inlined, so the
page loads nothing from anywhere. Usage: python3 build.py"""
import json, os

H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, '..', '..', 'projects', 'who-holds-the-pump')
D = json.load(open(os.path.join(H, 'data.json')))
E = json.load(open(os.path.join(P, 'explore3.json')))
S2 = json.load(open(os.path.join(P, 'session2.json')))
c = D['cells']
yrs = [str(y) for y in D['years']]
# claims made on the page, asserted against the data
assert all(c[y]['everything']['inspector']['white'] > c[y]['everything']['operator']['white'] for y in yrs)
r = [(c[y]['same']['operator']['floor'] / c[y]['same']['operator']['n']) / (c[y]['same']['inspector']['floor'] / c[y]['same']['inspector']['n'])
     for y in yrs if int(y) <= 2010]
mon = [y for y in yrs if c[y]['same']['operator']['device'] == 'monitor']
assert mon[0] == '2016' and mon[-1] == '2025' and len(mon) == 10
mw = [c[y]['same']['operator']['white'] for y in mon]; iw = [c[y]['same']['inspector']['white'] for y in mon]
valid = sum(c[y]['everything'][h]['n'] for y in yrs for h in ('operator', 'inspector'))
chance = {y: E['years'][y]['expected_if_random'] for y in yrs}
assert all(E['years'][y]['observed'] == D['matched'][y] for y in yrs)
rep = {'{{R0010LO}}': '%.1f' % min(r), '{{R0010HI}}': '%.1f' % max(r), '{{MLO}}': str(min(mw)), '{{MHI}}': str(max(mw)),
       '{{ILO}}': str(min(iw)), '{{IHI}}': str(max(iw)), '{{ROWS}}': f"{S2['rows']:,}", '{{VALID}}': f"{valid:,}",
       '{{NIOSH}}': 'Colinet and Mischler, NIOSH, 2022',
       '{{DATA}}': json.dumps(D, separators=(',', ':')), '{{CHANCE}}': json.dumps(chance, separators=(',', ':'))}
t = open(os.path.join(H, 'template.html')).read()
for k, v in rep.items():
    t = t.replace(k, v)
assert '{{' not in t
open(os.path.join(H, 'index.html'), 'w').write(t)
print('ok', {k: v for k, v in rep.items() if k not in ('{{DATA}}', '{{CHANCE}}')})

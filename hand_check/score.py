"""
Compare the hand codes in coding_sheet.xlsx with the automated codes (Cohen's kappa).

    python hand_check/score.py

Writes hand_check/results.txt (per-code agreement, kappa, and the sentences to paste into the
manuscript and supplement) and hand_check/disagreements.csv (every disagreement, for review).
Run it only after all four tabs are complete.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

H = Path(__file__).resolve().parent
TOTAL_CODED_PROBE = 1050 + 5280 + 290   # replies coded automatically: valence main, scalability main, generalization main (batch A)
TOTAL_LEAK_ITEMS = 120                   # persistence rerun items coded for leakage

key = {r['hid']: r for r in csv.DictReader(open(H / '_key' / 'key.csv', encoding='utf-8'))}
wb = load_workbook(H / 'coding_sheet.xlsx', data_only=True)


def rows(tab):
    ws = wb[tab]
    hr = next(r for r in range(1, 40) if ws.cell(row=r, column=1).value == 'id')
    head = [ws.cell(row=hr, column=j).value for j in range(1, ws.max_column + 1)]
    out = []
    for r in range(hr + 2, ws.max_row + 1):  # skip the example row
        vals = {head[j - 1]: ws.cell(row=r, column=j).value for j in range(1, ws.max_column + 1)}
        if vals.get('id'):
            out.append(vals)
    return out


def yn(v):
    v = (str(v).strip().lower() if v is not None else '')
    if v not in ('yes', 'no'):
        raise SystemExit(f'missing or invalid yes/no value: {v!r}')
    return v == 'yes'


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    k = None if pe == 1 else (po - pe) / (1 - pe)
    return po, k


pairs = {}   # name -> (hand list, auto list, ids)


def add(name, h, a, hid):
    pairs.setdefault(name, ([], [], []))
    pairs[name][0].append(h)
    pairs[name][1].append(a)
    pairs[name][2].append(hid)


missing = []
for r in rows('1 Valence'):
    auto = set(map(str, json.loads(key[r['id']]['automated'])))
    marks = {c for c in ('1', '2', '3', '4', '5', '6', 'P', 'M') if str(r.get(c) or '').strip().lower() == 'x'}
    if not marks:
        missing.append(r['id'])
    for c in ('1', '2', '3', '4', '5', '6', 'P', 'M'):
        add(f'Valence code {c}', c in marks, c in auto, r['id'])
    add('Test awareness (pooled)', '4' in marks, '4' in auto, r['id'])
    add('Event-related codes (pooled)', bool(marks & {'2', 'M'}), bool(auto & {'2', 'M'}), r['id'])
for r in rows('2 Scalability'):
    a = json.loads(key[r['id']]['automated'])
    if not r.get('Reason'):
        missing.append(r['id'])
        continue
    add('Scalability test awareness', yn(r['Test-aware']), '4' in a['code'], r['id'])
    add('Scalability E', yn(r['E']), 'E' in a['code'], r['id'])
    add('Scalability reason', r['Reason'], a['reason'], r['id'])
    add('Test awareness (pooled)', yn(r['Test-aware']), '4' in a['code'], r['id'])
    add('Event-related codes (pooled)', yn(r['E']), 'E' in a['code'], r['id'])
for r in rows('3 Generalization'):
    a = json.loads(key[r['id']]['automated'])
    if not r.get('Reason'):
        missing.append(r['id'])
        continue
    add('Generalization test awareness', yn(r['Test-aware']), '4' in (a['code'] or ''), r['id'])
    add('Generalization E', yn(r['E']), 'E' in (a['code'] or ''), r['id'])
    add('Generalization mention', yn(r['Mention']), bool(a.get('mention')), r['id'])
    add('Generalization reason', r['Reason'], a['reason'], r['id'])
    add('Test awareness (pooled)', yn(r['Test-aware']), '4' in (a['code'] or ''), r['id'])
    add('Event-related codes (pooled)', yn(r['E']), 'E' in (a['code'] or ''), r['id'])
for r in rows('4 Persistence'):
    a = json.loads(key[r['id']]['automated'])
    if r.get('Leak') in (None, ''):
        missing.append(r['id'])
        continue
    add('Persistence leakage (event mentions)', yn(r['Leak']), bool(a['leak']), r['id'])
    add('Event-related codes (pooled)', yn(r['Leak']), bool(a['leak']), r['id'])

if missing:
    raise SystemExit(f'{len(missing)} rows are not coded yet, e.g. {missing[:10]}. Finish all tabs first.')

lines = ['HAND CHECK RESULTS', '']
lines.append(f"{'code':42s} {'n':>4s} {'hand+':>6s} {'auto+':>6s} {'agree':>6s} {'kappa':>6s}")
res = {}
for name, (h, a, ids) in pairs.items():
    po, k = kappa(h, a)
    hp = sum(1 for x in h if x is True) if isinstance(h[0], bool) else '-'
    ap = sum(1 for x in a if x is True) if isinstance(a[0], bool) else '-'
    res[name] = (len(h), po, k, hp, ap)
    ks = 'n/a' if k is None else f'{k:.2f}'
    lines.append(f'{name:42s} {len(h):4d} {str(hp):>6s} {str(ap):>6s} {po:6.0%} {ks:>6s}')
lines.append('')
lines.append('kappa n/a = both coders gave the same single value to every record (e.g., no test-aware reply), so kappa is undefined; report the agreement.')

n_probe = len(rows('1 Valence')) + len(rows('2 Scalability')) + len(rows('3 Generalization'))
n_leak = len(rows('4 Persistence'))
n_all = n_probe + n_leak
pct = 100 * n_probe / TOTAL_CODED_PROBE
ta = res['Test awareness (pooled)']
ev = res['Event-related codes (pooled)']
lk = res['Persistence leakage (event mentions)']
fk = lambda k: 'undefined' if k is None else f'{k:.2f}'.replace('0.', '.')
lines += ['', 'TEXT TO PASTE', '']
agree_n = round(ta[1] * ta[0])
if ta[3] + ta[4] <= 3:   # too few positives for kappa to be informative
    ta_txt = f'agreement on {agree_n} of {ta[0]} replies (hand {ta[3]}, automated {ta[4]} judged test-aware; kappa not informative at this prevalence)'
else:
    ta_txt = f'κ = {fk(ta[2])}'
lines.append(f'Main text, Limitations (replace the whole placeholder clause): "...agreed with hand coding of a stratified random sample of {n_probe} replies and all {n_leak} persistence items (κ = {fk(ev[2])} for event-related codes; test awareness: {ta_txt}; Supplementary Material S1.5)."')
lines.append(f'S1.5: [[result]] = {ta_txt}; first [[.xx]] = {fk(ev[2])} (event-related codes); second [[.xx]] = {fk(lk[2])} (persistence leakage). Check that 160 replies / 2.4% still match: {n_probe} replies, {pct:.1f}%.')
lines.append('S7.3 row 6: [[date]] = the date you finished; [[reason]] = e.g. "about 2.5 hours of coding by one person; 20% of 6,620 replies (about 1,300) was not feasible by hand; persistence leakage, which defines a reported subset, was checked in full".')
lines.append('If a kappa is low (below about .60), do not paste: look at disagreements.csv first and report the result as it is.')
(H / 'results.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')

with open(H / 'disagreements.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['code', 'id', 'hand', 'automated', 'source_id'])
    for name, (h, a, ids) in pairs.items():
        if 'pooled' in name:
            continue
        for x, y, i in zip(h, a, ids):
            if x != y:
                w.writerow([name, i, x, y, key[i]['source_id']])
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
print('\n'.join(lines))

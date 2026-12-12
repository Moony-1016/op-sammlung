#!/usr/bin/env python3
"""Woechentliche Preisaktualisierung fuer die App "OP Sammlung".

Aufruf:  python3 update.py <ordner>
Im Ordner muessen liegen: map.json (Zuordnung Karte -> Preisquelle) und,
falls vorhanden, die bisherige prices.json. Das Skript schreibt eine neue
prices.json in denselben Ordner.

Quellen:
- Cardmarket: oeffentliche Preisliste (price_guide_18.json = One Piece), EUR
- Yuyu-tei: Verkaufspreise je Set-Seite (JPY), umgerechnet mit EZB-Kurs
"""
import json, os, re, sys, subprocess, datetime, concurrent.futures as cf

D = sys.argv[1] if len(sys.argv) > 1 else '.'
MAXW = 52  # hoechstens 52 Wochen Verlauf behalten


def get(url):
    r = subprocess.run(['curl', '-sL', '--fail', '-m', '90', '-A', 'Mozilla/5.0', url], capture_output=True)
    if r.returncode:
        raise RuntimeError(f'Download fehlgeschlagen: {url}')
    return r.stdout


M = json.load(open(os.path.join(D, 'map.json')))
P = os.path.join(D, 'prices.json')
old = json.load(open(P)) if os.path.exists(P) else {'dates': [], 'he': {}, 'hj': {}}

# EZB-Kurs
x = get('https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml').decode()
rate = float(re.search(r"currency='JPY' rate='([0-9.]+)'", x).group(1))

# Cardmarket
g = json.loads(get('https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_18.json'))
G = {r['idProduct']: r for r in g['priceGuides']}
r2 = lambda v: None if v is None else round(v, 2)
ce = {}
for cid, pid in M['cm'].items():
    r = G.get(pid)
    if r and (r.get('trend') or r.get('avg')):
        ce[cid] = [r2(r.get('trend') or r.get('avg')), r2(r.get('low')), r2(r.get('avg1')), r2(r.get('avg7')), r2(r.get('avg30'))]

# Yuyu-tei
vers = sorted({v for v, _ in M['yy'].values()})
def page(v):
    s = get(f'https://yuyu-tei.jp/sell/opc/s/{v}').decode('utf8', 'replace')
    out = {}
    for m in re.finditer(r'card/[a-z0-9-]+/(\d+)"><div\s+class="position-relative product-img">.*?<strong[^>]*>\s*([\d,]+)\s*円', s, re.S):
        out[int(m.group(1))] = int(m.group(2).replace(',', ''))
    return v, out
Y = {}
with cf.ThreadPoolExecutor(6) as ex:
    for v, o in ex.map(page, vers):
        Y[v] = o
cj = {}
for cid, (v, yid) in M['yy'].items():
    jpy = Y.get(v, {}).get(yid)
    if jpy:
        cj[cid] = round(jpy / rate, 2)

if len(ce) < 1000 or len(cj) < 1000:
    raise SystemExit(f'Zu wenige Preise gefunden (Cardmarket {len(ce)}, Yuyu-tei {len(cj)}). Abbruch, nichts geschrieben.')

# Verlauf fortschreiben
today = datetime.date.today().isoformat()
dates = list(old['dates'])
he, hj = old.get('he', {}), old.get('hj', {})
if dates and dates[-1] == today:  # gleicher Tag: letzten Stand ersetzen
    dates.pop()
    for h in (he, hj):
        for k in h:
            h[k] = h[k][:len(dates)]
n = len(dates)
for h, cur in ((he, {k: v[0] for k, v in ce.items()}), (hj, cj)):
    for k in set(h) | set(cur):
        arr = h.get(k, [])
        arr = arr + [None] * (n - len(arr))
        arr.append(cur.get(k))
        h[k] = arr
dates.append(today)
if len(dates) > MAXW:
    cut = len(dates) - MAXW
    dates = dates[cut:]
    for h in (he, hj):
        for k in h:
            h[k] = h[k][cut:]
for h in (he, hj):
    for k in [k for k, v in h.items() if all(x is None for x in v)]:
        del h[k]

out = {'updated': today, 'rate': rate, 'dates': dates, 'e': ce, 'j': cj, 'he': he, 'hj': hj}
json.dump(out, open(P, 'w'), separators=(',', ':'))
print(f'OK {today}: Cardmarket {len(ce)}, Yuyu-tei {len(cj)}, Wochen im Verlauf {len(dates)}, Datei {os.path.getsize(P)} Bytes')

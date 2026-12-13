"""DON!!-Karten zusätzlich in ihr Produkt-Set einsortieren (laut CardTrader-Produktname im Feld Merkmal).
Idempotent: entfernt DON-Karten zuerst aus allen Sets außer DON."""
import json,re
cat=json.load(open('catalog.json'));cards=cat['cards'];sets={s['c']:s for s in cat['sets']}
for s in cat['sets']:
  if s['c']=='DON':continue
  for k in ('p','pg','pa'):
    if k in s:s[k]=[i for i in s[k] if not i.startswith('DON-')]
added={}
for cid,c in cards.items():
  if not cid.startswith('DON-'):continue
  m=re.match(r'^(OP|EB|ST|PRB)-(\d+):',c[9] or '')
  if not m or 'Promo' in c[9]:continue
  code=f'{m[1]}-{m[2]}'
  s=sets.get(code)
  if not s:continue
  s['p'].append(cid)
  if 'pg' in s and c[11]&1:s['pg'].append(cid)
  if 'pa' in s and c[11]&2:s['pa'].append(cid)
  added[code]=added.get(code,0)+1
json.dump(cat,open('catalog.json','w'),ensure_ascii=False,separators=(',',':'))
print(sorted(added.items()))

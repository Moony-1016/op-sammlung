"""Einmalig (13.12.2026): DON!!-Karten in den Katalog.
Quellen: Bandai-DON!!-Liste (PDF, JP, Bilder ohne Namen) + CardTrader-Blueprints Kategorie 255 (Namen, Sets, Bilder).
Abgleich per Bild (build_desc.desc, >=0.85, je Paar einmal)."""
import json,sys,os,cv2,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__));from build_desc import desc
R='/tmp/don'
ct=json.load(open(f'{R}/don255.json'));ex={x['id']:x['x'] for x in json.load(open(f'{R}/exp.json'))}
keep=open(f'{R}/pdf/keep.txt').read().split()
import subprocess
lst=subprocess.run(['pdfimages','-list',f'{R}/don.pdf'],capture_output=True,text=True).stdout.splitlines()[2:]
page={}
for l in lst:
  f=l.split();page[int(f[1])]=int(f[0])
S=np.load(f'{R}/S.npy')
pairs=sorted(((S[i,j],i,j) for i in range(S.shape[0]) for j in range(S.shape[1]) if S[i,j]>=.85),reverse=True)
pi={};tj={}
for s,i,j in pairs:
  if i in pi or j in tj: continue
  pi[i]=j;tj[j]=i
def nm(x):
  v=[p.strip() for p in (x['v'] or '').split('|') if p.strip()]
  if not v: return 'DON!!'
  main=v[0];rest=v[1:]
  return 'DON!! '+main+(' ('+', '.join(rest)+')' if rest else '')
items=[]
for i,f in enumerate(keep):
  img=f'{R}/p/{i:03d}.jpg';pg=page[int(f[2:5])]
  if i in pi:
    x=ct[pi[i]];items.append(dict(img=img,n=nm(x),feat=x['e'],reg=3,bp=x['id']))
  else: items.append(dict(img=img,n='DON!!',feat=f'Japan (Bandai-Liste S. {pg})',reg=2,bp=None))
for j,x in enumerate(ct):
  if j in tj: continue
  asia=any(k in x['e'] for k in ('Asian','Chinese','Japan'))
  items.append(dict(img=f'{R}/t/{j:03d}.jpg',n=nm(x),feat=x['e'],reg=2 if asia else 1,bp=x['id']))
cat=json.load(open('catalog.json'));cards=cat['cards']
cards={k:v for k,v in cards.items() if not k.startswith('DON-')}
cat['sets']=[s for s in cat['sets'] if s['c']!='DON']
N=max(v[13][0]*48+v[13][1] for v in cards.values() if v[13])+1
start=N;ids=[];ctfix={}
for k,it in enumerate(items):
  cid=f'DON-{k+1:03d}';pos=start+k
  cards[cid]=[cid,it['n'],'DON','DON!!','',None,None,None,None,it['feat'],'Reg',it['reg'],None,[pos//48,pos%48],None,None]
  ids.append(cid)
  if it['bp'] and it['bp'] in ex: ctfix[cid]=[it['bp'],ex[it['bp']]]
cat['cards']=cards
cat['sets'].append({'c':'DON','n':'DON!!-Karten','k':'special','g':1,'a':1,'p':ids})
# Sammelbilder ab dem angebrochenen Blatt neu
first=start//48;last=(start+len(items)-1)//48
for sp in range(first,last+1):
  n=min(48,start+len(items)-sp*48);rows=(n+7)//8
  canvas=Image.new('RGB',(8*220,rows*307),(0,0,0))
  if sp==first and start%48:
    old=Image.open(f'img/s{sp}.jpg').convert('RGB');canvas.paste(old,(0,0))
  for pos in range(max(sp*48,start),sp*48+n):
    k=pos-start;j=pos-sp*48
    im=Image.open(items[k]['img']).convert('RGB').resize((220,307),Image.LANCZOS)
    canvas.paste(im,((j%8)*220,(j//8)*307))
  canvas.save(f'img/s{sp}.jpg',quality=82)
json.dump(cat,open('catalog.json','w'),ensure_ascii=False,separators=(',',':'))
m=json.load(open('tools/map.json'));m['ct']=ctfix;json.dump(m,open('tools/map.json','w'),separators=(',',':'))
print(len(items),'DON',sum(1 for i in items if i['bp']),'mit CardTrader',len(ctfix),'fix; Blätter',first,'-',last)

"""Einmalig (13.12.2026): DON!!-Karten, die CardTrader in Kategorie 192 führt (u. a. OP-17/OP-18, Promos), ergänzen.
Passt ein Bild zu einer bisher namenlosen DON-Karte aus der Bandai-Liste (>=0.85), bekommt diese Name/Produkt; sonst neue Karte."""
import json,sys,os,cv2,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__));from build_desc import desc
R='/tmp/don';new=json.load(open(f'{R}/don192.json'))
EXP={'One Piece Promos':3324,'Championships Promo':3945,"OP-17: The World's Strongest Warriors":4769,'OP-18: The Dominance of God':4817,'One Piece Products':3343,'Chinese Exclusives':4243}
cat=json.load(open('catalog.json'));cards=cat['cards'];m=json.load(open('tools/map.json'));fix=m.setdefault('ct',{})
SPN=48
def load(p):return cv2.resize(cv2.imread(p),(220,307),interpolation=cv2.INTER_AREA)
def thumb(cid):
  k,j=cards[cid][13];sp=cv2.imread(f'img/s{k}.jpg');r,c=divmod(j,8);return sp[r*307:(r+1)*307,c*220:(c+1)*220]
pdfonly=[k for k,v in cards.items() if k.startswith('DON-') and (v[9] or '').startswith('Japan (Bandai')]
DP=np.stack([desc(thumb(k)) for k in pdfonly]) if pdfonly else None
def nm(x):
  v=[p.strip() for p in (x['v'] or '').split('|') if p.strip()]
  return 'DON!! '+v[0]+(' ('+', '.join(v[1:])+')' if v[1:] else '') if v else 'DON!!'
used=set();upd=0;add=[]
for x in new:
  if any(str(v[0])==str(x['id']) for v in fix.values()):continue
  im=load(f"{R}/im2/{x['id']}.jpg");q=desc(im)
  best=None
  if DP is not None:
    s=DP@q;o=int(np.argmax(s))
    if s[o]>=.85 and pdfonly[o] not in used:best=pdfonly[o]
  asia='Chinese' in x['e']
  if best:
    used.add(best);c=cards[best];c[1]=nm(x);c[9]=x['e'];c[11]=2 if asia else 3;fix[best]=[x['id'],EXP[x['e']]];upd+=1
  else: add.append((x,im,asia))
N=max(v[13][0]*SPN+v[13][1] for v in cards.values() if v[13])+1
last=max(int(k[4:]) for k in cards if k.startswith('DON-'))
don=next(s for s in cat['sets'] if s['c']=='DON')
for k,(x,im,asia) in enumerate(add):
  cid=f'DON-{last+k+1:03d}';pos=N+k
  cards[cid]=[cid,nm(x),'DON','DON!!','',None,None,None,None,x['e'],'Reg',2 if asia else 1,None,[pos//SPN,pos%SPN],None,None]
  don['p'].append(cid);fix[cid]=[x['id'],EXP[x['e']]]
  sp=pos//SPN;path=f'img/s{sp}.jpg';n=pos%SPN+1;rows=(n+7)//8
  canvas=Image.new('RGB',(8*220,rows*307))
  if os.path.exists(path) and pos%SPN:canvas.paste(Image.open(path).convert('RGB'),(0,0))
  j=pos%SPN;canvas.paste(Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)),((j%8)*220,(j//8)*307));canvas.save(path,quality=82)
json.dump(cat,open('catalog.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(m,open('tools/map.json','w'),separators=(',',':'))
print('benannt',upd,'neu',len(add))

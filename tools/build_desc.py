"""Bild-Merkmale aller Karten fuer den Scanner (desc.bin + desc.json).
Gleiche Rechnung wie im Scanner der App: Karte auf 88x121 verkleinern, in 8x11 Bloecke mitteln,
nach Lab umrechnen, je Kanal normalisieren, als Einheitsvektor (264 Werte) als int8 speichern."""
import json,sys,cv2,numpy as np
ROOT=sys.argv[1] if len(sys.argv)>1 else '.'
cat=json.load(open(f'{ROOT}/catalog.json'))['cards']
SPC,W,H=8,220,307
GW,GH,BW=8,11,11
def desc(img):
    sm=cv2.resize(img,(GW*BW,GH*BW),interpolation=cv2.INTER_AREA).astype(np.float32)/255.0
    blk=sm.reshape(GH,BW,GW,BW,3).mean(axis=(1,3))
    lab=cv2.cvtColor(blk[:,:,::-1].copy() if False else blk,cv2.COLOR_BGR2Lab).reshape(-1,3)
    lab=(lab-lab.mean(0))/(lab.std(0)+1e-3)
    v=lab.ravel();return v/np.linalg.norm(v)
if __name__=='__main__':
    sp={};ids=[];vecs=[]
    for cid,c in cat.items():
        if not c[13]:continue
        k,j=c[13]
        if k not in sp: sp[k]=cv2.imread(f'{ROOT}/img/s{k}.jpg')
        r,cc=divmod(j,SPC);t=sp[k][r*H:(r+1)*H,cc*W:(cc+1)*W]
        ids.append(cid);vecs.append(desc(t))
    V=np.clip(np.round(np.stack(vecs)*400),-127,127).astype(np.int8)
    V.tofile(f'{ROOT}/desc.bin');json.dump({'dim':GW*GH*3,'ids':ids},open(f'{ROOT}/desc.json','w'),separators=(',',':'))
    print(len(ids),'Karten',V.nbytes,'Bytes')

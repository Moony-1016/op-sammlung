"""Schreibt pro Sammelbild einen kurzen Prüfwert nach catalog.json (spv), damit geänderte Bilder neu geladen werden.
Nach jeder Änderung an img/s*.jpg ausführen."""
import json,hashlib,os
cat=json.load(open('catalog.json'));n=0
while os.path.exists(f'img/s{n}.jpg'):n+=1
cat['spv']=[hashlib.md5(open(f'img/s{k}.jpg','rb').read()).hexdigest()[:8] for k in range(n)]
json.dump(cat,open('catalog.json','w'),ensure_ascii=False,separators=(',',':'))
print(n,'Sammelbilder')

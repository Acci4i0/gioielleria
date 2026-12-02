"""Foto d'atmosfera (Pexels/Unsplash, licenza libera) e foto prodotto scelte → webp in più larghezze + data/foto.json
Uso: python3 -I tools/foto.py"""
import hashlib, io, json, os, urllib.parse, urllib.request
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CACHE = os.path.join(ROOT, 'tools', '_cache')
src = dict(l.split() for l in open(os.path.join(ROOT, 'tools', 'candidate.txt')))
ATMOS = ['p38130760','p34444203','p32652451','p9509036','p15264139','p7615245','u1777126413365','u1785088602212','u1621879577260','u1653316889237','u1515562141207','u1763256614589','p13924051']
PROD = [('anelli',17),('anelli',8),('bracciali',6),('orecchini',21),('orologi',2),('orecchini',23)]
def get(u):
    fn = os.path.join(CACHE, hashlib.sha1(u.encode()).hexdigest())
    if not os.path.exists(fn): open(fn,'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'}), timeout=120).read())
    return Image.open(fn)
def save(im, sub, name, widths):
    w, h = im.size; o = dict(w=w, h=h, set=[])
    for x in sorted({min(x, w) for x in widths}):
        rel = f'assets/img/{sub}/{name}-{x}.webp'
        im.resize((x, round(h*x/w)), Image.LANCZOS).save(os.path.join(ROOT, rel), 'WEBP', quality=82, method=5); o['set'].append([rel, x])
    return o
F = {}
for n in ATMOS:
    u = src[n] + ('?w=2400&q=85&fm=jpg' if 'unsplash' in src[n] else '?auto=compress&cs=srgb&w=2400')
    F[n] = save(get(u).convert('RGB'), 'e', n, (480, 960, 1600, 2400)); print(n, F[n]['w'], F[n]['h'])
cat = json.load(open(os.path.join(ROOT,'data','catalogo.json'))); P = []
for c, i in PROD:
    p = cat[c]['products'][i]; u = 'https://www.gioielleriafochesato.com' + urllib.parse.quote(urllib.parse.unquote(p['src']), safe='/:')
    im = get(u).convert('RGBA'); im = Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im).convert('RGB')
    P.append(dict(p, img=save(im, 'p', f'{c}{i}', (480, 960, 1600)))); print(p['brand'], '|', p['title'], p['list_price'], p['price'])
json.dump(dict(foto=F, prodotti=P), open(os.path.join(ROOT,'data','foto.json'),'w'), ensure_ascii=False)
open(os.path.join(ROOT,'assets','img','CREDITI.md'),'w').write('# Foto d\'atmosfera\n\nLicenze: [Pexels](https://www.pexels.com/license/) e [Unsplash](https://unsplash.com/license), uso commerciale consentito senza attribuzione.\nI gioielli ritratti NON sono prodotti venduti da Fochesato.\n\n' + '\n'.join(f'- `{n}`: {src[n]}' for n in ATMOS) + '\n')

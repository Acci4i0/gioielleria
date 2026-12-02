"""Prepara i prodotti delle categorie: foto webp (480/960) + data/prodotti.json.
Usa la cache di tools/scrape.py.  Uso: python3 -I tools/prodotti.py"""
import hashlib, json, os, re, urllib.parse
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'tools', '_cache')
cat = json.load(open(os.path.join(ROOT, 'data', 'catalogo.json'), encoding='utf-8'))
TIPO = {'anelli': 'Anelli', 'collane': 'Collane', 'bracciali': 'Bracciali', 'orecchini': 'Orecchini', 'orologi': 'Orologi', 'accessori': 'Accessori'}

def cached(src):
    u = 'https://www.gioielleriafochesato.com' + urllib.parse.quote(urllib.parse.unquote(src), safe='/:')
    return os.path.join(CACHE, hashlib.sha1(u.encode()).hexdigest())

def tipo(p):  # "Anello Donna Bronzallure WSBZ...-16" -> "Anello donna"
    t = re.sub(r'\s*'.join(map(re.escape, p['brand'].split())), ' ', p['title'], flags=re.I) if p['brand'] else p['title']
    w = [x for x in t.split() if not re.search(r'\d', x) and len(x) > 1]
    t = ' '.join(w[:4]).strip(' -,') or p['title']
    return t[:1].upper() + t[1:].lower()

out = []
for c, v in cat.items():
    for i, p in enumerate(v['products']):
        fn = cached(p['src'])
        if not os.path.exists(fn) or not p.get('w'):
            continue
        im = Image.open(fn).convert('RGBA')
        im = Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im).convert('RGB')
        w, h = im.size; sset = []
        for tw in sorted({min(480, w), min(960, w)}):
            rel = f'assets/img/p/{c}{i}-{tw}.webp'
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                im.resize((tw, round(h * tw / w)), Image.LANCZOS).save(path, 'WEBP', quality=80, method=5)
            sset.append([rel, tw])
        g = 'uomo' if re.search(r'\buomo\b', p['title'], re.I) else 'donna' if re.search(r'\bdonna\b', p['title'], re.I) else 'unisex'
        out.append(dict(id=f'{c}{i}', cat=c, sub=TIPO[c], brand=p['brand'].strip() or 'Fochesato', tipo=tipo(p), title=p['title'],
                        price=p['price'], list_price=p['list_price'], gender=g, img=dict(w=w, h=h, set=sset)))
json.dump(out, open(os.path.join(ROOT, 'data', 'prodotti.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out), 'prodotti;', {c: sum(1 for p in out if p['cat'] == c) for c in TIPO})

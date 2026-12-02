"""Legge (solo GET) le pagine categoria pubbliche di Fochesato e salva nome, brand, prezzi e foto originale.
Uso: python3 -I tools/scrape.py"""
import hashlib, html, io, json, os, re, time, urllib.parse, urllib.request
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'tools', '_cache'); os.makedirs(CACHE, exist_ok=True)
BASE = 'https://www.gioielleriafochesato.com'
CATS = ['anelli', 'collane', 'bracciali', 'orecchini', 'orologi', 'accessori']

def get(path):
    url = BASE + urllib.parse.quote(urllib.parse.unquote(path), safe='/:')
    fn = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest())
    if not os.path.exists(fn):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=60).read()
        open(fn, 'wb').write(data); time.sleep(.4)
    return open(fn, 'rb').read()

txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
def price(s):
    s = re.sub(r'[^\d,]', '', s or ''); return float(s.replace(',', '.')) if s else None

def listing(h):
    out = []
    for b in re.split(r'<div class="product product', h)[1:]:
        a = re.search(r'title="([^"]*)" href="([^"]+-detail\.html)"', b)
        im = re.search(r'src="/images/virtuemart/product/resized/([^"]+?)_\d+x\d+\.(\w+)"', b)
        if not (a and im): continue
        g = lambda p: (re.search(p, b) or [None, ''])[1]
        base, sale = price(g(r'<span class="PricebasePrice">([^<]*)')), price(g(r'<span class="PricesalesPrice">([^<]*)'))
        if not sale: continue
        out.append(dict(title=txt(a[1]), url=BASE + a[2], brand=txt(g(r'mf_cat_name">([^<]*)')), price=sale,
                        list_price=base if base and base > sale else None, src=f'/images/virtuemart/product/{im[1]}.{im[2]}'))
    return out

cat = {}
for c in CATS:
    h = get(f'/{c}.html').decode('utf-8', 'ignore')
    i = h.find('id="cf_list_virtuemart_manufacturer_id_117"')
    brands = [txt(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', h[i:h.find('</ul>', i)], re.S)] if i > 0 else []
    items = listing(h)
    for p in items:
        try: p['w'], p['h'] = Image.open(io.BytesIO(get(p['src']))).size
        except Exception as e: p['w'] = p['h'] = 0; print('!', p['src'], e)
    cat[c] = dict(brands=brands, products=items)
    print(c, len(items), 'prodotti', len(brands), 'brand;', sum(p['w'] >= 1000 for p in items), 'foto >= 1000px')
json.dump(cat, open(os.path.join(ROOT, 'data', 'catalogo.json'), 'w'), ensure_ascii=False, indent=1)

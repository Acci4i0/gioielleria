"""Genera le pagine HTML del mockup accanto ad assets/ (così il sito si apre direttamente dalla repo).
Uso: python3 build.py"""
import itertools, json, os, re
from collections import Counter
from jinja2 import Environment, FileSystemLoader
ROOT = os.path.dirname(os.path.abspath(__file__)); DIST = ROOT
load = lambda n: json.load(open(os.path.join(ROOT, 'data', n), encoding='utf-8'))
logo, f, P = load('logo.json'), load('foto.json'), load('prodotti.json')
# È un mockup: mostriamo solo un campione di 8 prodotti per categoria (il catalogo completo resta in data/prodotti.json)
ESEMPIO = ["anelli8", "anelli17", "anelli0", "anelli1", "anelli2", "anelli3", "anelli4", "anelli6",
           "collane0", "collane1", "collane2", "collane3", "collane4", "collane6", "collane7", "collane8",
           "bracciali0", "bracciali1", "bracciali6", "bracciali2", "bracciali3", "bracciali4", "bracciali5", "bracciali7",
           "orecchini23", "orecchini21", "orecchini0", "orecchini1", "orecchini2", "orecchini13", "orecchini14", "orecchini15",
           "orologi2", "orologi0", "orologi1", "orologi3", "orologi7", "orologi8", "orologi9", "orologi10",
           "accessori0", "accessori1", "accessori2", "accessori3", "accessori4", "accessori5", "accessori6", "accessori7"]
P = [p for p in P if p['id'] in ESEMPIO]
for p in P:
    p['href'] = 'prodotto.html'
    p['sconto'] = round(100 - p['price'] / p['list_price'] * 100) if p['list_price'] else 0
    p['fascia'] = 'p1' if p['price'] < 50 else 'p2' if p['price'] < 150 else 'p3'

ic = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round" stroke-linecap="round">{d}</svg>'
IC = dict(
    tutti=ic('<path d="M12 3v18M3 12h18M6 6l12 12M18 6L6 18"/>'),
    anelli=ic('<circle cx="12" cy="15" r="6"/><path d="M9.5 4h5L16 6l-4 3.5L8 6z"/>'),
    collane=ic('<path d="M4 4c0 8 4 12 8 12s8-4 8-12"/><circle cx="12" cy="18.5" r="2.5"/>'),
    bracciali=ic('<ellipse cx="12" cy="12" rx="9" ry="6"/><ellipse cx="12" cy="12" rx="6.5" ry="3.8"/>'),
    orecchini=ic('<path d="M7 3v5M17 3v5"/><path d="M7 8l3 5-3 6-3-6zM17 8l3 5-3 6-3-6z"/>'),
    orologi=ic('<circle cx="12" cy="12" r="5.5"/><path d="M9 7l.8-4h4.4L15 7M9 17l.8 4h4.4L15 17M12 9.5V12l1.8 1"/>'),
    lei=ic('<circle cx="12" cy="9" r="5"/><path d="M12 14v7M9 18h6"/>'),
    lui=ic('<circle cx="10" cy="14" r="5"/><path d="M14 10l6-6M15 4h5v5"/>'),
    regalo=ic('<rect x="4" y="10" width="16" height="10" rx="1"/><path d="M3 7h18v3H3zM12 7v13M12 7c-2-4-6-4-6-1s6 1 6 1c2-4 6-4 6-1s-6 1-6 1"/>'))

# ---------- categorie: prodotti e filtri ----------
GIOIELLI = ('anelli', 'collane', 'bracciali', 'orecchini')
def brands(ps, k=6): return [b for b, _ in Counter(p['brand'] for p in ps).most_common(k)]
CAT = {}
g = [p for p in P if p['cat'] in GIOIELLI]
CAT['gioielli'] = dict(titolo='Gioielli', sotto='Anelli, collane, bracciali e orecchini dei brand che scegliamo per voi.', foto='u1785088602212', prodotti=g,
                       filtri=[('tutti', 'Tutti')] + [(c, c.capitalize()) for c in GIOIELLI], chiave='cat')
o = [p for p in P if p['cat'] == 'orologi']
CAT['orologi'] = dict(titolo='Orologi', sotto='Automatici, solo tempo e smartwatch, per lei e per lui.', foto='u1621879577260', prodotti=o,
                      filtri=[('tutti', 'Tutti'), ('donna', 'Donna'), ('uomo', 'Uomo')], chiave='gender')
a = [p for p in P if p['cat'] == 'accessori']
CAT['accessori'] = dict(titolo='Accessori', sotto='Penne, portachiavi e piccoli oggetti preziosi da tenere con sé.', foto='p13924051', prodotti=a,
                        filtri=[('tutti', 'Tutti')] + [(b, b) for b in brands(a, 5)], chiave='brand')
r = sorted([p for p in P if p['price'] <= 300 and not re.search(r'bambin', p['tipo'], re.I)], key=lambda p: (-p['sconto'], p['price']))
CAT['regali'] = dict(titolo='Regali', sotto='Idee per ogni ricorrenza, scelte per fascia di prezzo.', foto='u1515562141207', prodotti=r,
                     filtri=[('tutti', 'Tutti'), ('p1', 'Sotto i 50 €'), ('p2', 'Da 50 a 150 €'), ('p3', 'Oltre 150 €')], chiave='fascia')
for k, c in CAT.items():
    c['brands'] = sorted({p['brand'] for p in c['prodotti']}, key=str.lower)

nav = dict(
    gioielli=[dict(t='Tutti i gioielli', href='gioielli.html', ic=IC['tutti'], n=f"{len(g)} pezzi")] +
             [dict(t=c.capitalize(), href=f'gioielli.html?f={c}', ic=IC[c], n=f"{sum(p['cat'] == c for p in g)} pezzi") for c in GIOIELLI],
    orologi=[dict(t='Tutti gli orologi', href='orologi.html', ic=IC['orologi'], n=f"{len(o)} pezzi"),
             dict(t='Orologi donna', href='orologi.html?f=donna', ic=IC['lei'], n=''), dict(t='Orologi uomo', href='orologi.html?f=uomo', ic=IC['lui'], n='')] +
            [dict(t=b, href='orologi.html?brand=' + b.replace(' ', '+'), ic='', n='') for b in brands(o, 3)],
    accessori=[dict(t='Tutti gli accessori', href='accessori.html', ic=IC['tutti'], n=f"{len(a)} pezzi")] +
              [dict(t=b, href='accessori.html?f=' + b.replace(' ', '+'), ic='', n='') for b in brands(a, 4)],
    regali=[dict(t='Sotto i 50 €', href='regali.html?f=p1', ic=IC['regalo'], n=''), dict(t='Da 50 a 150 €', href='regali.html?f=p2', ic=IC['regalo'], n=''),
            dict(t='Oltre 150 €', href='regali.html?f=p3', ic=IC['regalo'], n='')],
    maison=[dict(t='Magazine', href='magazine.html', img='u1763256614589'), dict(t='Chi siamo', href='chi-siamo.html', img='p13924051'), dict(t='Contatti', href='contatti.html', img='')],
    footer=[dict(t='Collezioni', l=[('Gioielli', 'gioielli.html'), ('Orologi', 'orologi.html'), ('Accessori', 'accessori.html'), ('Regali', 'regali.html')]),
            dict(t='La gioielleria', l=[('Chi siamo', 'chi-siamo.html'), ('Magazine', 'magazine.html'), ('Contatti', 'contatti.html'), ('Accedi', 'accedi.html')]),
            dict(t='Acquisti', l=[('Condizioni di vendita', 'condizioni.html'), ('Spedizioni', 'spedizioni.html'), ('Reso gratuito', 'resi.html')]),
            dict(t='Dove siamo', l=[('Piazza Zanella 9, Chiampo (VI)', ''), ('+39 0444 420369', 'tel:+390444420369'), ('info@gioielleriafochesato.com', 'mailto:info@gioielleriafochesato.com'), ('Instagram', 'https://www.instagram.com/gioielleriafochesato/')])])

SCELTI = [p for i in ('anelli17', 'orologi2', 'anelli8', 'orecchini23') for p in P if p['id'] == i]

env = Environment(loader=FileSystemLoader(os.path.join(ROOT, 'templates')), autoescape=True, trim_blocks=True, lstrip_blocks=True)
env.filters['euro'] = lambda v: f'{v:,.2f}'.replace(',', '§').replace('.', ',').replace('§', '.') + ' €'
n = itertools.count(); env.globals.update(uid=lambda: f'mk{next(n)}', logo=logo, foto=f['foto'], nav=nav)

def out(tpl, fn, **kw): open(os.path.join(DIST, fn), 'w', encoding='utf-8').write(env.get_template(tpl).render(**kw))
out('home.html', 'index.html', page='home', title='Gioielleria Fochesato | Gioielli e orologi a Chiampo', scelti=SCELTI)
for k, c in CAT.items():
    out('collezione.html', f'{k}.html', page='collezione', title=f"{c['titolo']} | Gioielleria Fochesato", c=c, k=k)
fatte = {'index.html'} | {f'{k}.html' for k in CAT}
links = set()
for fn in fatte:
    links |= set(re.findall(r'(?:href|action)="([a-z-]+\.html)', open(os.path.join(DIST, fn)).read()))
for l in sorted(links - fatte):
    nm = l[:-5].replace('-', ' ').capitalize()
    out('presto.html', l, page='presto', name=nm, title=f'{nm} | Gioielleria Fochesato')
print('home +', len(CAT), 'categorie +', len(links - fatte), 'segnaposto:', sorted(links - fatte))

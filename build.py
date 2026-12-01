"""Genera il mockup in dist/.  Uso: python3 build.py"""
import itertools, json, os, re, shutil
from jinja2 import Environment, FileSystemLoader
ROOT = os.path.dirname(os.path.abspath(__file__)); DIST = os.path.join(ROOT, 'dist')
load = lambda n: json.load(open(os.path.join(ROOT, 'data', n), encoding='utf-8'))
logo, cat, f = load('logo.json'), load('catalogo.json'), load('foto.json')

ic = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round" stroke-linecap="round">{d}</svg>'
IC = dict(
    novita=ic('<path d="M12 3v18M3 12h18M6 6l12 12M18 6L6 18"/>'),
    anelli=ic('<circle cx="12" cy="15" r="6"/><path d="M9.5 4h5L16 6l-4 3.5L8 6z"/>'),
    collane=ic('<path d="M4 4c0 8 4 12 8 12s8-4 8-12"/><circle cx="12" cy="18.5" r="2.5"/>'),
    bracciali=ic('<ellipse cx="12" cy="12" rx="9" ry="6"/><ellipse cx="12" cy="12" rx="6.5" ry="3.8"/>'),
    orecchini=ic('<path d="M7 3v5M17 3v5"/><path d="M7 8l3 5-3 6-3-6zM17 8l3 5-3 6-3-6z"/>'),
    orologi=ic('<circle cx="12" cy="12" r="5.5"/><path d="M9 7l.8-4h4.4L15 7M9 17l.8 4h4.4L15 17M12 9.5V12l1.8 1"/>'))
nav = dict(
    collezioni=[dict(t='Novità', href='collezione-novita.html', ic=IC['novita'], n='')] +
               [dict(t=c.capitalize(), href=f'collezione-{c}.html', ic=IC[c], n=f"{len(cat[c]['brands'])} brand") for c in ('anelli', 'collane', 'bracciali', 'orecchini', 'orologi')],
    maison=[dict(t='Magazine', href='magazine.html', img='u1763256614589'), dict(t='Chi siamo', href='chi-siamo.html', img='p13924051'), dict(t='Contatti', href='contatti.html', img='')],
    footer=[dict(t='Collezioni', l=[('Anelli', 'collezione-anelli.html'), ('Collane', 'collezione-collane.html'), ('Bracciali', 'collezione-bracciali.html'), ('Orologi', 'collezione-orologi.html')]),
            dict(t='La gioielleria', l=[('Chi siamo', 'chi-siamo.html'), ('Magazine', 'magazine.html'), ('Contatti', 'contatti.html'), ('Accedi', 'accedi.html')]),
            dict(t='Acquisti', l=[('Condizioni di vendita', 'condizioni.html'), ('Spedizioni', 'spedizioni.html'), ('Reso gratuito', 'resi.html')]),
            dict(t='Dove siamo', l=[('Piazza Zanella 9, Chiampo (VI)', ''), ('+39 0444 420369', 'tel:+390444420369'), ('info@gioielleriafochesato.com', 'mailto:info@gioielleriafochesato.com'), ('Instagram', 'https://www.instagram.com/gioielleriafochesato/')])])

def name(p):  # nome leggibile: toglie brand (anche scritto attaccato) e codici dal titolo VirtueMart
    t = re.sub(r'\s*'.join(map(re.escape, p['brand'].split())), ' ', p['title'], flags=re.I)
    return ' '.join(w for w in t.split() if not re.search(r'\d', w)).strip(' -')
for p in f['prodotti']:
    p['name'] = name(p); p['href'] = 'prodotto.html'

env = Environment(loader=FileSystemLoader(os.path.join(ROOT, 'templates')), autoescape=True, trim_blocks=True, lstrip_blocks=True)
env.filters['euro'] = lambda v: f'{v:,.2f}'.replace(',', '§').replace('.', ',').replace('§', '.') + ' €'
n = itertools.count(); env.globals.update(uid=lambda: f'mk{next(n)}', logo=logo, foto=f['foto'], prodotti=f['prodotti'], nav=nav)

shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(DIST, 'assets'), dirs_exist_ok=True)
def out(tpl, fn, **kw): open(os.path.join(DIST, fn), 'w', encoding='utf-8').write(env.get_template(tpl).render(**kw))
out('home.html', 'index.html', page='home', title='Gioielleria Fochesato | Gioielli e orologi a Chiampo')
links = sorted(set(re.findall(r'(?:href|action)="([a-z-]+\.html)"', open(os.path.join(DIST, 'index.html')).read())) - {'index.html'})
for l in links:
    nm = re.sub(r'^collezione-', '', l[:-5]).replace('-', ' ').capitalize().replace('Novita', 'Novità')
    out('presto.html', l, page='presto', name=nm, title=f'{nm} | Gioielleria Fochesato')
print('home +', len(links), 'pagine segnaposto'); print([p['name'] + ' / ' + p['brand'] for p in f['prodotti']])

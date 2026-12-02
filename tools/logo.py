"""Traccia il logo Fochesato (PNG 199x176) in SVG: monogramma a 3 parti (per il disegno animato), FOCHESATO, GIOIELLERIA.
Lisciatura forte sui tratti lunghi, leggera vicino agli spigoli."""
import json, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(os.path.join(ROOT, 'tools', 'logo_originale.png')).convert('RGBA')
K = 8
big = ndi.gaussian_filter(ndi.zoom(np.pad(np.asarray(im)[:, :, 3] / 255., 4), K, order=3), 2.2)
g = lambda p, s: np.column_stack([ndi.gaussian_filter1d(p[:, i], s, mode='wrap') for i in (0, 1)])
def smooth(c):
    p = c[:-1]
    light, heavy = g(p, 4), g(p, 14)
    t = np.roll(g(p, 7), -9, 0) - g(p, 7); u = g(p, 7) - np.roll(g(p, 7), 9, 0)
    ang = np.abs(np.arctan2(t[:, 0]*u[:, 1]-t[:, 1]*u[:, 0], (t*u).sum(1)))
    w = ndi.gaussian_filter1d(ndi.maximum_filter1d(np.clip((ang-.22)/.3, 0, 1), 17, mode='wrap'), 8, mode='wrap')[:, None]
    return (light*w + heavy*(1-w))[::6] / K
def svg(c):
    n = len(c); s = f'M{c[0][1]:.2f} {c[0][0]:.2f}'
    for i in range(n):
        p0, p1, p2, p3 = c[i-1], c[i], c[(i+1) % n], c[(i+2) % n]; b1, b2 = p1+(p2-p0)/6, p2-(p3-p1)/6
        s += f'C{b1[1]:.2f} {b1[0]:.2f} {b2[1]:.2f} {b2[0]:.2f} {p2[1]:.2f} {p2[0]:.2f}'
    return s + 'Z'
C = [smooth(c) for c in measure.find_contours(big, .5) if len(c) > 30]
band = lambda a, b: [c for c in C if a <= c[:, 0].mean() < b]
mono = band(0, 116); key = lambda c: (c[:, 1].mean(), c[:, 0].mean())
out = dict(diamante=' '.join(svg(c) for c in mono if c[:, 0].max() < 40),
           anello_sx=svg(next(c for c in mono if c[:, 1].max() < 103 and c[:, 0].max() > 60)),
           anello_dx=svg(next(c for c in mono if c[:, 1].min() > 98 and c[:, 0].min() > 70)),
           f=svg(max(mono, key=len)))
for n, a, b in (('gioielleria', 116, 136), ('fochesato', 136, 999)):
    cs = band(a, b); pts = np.vstack(cs); mn, mx = pts.min(0), pts.max(0)
    out[n] = dict(d=' '.join(map(svg, cs)), vb=f'{mn[1]:.2f} {mn[0]:.2f} {mx[1]-mn[1]:.2f} {mx[0]-mn[0]:.2f}')
json.dump(out, open(os.path.join(ROOT, 'data', 'logo.json'), 'w'))
print({k: len(v if isinstance(v, str) else v['d']) for k, v in out.items()}, out['gioielleria']['vb'], out['fochesato']['vb'])

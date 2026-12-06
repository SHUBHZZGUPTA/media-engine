# Globe assets for the country-shape quiz: graded global texture with neighbour borders, and per country a sharp
# patch + fx texture (R coverage, G edge line, B distance-from-centre for the flag wipe) + flag PNG + metadata.
# Usage: python3 prep.py <fetch_dir> <out_dir>
import json, math, os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageEnhance; Image.MAX_IMAGE_PIXELS = None
from shapely.geometry import shape, box, MultiPolygon, Polygon
from shapely.ops import unary_union
F, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
NE = '/home/claude/work/quiz/src/ne50.geojson'
FLAGS = '/home/claude/hf/node_modules/flag-icons/flags/4x3/'
P = json.load(open('/home/claude/work/quiz/src/patches.json'))   # K: [la0, lo0, la1, lo1, w, h]
ISO2 = {'BRA': 'br', 'FRA': 'fr', 'NOR': 'no', 'ZAF': 'za', 'PRT': 'pt', 'JPN': 'jp', 'ARG': 'ar', 'CHL': 'cl'}
FOCUS = {'CHL': .22, 'NOR': .38}                                   # where a cropped flag is centred (0..1 across the flag)
DROP = {'ARG': [(-61.5, -57, -53, -50.5)], 'JPN': [(145.6, 150, 43.2, 46.5), (122, 124.3, 25.4, 26.5), (131.5, 132.2, 37, 37.5)]}   # Falklands; disputed Kurils, Senkakus, Liancourt                         # lon0, lon1, lat0, lat1 boxes to leave out (Falklands)

def grade(a):  # float RGB 0..255 -> bright, sunny satellite look; lifts the very dark deep ocean
    lum = a @ np.array([.299, .587, .114], np.float32)
    ocean = np.clip((70 - lum) / 50, 0, 1) * (a[..., 2] > a[..., 0]).astype(np.float32)
    a = a * (1.22 + .55 * ocean[..., None])
    a = a + ocean[..., None] * np.array([4, 22, 46], np.float32)
    m = a.mean(-1, keepdims=True); a = m + (a - m) * 1.22
    return np.clip(a, 0, 255)

def ne_lines():
    G = json.load(open(NE)); L = []
    for f in G['features']:
        g = f['geometry']; cs = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
        L += [np.array(c, np.float64) for c in cs]
    return L
LINES = ne_lines()

def draw_lines(img, lo0, lo1, la0, la1, width, alpha, mask_out=None):
    h, w = img.shape[:2]; S = 4
    lay = np.zeros((h, w), np.uint8)
    for c in LINES:
        if c[:, 0].max() < lo0 or c[:, 0].min() > lo1 or c[:, 1].max() < la0 or c[:, 1].min() > la1: continue
        x = (c[:, 0] - lo0) / (lo1 - lo0) * w; y = (la1 - c[:, 1]) / (la1 - la0) * h
        pts = np.round(np.stack([x, y], 1) * (1 << S)).astype(np.int32)
        cv2.polylines(lay, [pts], False, 255, max(1, int(round(width))), cv2.LINE_AA, shift=S)
    a = lay.astype(np.float32) / 255 * alpha
    if mask_out is not None: a *= (1 - mask_out)
    return img * (1 - a[..., None]) + 255 * a[..., None]

ONLY = sys.argv[3].split(',') if len(sys.argv) > 3 else None
if ONLY: P = {k: v for k, v in P.items() if k in ONLY}
# ---------- global 8192x4096 ----------
if not ONLY:
  pass
  gw = np.asarray(Image.open(F + '/g_w.jpg').convert('RGB'), np.float32); ge = np.asarray(Image.open(F + '/g_e.jpg').convert('RGB'), np.float32)
  g = np.concatenate([gw, ge], 1); g = cv2.resize(g, (8192, 4096), interpolation=cv2.INTER_AREA)
  g = grade(g); g = draw_lines(g, -180, 180, -90, 90, 1.6, .5)
  Image.fromarray(g.astype(np.uint8)).save(OUT + '/globe.jpg', quality=92); del g, gw, ge
  print('globe ok')

meta = {}
for K, (la0, lo0, la1, lo1, W, H) in P.items():
    gj = json.load(open(F + f'/gb_{K}.geojson'))
    geom = unary_union([shape(f['geometry']) for f in gj['features']])
    polys = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom]
    keep = []
    for p in polys:
        c = p.representative_point()
        if not (lo0 < c.x < lo1 and la0 < c.y < la1): continue
        if any(a < c.x < b and cc < c.y < d for a, b, cc, d in DROP.get(K, [])): continue
        keep.append(p)
    geom = unary_union(keep)
    dlo, dla = (lo1 - lo0) / W, (la1 - la0) / H
    geom = geom.simplify(min(dlo, dla) * .5, preserve_topology=True)
    polys = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom]
    # coverage at 2x, area-downsampled (anti-aliased)
    S2 = 2; cov = np.zeros((H * S2, W * S2), np.uint8); SH = 3
    def ring(r):
        a = np.asarray(r.coords); x = (a[:, 0] - lo0) / dlo * S2; y = (la1 - a[:, 1]) / dla * S2
        return np.round(np.stack([x, y], 1) * (1 << SH)).astype(np.int32)
    for p in polys:
        if p.area < (dlo * dla) * 2: continue
        cv2.fillPoly(cov, [ring(p.exterior)], 255, cv2.LINE_AA, shift=SH)
        for i in p.interiors: cv2.fillPoly(cov, [ring(i)], 0, cv2.LINE_AA, shift=SH)
    cov = cv2.resize(cov, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    # edge band (~3 px), distance-from-centre for the flag wipe
    k = np.ones((5, 5), np.uint8)
    hard = (cov > .5).astype(np.uint8)
    edge = cv2.dilate(hard, k).astype(np.float32) - cv2.erode(hard, k).astype(np.float32)
    edge = cv2.GaussianBlur(edge, (0, 0), .9); edge = np.clip(edge * 1.3, 0, 1)
    ys, xs = np.nonzero(hard); latc = la1 - (ys.mean() + .5) * dla; coslat = math.cos(math.radians(latc))
    big = max(polys, key=lambda p: p.area); cpt = big.representative_point() if K in ('NOR', 'JPN', 'CHL', 'ARG') else geom.centroid
    cx, cy = (cpt.x - lo0) / dlo, (la1 - cpt.y) / dla
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.hypot((xx - cx) * dlo * coslat, (yy - cy) * dla)
    dmax = dist[hard > 0].max(); dist = np.clip(dist / dmax, 0, 1)
    fx = np.stack([cov, edge, dist], -1)
    Image.fromarray((fx * 255 + .5).astype(np.uint8)).save(OUT + f'/fx_{K}.png')
    # imagery: grade, neighbour borders (not on the featured country's own border, which the shader draws)
    im = grade(np.asarray(Image.open(F + f'/p_{K}.jpg').convert('RGB'), np.float32))
    band = cv2.dilate(hard, np.ones((25, 25), np.uint8)).astype(np.float32)
    band = cv2.GaussianBlur(band, (0, 0), 4)
    im = draw_lines(im, lo0, lo1, la0, la1, 2.2, .45, mask_out=band)
    Image.fromarray(im.astype(np.uint8)).save(OUT + f'/p_{K}.jpg', quality=92)
    # flag PNG + rect (lon/lat) covering the country's bbox with a limited stretch
    subprocess.run(['rsvg-convert', '-w', '1200', '-h', '900', FLAGS + ISO2[K] + '.svg', '-o', OUT + f'/flag_{K}.png'], check=True)
    bx0, by0, bx1, by1 = geom.bounds
    wk, hk = (bx1 - bx0) * coslat, (by1 - by0); a = wk / hk; fa = 4 / 3; r = min(max(a, fa / 2.2), fa * 2.2)
    if a < r:   # bbox taller than the rect aspect -> full height, widen and crop around the focus
        rh = hk; rw = hk * r
    else: rw = wk; rh = wk / r
    fxc = FOCUS.get(K, .5); cxk = (bx0 + bx1) / 2 * coslat; cyk = (by0 + by1) / 2
    rx0 = cxk - rw * fxc if a < r else cxk - rw / 2; ry1 = cyk + rh / 2
    rect = [rx0 / coslat, ry1 - rh, (rx0 + rw) / coslat, ry1]   # lon0, lat0, lon1, lat1
    meta[K] = {'patch': [lo0, la0, lo1, la1], 'bounds': [round(v, 4) for v in (bx0, by0, bx1, by1)], 'centre': [round(cpt.x, 4), round(cpt.y, 4)],
               'flagRect': [round(v, 4) for v in rect], 'coslat': round(coslat, 4)}
    print(K, meta[K])
MP = OUT + '/countries.json'
old = json.load(open(MP)) if os.path.exists(MP) else {}
old.update(meta); json.dump(old, open(MP, 'w'), indent=1)

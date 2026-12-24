# Map for "5 MORE capitals everyone gets wrong" (24 Dec 2026), on the nodr canvas zoom engine.
# Web-Mercator world, 500 m per unit, lon 20..180, lat -85..85. Plates: Blue Marble full-height world (lvl -1), Blue Marble
# country context (lvl 0), Sentinel-2 cloudless region/close plates (lvl 1/2) colour-matched to the layer under them.
# Vectors: Natural Earth 50m countries; Naypyidaw's 20-lane road from OSM via Nominatim.
# usage: python3 prep_cap2.py <fetch dir> <img out dir>
import sys, os, json, math, zipfile, io
import numpy as np, cv2, shapefile
from PIL import Image
from shapely.geometry import shape, Point, LineString, MultiLineString, box
from shapely.ops import unary_union, transform, linemerge
Image.MAX_IMAGE_PIXELS = None
F, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
R = 6378137.0; U = 500.0
LON0, LAT0, LON1, LAT1 = 20.0, 85.0, 180.0, -85.0
mx = lambda lon: R * np.radians(lon)
my = lambda lat: R * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))
X0, Y0 = mx(LON0), my(LAT0)
def W(lon, lat): return (mx(lon) - X0) / U, (Y0 - my(lat)) / U
WW, HH = [float(v) for v in W(LON1, LAT1)]
tw = lambda g: transform(lambda x, y, z=None: W(np.asarray(x), np.asarray(y)), g)

def lift(im, sat=1.25, clahe=2.0, beta=10):
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB); l, a, b = cv2.split(lab)
    if clahe: l = cv2.createCLAHE(clahe, (8, 8)).apply(l)
    l = cv2.convertScaleAbs(l, alpha=1.06, beta=beta)
    out = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV); hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=sat); return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def warp(img, b, ow):
    h, w = img.shape[:2]
    x0, y0 = W(b[0], b[3]); x1, y1 = W(b[2], b[1]); x0, y0, x1, y1 = map(float, (x0, y0, x1, y1))
    oh = int(round(ow * (y1 - y0) / (x1 - x0)))
    if ow < w: img = cv2.resize(img, (ow, int(round(h * ow / w))), interpolation=cv2.INTER_AREA); h, w = img.shape[:2]
    ys = y0 + (np.arange(oh) + .5) * (y1 - y0) / oh
    lat = np.degrees(2 * np.arctan(np.exp((Y0 - ys * U) / R)) - np.pi / 2)
    sr = ((b[3] - lat) / (b[3] - b[1]) * h - .5).astype(np.float32)
    sc = ((np.arange(ow) + .5) * w / ow - .5).astype(np.float32)
    out = cv2.remap(img, np.tile(sc, (oh, 1)), np.tile(sr[:, None], (1, ow)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return out, [x0, y0, x1 - x0, y1 - y0]

def feather(img, f=.07, mask=None):
    h, w = img.shape[:2]; fx, fy = max(2, int(w * f)), max(2, int(h * f))
    ax = np.minimum(np.minimum(np.arange(w), w - 1 - np.arange(w)) / fx, 1.0); ay = np.minimum(np.minimum(np.arange(h), h - 1 - np.arange(h)) / fy, 1.0)
    a = np.outer(ay, ax); a = a * a * (3 - 2 * a)
    if mask is not None: a = a * mask
    rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA); rgba[..., 3] = (a * 255).astype(np.uint8); return rgba

LAY = []; WARPED = {}
def match_to(o, rect, ref, k=.8):
    rimg, rr = WARPED[ref]; H, Wd = rimg.shape[:2]
    x0 = int((rect[0] - rr[0]) / rr[2] * Wd); y0 = int((rect[1] - rr[1]) / rr[3] * H); x1 = int((rect[0] + rect[2] - rr[0]) / rr[2] * Wd); y1 = int((rect[1] + rect[3] - rr[1]) / rr[3] * H)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(Wd, x1), min(H, y1)
    if x1 - x0 < 8 or y1 - y0 < 8: return o
    refc = cv2.resize(rimg[y0:y1, x0:x1], (400, max(8, int(400 * (y1 - y0) / (x1 - x0)))), interpolation=cv2.INTER_AREA)
    sm = cv2.resize(o, (400, max(8, int(400 * o.shape[0] / o.shape[1]))), interpolation=cv2.INTER_AREA)
    a = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32); b = cv2.cvtColor(refc, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    ma, sa, mb, sb = a.mean(0), a.std(0) + 1e-3, b.mean(0), b.std(0) + 1e-3
    gain = 1 + k * (np.clip(sb / sa, .6, 1.6) - 1); off = k * (mb - ma)
    lab = cv2.cvtColor(o, cv2.COLOR_BGR2LAB).astype(np.float32); lab = (lab - ma) * gain + ma + off
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

def save_plate(name, img, rect, lvl, fea=True, q=88, mask=None, first=False):
    if fea:
        Image.fromarray(cv2.cvtColor(feather(img, mask=mask), cv2.COLOR_BGRA2RGBA)).save(os.path.join(OUT, name + '.webp'), quality=q, method=4); src = name + '.webp'
    else:
        cv2.imwrite(os.path.join(OUT, name + '.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 90]); src = name + '.jpg'
    x = {'src': 'assets/' + src, 'r': [round(v, 2) for v in rect], 'lvl': lvl, 'px': img.shape[1]}
    LAY.insert(0, x) if first else LAY.append(x)
    print(name, img.shape[1], 'x', img.shape[0], 'merc m/px %.0f' % (rect[2] * U / img.shape[1]))

rd = lambda n: cv2.imread(os.path.join(F, n), cv2.IMREAD_COLOR)
# full-height world (so the tall vertical opening shot has no empty bands)
for i in range(5):
    b = (20 + 32 * i, -85, 52 + 32 * i, 85); im = rd('gw%d.jpg' % i)
    if im is None: im = rd('wide%d.jpg' % i); b = (20 + 32 * i, -55, 52 + 32 * i, 65)
    if im is None: print('MISSING world tile', i); continue
    o, r = warp(im, b, 1600); o = lift(o, 1.18, 0, 6); WARPED['gw%d' % i] = (o, r); save_plate('gw%d' % i, o, r, -1, fea=False)
CTX = {'ctx_tr': (24, 35, 38, 44), 'ctx_nz': (165, -48, 180, -33.5), 'ctx_kz': (64, 39, 84, 56), 'ctx_sl': (78, 5, 83.5, 11), 'ctx_mm': (92, 14, 100, 23)}
for n, b in CTX.items():
    im = rd(n + '.jpg')
    if im is None: print('MISSING', n); continue
    o, r = warp(im, b, min(im.shape[1], 3000)); o = lift(o, 1.18, 0, 6); WARPED[n] = (o, r); save_plate(n, o, r, 0, q=90)
REG = {'reg_tr': ((27.5, 38.6, 34.5, 41.8), 'ctx_tr'), 'reg_sl': ((79.4, 5.8, 82.0, 10.0), 'ctx_sl'), 'reg_mm': ((94.8, 16.2, 97.6, 20.6), 'ctx_mm'),
       'cl_sl2': ((79.76, 6.72, 80.02, 7.08), 'reg_sl'), 'cl_mm': ((96.05, 19.68, 96.22, 19.86), 'reg_mm')}
for n, (b, ref) in REG.items():
    im = rd(n + '.jpg')
    if im is None: print('MISSING', n); continue
    lvl = 1 if n.startswith('reg') else 2
    o, r = warp(im, b, min(im.shape[1], 3000)); o = lift(o, 1.12, 1.0, 6)
    if ref in WARPED: o = match_to(o, r, ref, .85 if lvl == 1 else .75)
    WARPED[n] = (o, r); save_plate(n, o, r, lvl)

def path_d(g, nd=1, close=True):
    out = []
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        if p.geom_type in ('LineString', 'LinearRing'):
            c = np.asarray(p.coords); out.append('M' + ' L'.join(f'{x:.{nd}f},{y:.{nd}f}' for x, y in c)); continue
        for ring in [p.exterior] + list(p.interiors):
            c = np.asarray(ring.coords); out.append('M' + ' L'.join(f'{x:.{nd}f},{y:.{nd}f}' for x, y in c) + ('Z' if close else ''))
    return ' '.join(out)
z = zipfile.ZipFile(os.path.join(F, 'countries.zip')); nm = [f for f in z.namelist() if f.endswith('.shp')][0][:-4]
sh = shapefile.Reader(shp=io.BytesIO(z.read(nm + '.shp')), shx=io.BytesIO(z.read(nm + '.shx')), dbf=io.BytesIO(z.read(nm + '.dbf')))
CO = {}
for sr in sh.iterShapeRecords():
    a3 = sr.record['ADM0_A3']
    if a3 in ('TUR', 'NZL', 'KAZ', 'LKA', 'MMR'): CO[a3] = shape(sr.shape.__geo_interface__)
paths = {}
WORLD = box(LON0 + .01, -84.9, LON1 - .01, 84.9)
for a3, tol in (('TUR', .6), ('NZL', .6), ('KAZ', 1.0), ('LKA', .25), ('MMR', .5)):
    g = CO[a3].intersection(WORLD); paths['C_' + a3] = path_d(tw(g).simplify(tol).buffer(0), 1)
# Naypyidaw's 20-lane road (OSM via Nominatim)
HW = None
for n in ('n_highway.json',):
    p = os.path.join(F, n)
    if os.path.exists(p):
        d = json.load(open(p)); ls = []
        for ft in d.get('features', []):
            g = shape(ft['geometry'])
            if g.geom_type in ('LineString', 'MultiLineString'): ls += list(getattr(g, 'geoms', [g]))
            elif g.geom_type in ('Polygon', 'MultiPolygon'): ls += [LineString(pp.exterior.coords) for pp in getattr(g, 'geoms', [g])]
        if ls:
            m = linemerge(MultiLineString(ls)); HW = max(getattr(m, 'geoms', [m]), key=lambda l: l.length)
            print('highway parts', len(ls), 'longest km', round(HW.length * 111, 2), 'ends', [tuple(round(v, 4) for v in HW.coords[0]), tuple(round(v, 4) for v in HW.coords[-1])])
if HW is None:   # Nominatim had no geometry: the wide boulevard traced by hand on the Sentinel-2 plate (cl_mm), NE of the Hluttaw office point
    HW = LineString([(96.1074, 19.7846), (96.1123, 19.7792), (96.1250, 19.7770), (96.1326, 19.7759), (96.1414, 19.7669)])
paths['HW'] = path_d(tw(HW), 2)
PTS = {'istanbul': (28.9784, 41.0082), 'ankara': (32.8597, 39.9334), 'auckland': (174.7633, -36.8485), 'wellington': (174.7762, -41.2865),
       'almaty': (76.8897, 43.2389), 'astana': (71.4491, 51.1694), 'colombo': (79.8612, 6.9271), 'kotte': (79.9187, 6.8868),
       'yangon': (96.1735, 16.8409), 'christchurch': (172.6362, -43.5321), 'naypyidaw': (96.1150, 19.7475), 'hw': tuple(HW.interpolate(.5, normalized=True).coords[0]),
       'hw0': tuple(HW.coords[0]), 'hw1': tuple(HW.coords[-1]),
       'tr': (35.0, 39.0), 'nz': (172.5, -41.5), 'kz': (67.5, 48.0), 'sl': (80.7, 7.8), 'mm': (96.0, 21.5)}
PT = {k: [round(float(v), 2) for v in W(*c)] for k, c in PTS.items()}
json.dump({'W': round(WW, 1), 'H': round(HH, 1), 'U': U, 'layers': LAY, 'paths': paths, 'pt': PT}, open(os.path.join(OUT, '..', 'map.json'), 'w'))
print('world', round(WW), round(HH), 'paths', {k: len(v) for k, v in paths.items()})

# Map for "You can't drive to these 5 places in America" (18 Dec 2026).
# One Web-Mercator world (500 m per world unit, lon -170..-88, lat 30..73), a pyramid of plates:
# Blue Marble context (2 tiles), Sentinel-2 cloudless region plates (~100-140 m/px) and close plates
# (NAIP 4-11 m in the lower 48, Sentinel-2 10 m in Alaska and BC), all feathered WebP with alpha.
# Paths: OSRM driving routes, OSM (Overpass) trail + Juneau roads, Census cartographic boundaries.
# usage: python3 prep_nodr.py <nodr-map dir> <out assets dir>
import sys, os, json, math, zipfile, io
import numpy as np, cv2, shapefile
from PIL import Image
from shapely.geometry import shape, Point, LineString, MultiLineString, box
from shapely.ops import unary_union, transform, linemerge
Image.MAX_IMAGE_PIXELS = None
F, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
R = 6378137.0; U = 500.0
LON0, LAT0, LON1, LAT1 = -170.0, 73.0, -88.0, 30.0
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
    """4326 image with bbox b=(lon0,lat0,lon1,lat1) -> mercator image ow px wide; returns image + world rect."""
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

LAY = []
WARPED = {}
def match_to(o, rect, ref, mask=None, k=.8):
    # colour-match a plate to the layer under it (LAB mean/std over the overlap), so plate edges don't show
    rimg, rr = WARPED[ref]; H, Wd = rimg.shape[:2]
    x0 = int((rect[0] - rr[0]) / rr[2] * Wd); y0 = int((rect[1] - rr[1]) / rr[3] * H); x1 = int((rect[0] + rect[2] - rr[0]) / rr[2] * Wd); y1 = int((rect[1] + rect[3] - rr[1]) / rr[3] * H)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(Wd, x1), min(H, y1)
    if x1 - x0 < 8 or y1 - y0 < 8: return o
    refc = cv2.resize(rimg[y0:y1, x0:x1], (400, max(8, int(400 * (y1 - y0) / (x1 - x0)))), interpolation=cv2.INTER_AREA)
    sm = cv2.resize(o, (400, max(8, int(400 * o.shape[0] / o.shape[1]))), interpolation=cv2.INTER_AREA)
    a = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32); b = cv2.cvtColor(refc, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    if mask is not None:
        mm = cv2.resize(mask.astype(np.float32), (sm.shape[1], sm.shape[0])).reshape(-1) > .5; a = a[mm]
    ma, sa, mb, sb = a.mean(0), a.std(0) + 1e-3, b.mean(0), b.std(0) + 1e-3
    gain = 1 + k * (np.clip(sb / sa, .6, 1.6) - 1); off = k * (mb - ma)
    lab = cv2.cvtColor(o, cv2.COLOR_BGR2LAB).astype(np.float32); lab = (lab - ma) * gain + ma + off
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
def save_plate(name, img, rect, lvl, fea=True, q=88, mask=None, first=False):
    if fea:
        Image.fromarray(cv2.cvtColor(feather(img, mask=mask), cv2.COLOR_BGRA2RGBA)).save(os.path.join(OUT, name + '.webp'), quality=q, method=4); src = name + '.webp'
    else:
        cv2.imwrite(os.path.join(OUT, name + '.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 90]); src = name + '.jpg'
    (LAY.insert(0, x) if first else LAY.append(x)) if (x := {'src': 'assets/' + src, 'r': [round(v, 2) for v in rect], 'lvl': lvl, 'px': img.shape[1]}) else None; print(name, img.shape[1], 'x', img.shape[0], 'm/px %.0f' % (rect[2] * U / img.shape[1]))

rd = lambda n: cv2.imread(os.path.join(F, n), cv2.IMREAD_COLOR)
# context: Blue Marble shaded relief + bathymetry, two tiles
for n, b in (('ctx_w', (-170, 30, -129, 73)), ('ctx_e', (-129, 30, -88, 73))):
    im, r = warp(rd(n + '.jpg'), b, 3000); im = lift(im, 1.18, 0, 6); WARPED[n] = (im, r); save_plate(n, im, r, 0, fea=False)
BB = {'reg_nwa': (-96.8, 48.15, -93.6, 50.15), 'reg_sup': (-114.2, 35.1, -111.2, 37.3), 'reg_pr': (-124.4, 48.0, -121.4, 50.0), 'reg_utq': (-160, 68.8, -145, 72.0), 'reg_jnu': (-136.4, 57.6, -132.4, 59.4),
      'cl_pr': (-123.15, 48.94, -122.70, 49.12), 'cl_utq': (-157.0, 71.18, -156.5, 71.36), 'cl_jnu': (-134.75, 58.20, -134.25, 58.45), 'cl_nwa': (-95.40, 49.0, -94.95, 49.40), 'cl_sup': (-112.76, 36.14, -112.66, 36.27)}
BB['mid_sup'] = (-112.80, 36.12, -112.62, 36.28)
ORDER = ['reg_nwa', 'reg_sup', 'reg_pr', 'reg_utq', 'reg_jnu', 'mid_sup', 'cl_pr', 'cl_utq', 'cl_jnu', 'cl_nwa', 'cl_sup']
for n in ORDER:
    b = BB[n]; im = rd(n + '.jpg')
    if im is None: print('MISSING', n); continue
    naip = n in ('cl_nwa', 'cl_sup', 'mid_sup')
    lvl = 1 if n.startswith('reg') else 2
    o, r = warp(im, b, min(im.shape[1], 3000))
    mask = None
    if naip:   # NAIP has no data outside the US (black): make it transparent with a soft edge
        v = (o.astype(np.int32).sum(2) > 24).astype(np.uint8)
        v = cv2.erode(v, np.ones((9, 9), np.uint8)); mask = cv2.GaussianBlur(v.astype(np.float32), (0, 0), 6)
        o = lift(o, 1.1, 1.2, 4)
    else: o = lift(o, 1.12, 1.0, 6)
    REF = {'reg_jnu': 'ctx_w', 'reg_utq': 'ctx_w', 'reg_nwa': 'ctx_e', 'reg_sup': 'ctx_e', 'reg_pr': 'ctx_e', 'mid_sup': 'reg_sup', 'cl_sup': 'mid_sup', 'cl_nwa': 'reg_nwa', 'cl_pr': 'reg_pr', 'cl_utq': 'reg_utq', 'cl_jnu': 'reg_jnu'}
    if REF.get(n) in WARPED: o = match_to(o, r, REF[n], mask, .85 if lvl == 1 else .75)
    WARPED[n] = (o, r)
    save_plate(n, o, r, lvl, mask=mask)
# far context for the widest shots (whole continent), drawn first
for i in range(4):
    b = (-180 + 32.5 * i, 5, -147.5 + 32.5 * i, 80); im = rd('wide%d.jpg' % i)
    if im is None: print('MISSING wide', i); continue
    o, r = warp(im, b, 1600); save_plate('wide%d' % i, lift(o, 1.18, 0, 6), r, -1, fea=False, first=True)

def shp_from_zip(p):
    z = zipfile.ZipFile(p); n = [f for f in z.namelist() if f.endswith('.shp')][0][:-4]
    return shapefile.Reader(shp=io.BytesIO(z.read(n + '.shp')), shx=io.BytesIO(z.read(n + '.shx')), dbf=io.BytesIO(z.read(n + '.dbf')))

def path_d(g, nd=1, close=True):
    out = []
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        if p.geom_type in ('LineString', 'LinearRing'):
            c = np.asarray(p.coords); out.append('M' + ' L'.join(f'{x:.{nd}f},{y:.{nd}f}' for x, y in c)); continue
        for ring in [p.exterior] + list(p.interiors):
            c = np.asarray(ring.coords); out.append('M' + ' L'.join(f'{x:.{nd}f},{y:.{nd}f}' for x, y in c) + ('Z' if close else ''))
    return ' '.join(out)

ST = {}
for sr in shp_from_zip(os.path.join(F, 'state.zip')).iterShapeRecords(): ST[sr.record['STUSPS']] = shape(sr.shape.__geo_interface__)
CO = {}
for sr in shp_from_zip(os.path.join(F, 'county.zip')).iterShapeRecords():
    if sr.record['GEOID'] in ('02110',): CO[sr.record['GEOID']] = shape(sr.shape.__geo_interface__)
WORLD = box(LON0, LAT1, LON1, LAT0)
L48 = [k for k in ST if k not in ('HI', 'PR', 'VI', 'GU', 'AS', 'MP')]
US = unary_union([ST[k].intersection(WORLD) for k in L48]).buffer(0)
paths = {}
paths['US'] = path_d(tw(US).simplify(3.5).buffer(0), 0)
ANG = ST['MN'].intersection(box(-95.6, 49.0005, -94.6, 49.6)).buffer(0)
paths['ANG'] = path_d(tw(ANG).simplify(.05), 2)
wa = ST['WA']; PRP = [p for p in wa.geoms if p.contains(Point(-123.06, 48.98))][0]
paths['PRP'] = path_d(tw(PRP).simplify(.02), 2)
paths['JNU'] = path_d(tw(CO['02110']).simplify(.15), 2)
# Rhode Island to scale next to Juneau: local km at RI -> mercator units at Juneau's latitude
ri = max(ST['RI'].geoms, key=lambda p: p.area) if ST['RI'].geom_type == 'MultiPolygon' else ST['RI']
ri = unary_union([p for p in getattr(ST['RI'], 'geoms', [ST['RI']]) if p.area > 0.002])
rc = ri.centroid; kri = 111.32 * math.cos(math.radians(rc.y)); kla = 110.57
per_km = 1000 / U / math.cos(math.radians(58.42))
def ri_t(x, y, z=None):
    return ((np.asarray(x) - rc.x) * kri * per_km, (rc.y - np.asarray(y)) * kla * per_km)
RIW = transform(ri_t, ri).simplify(.1)      # centred on (0,0); the template places it
paths['RI'] = path_d(RIW, 2)
jarea = CO['02110']; print('Juneau poly area ratio vs RI (km2 approx):', round(transform(lambda x, y, z=None: (np.asarray(x) * 111.32 * math.cos(math.radians(58.4)), np.asarray(y) * 110.57), jarea).area), round(transform(lambda x, y, z=None: (np.asarray(x) * kri, np.asarray(y) * kla), ri).area))

def osrm(n):
    d = json.load(open(n if os.path.isabs(n) else os.path.join(F, n))); c = d['routes'][0]['geometry']['coordinates']; print(n, 'km', round(d['routes'][0]['distance'] / 1000, 1))
    return LineString(c)
for k, n in (('RNWA', 'r_nwa.json'), ('RPR', 'r_pr.json'), ('RDAL', 'r_dalton.json')):
    g = tw(osrm(n)).simplify(.03 if k != 'RDAL' else .3); paths[k] = path_d(g, 2)
def ovp(n):
    d = json.load(open(n if os.path.isabs(n) else os.path.join(F, n))); ls = [LineString([(p['lon'], p['lat']) for p in e['geometry']]) for e in d['elements'] if e.get('type') == 'way' and len(e.get('geometry', [])) > 1]
    print(n, len(ls), 'ways', [e.get('tags', {}).get('name') for e in d['elements']][:8]); return ls
import heapq
def route_on(ls, a, b):
    """shortest path through a set of OSM ways from point a to point b (lon, lat)"""
    G = {}
    for l in ls:
        c = [(round(x, 6), round(y, 6)) for x, y in l.coords]
        for p, q in zip(c, c[1:]):
            d = math.hypot((p[0] - q[0]) * math.cos(math.radians(p[1])), p[1] - q[1]); G.setdefault(p, []).append((q, d)); G.setdefault(q, []).append((p, d))
    near = lambda t: min(G, key=lambda n: math.hypot((n[0] - t[0]) * math.cos(math.radians(t[1])), n[1] - t[1]))
    s0, s1 = near(a), near(b); dist = {s0: 0}; prev = {}; h = [(0, s0)]
    while h:
        d, n = heapq.heappop(h)
        if n == s1: break
        if d > dist.get(n, 1e9): continue
        for m, w in G[n]:
            if d + w < dist.get(m, 1e9): dist[m] = d + w; prev[m] = n; heapq.heappush(h, (d + w, m))
    pth = [s1]
    while pth[-1] != s0: pth.append(prev[pth[-1]])
    return LineString(pth[::-1])
TRF = None if os.path.exists(os.path.join(F, 'r_trail.json')) else next((n for n in ('o_trail2.json', 'o_trail2b.json') if os.path.exists(os.path.join(F, n)) and os.path.getsize(os.path.join(F, n)) > 200), None)
TR = ovp(TRF) if TRF else []
if TR:
    trl = route_on(TR, (-112.7096, 36.1625), (-112.6891, 36.2369)); print('trail km', round(trl.length * 111 * .85, 1))
    paths['TRAIL'] = path_d(tw(trl).simplify(.004), 3)
elif os.path.exists(os.path.join(F, 'r_trail.json')):
    trl = osrm('r_trail.json'); print('trail (router) km', round(trl.length * 111 * .85, 1)); paths['TRAIL'] = path_d(tw(trl).simplify(.004), 3)
else: paths['TRAIL'] = ''

JRF = next((n for n in ('o_jnu.json', 'o_jnu_b.json') if os.path.exists(os.path.join(F, n)) and os.path.getsize(os.path.join(F, n)) > 200), None); JR = ovp(JRF) if JRF else []; paths['JRD'] = path_d(tw(MultiLineString(JR)).simplify(.02), 2) if JR else ''
JRE = None
JRO = [osrm(n) for n in ('r_jn_n.json', 'r_jn_s.json', 'r_jn_d.json') if os.path.exists(os.path.join(F, n))]
if JRO:
    paths['JRD'] = path_d(tw(MultiLineString(JRO)).simplify(.02), 2); JRE = JRO[0].coords[-1]
elif JR:   # northernmost road end (where Glacier Highway stops)
    pts = [c for l in JR for c in l.coords]; JRE = max(pts, key=lambda c: c[1])

PTS = {'nwa': (-95.06, 49.345), 'warroad': (-95.314, 48.905), 'sup': (-112.6891, 36.2369), 'hilltop': (-112.7096, 36.1625), 'pr': (-123.07, 48.985), 'blaine': (-122.745, 48.993),
       'utq': (-156.7886, 71.2906), 'deadhorse': (-148.46, 70.20), 'jnu': (-134.4197, 58.3019), 'jnuend': JRE or (-134.92, 58.66), 'icefield': (-134.25, 58.65),
       'canada_nwa': (-95.75, 49.55), 'canada_pr': (-123.03, 49.035), 'mn': (-94.6, 47.4), 'ak': (-151.0, 64.5), 'usa': (-100.5, 40.0), 'can': (-110.0, 57.0)}
PT = {k: [round(float(v), 2) for v in W(*c)] for k, c in PTS.items()}
json.dump({'W': round(WW, 1), 'H': round(HH, 1), 'U': U, 'layers': LAY, 'paths': paths, 'pt': PT}, open(os.path.join(OUT, '..', 'map.json'), 'w'))
print('world', round(WW), round(HH), 'paths', {k: len(v) for k, v in paths.items()})

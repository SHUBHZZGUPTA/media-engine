# Agra-escape Short: map prep (orthographic plate of India + 1666 territory overlays, approximate).
# Usage: python3 prep.py <fetch_dir_tiles> <global_jpg> <out_dir>
import json, os, sys, math
import numpy as np, cv2
from PIL import Image
from shapely.geometry import shape, Polygon, MultiPolygon, LineString
from shapely.ops import unary_union, transform

RD, GLP, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
LAT0, LON0, R = 22.5, 79.0, 12000.0
CX0, CX1, CY0, CY1 = -4500.0, 4500.0, -7000.0, 7000.0
DX0, DX1, DY0, DY1 = -2000.0, 2000.0, -1750.0, 1850.0
W, H = CX1 - CX0, CY1 - CY0
p0, l0 = math.radians(LAT0), math.radians(LON0)

def proj(lon, lat):
    p, l = np.radians(lat), np.radians(lon)
    x = R * np.cos(p) * np.sin(l - l0)
    y = R * (math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(l - l0))
    return x, y
def world(lon, lat):
    x, y = proj(lon, lat); return x - CX0, CY1 - y
def inv(X, Y):
    rho = np.hypot(X, Y); c = np.arcsin(np.clip(rho / R, -1, 1))
    lat = np.arcsin(np.cos(c) * math.sin(p0) + np.where(rho > 0, Y * np.sin(c) * math.cos(p0) / np.maximum(rho, 1e-9), 0))
    lon = l0 + np.arctan2(X * np.sin(c), rho * np.cos(c) * math.cos(p0) - Y * np.sin(c) * math.sin(p0))
    return np.degrees(lon), np.degrees(lat)

def load(p): return cv2.cvtColor(cv2.imread(p, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32)
GL = load(GLP)
MID = load(os.path.join(RD, 'rb_mid.jpg'))   # lon 50..110, lat -5..45
TBOX = {}
for r, (la0, la1) in enumerate([(14, 20), (20, 26), (26, 32)]):
    for c, (lo0, lo1) in enumerate([(70, 79), (79, 88)]): TBOX[f'rb_{r}{c}'] = (lo0, lo1, la0, la1)
TL = {k: load(os.path.join(RD, k + '.jpg')) for k in TBOX}

def sample(lon, lat):
    lon = (lon + 180) % 360 - 180
    out = np.zeros(lon.shape + (3,), np.float32)
    def put(img, lo0, lo1, la0, la1, m):
        h, w = img.shape[:2]
        u = ((lon - lo0) / (lo1 - lo0) * w - .5).astype(np.float32); v = ((la1 - lat) / (la1 - la0) * h - .5).astype(np.float32)
        s = cv2.remap(img, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out[m] = s[m]
    put(GL, -180, 180, -90, 90, np.ones(lon.shape, bool))
    put(MID, 50, 110, -5, 45, (lon > 50) & (lon < 110) & (lat > -5) & (lat < 45))
    for k, (a, b, c, d) in TBOX.items():
        put(TL[k], a, b, c, d, (lon >= a) & (lon <= b) & (lat >= c) & (lat <= d))
    return out

def plate(x0, x1, y0, y1, w, h):
    X, Y = np.meshgrid(np.linspace(x0, x1, w, dtype=np.float32), np.linspace(y1, y0, h, dtype=np.float32))
    lon, lat = inv(X, Y)
    img = sample(lon, lat); rho = np.hypot(X, Y)
    if rho.max() <= R * .98: return img
    glow = np.exp(-np.clip(rho - R, 0, None) / (R * .035))[..., None]
    space = np.array([6, 10, 24], np.float32) + glow * np.array([70, 140, 255], np.float32) * .85
    inside = (rho <= R)[..., None]
    rim = np.clip(1 - (R - rho) / (R * .02), 0, 1)[..., None] * inside
    img = img * inside + space * (1 - inside)
    return img * (1 - rim * .35) + np.array([120, 180, 255], np.float32) * rim * .35

def grade(img):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    ocean = np.clip((b - np.maximum(r, g) - 8) / 30, 0, 1)[..., None]
    land = np.clip((img - 128) * 1.14 + 128 + 14, 0, 255)
    oc = np.clip((img - 128) * 1.08 + 128 + 14, 0, 255) * 1.06
    return np.clip(land * (1 - ocean) + oc * ocean, 0, 255).astype(np.uint8)

# ---------- vectors ----------
NE = json.load(open('/home/claude/work/ne/ne_10m_admin_0_countries.geojson'))
land = unary_union([shape(f['geometry']).buffer(0) for f in NE['features']
                    if shape(f['geometry']).bounds[0] < 100 and shape(f['geometry']).bounds[2] > 55 and shape(f['geometry']).bounds[1] < 40 and shape(f['geometry']).bounds[3] > 4]).buffer(0.02)
# 1666, approximate (schematic): Mughal Empire and Shivaji Maharaj's territory
MUGHAL = Polygon([(60, 20), (60, 25.2), (61.8, 26.5), (63.5, 29.4), (66.0, 31.5), (66.5, 34.4), (69.0, 36.2), (71.5, 36.6), (74.5, 36.9), (77.5, 35.4), (79.2, 34.3), (79.0, 32.4),
                  (78.9, 31.2), (80.2, 30.3), (80.1, 28.9), (82.0, 27.9), (84.1, 27.4), (86.0, 26.6), (88.1, 26.4), (89.8, 26.3), (90.6, 25.3), (92.2, 24.9), (92.3, 23.0), (92.0, 21.9),
                  (92.5, 20.5), (90, 18.5), (86.5, 18.0), (85.3, 19.3), (84.2, 19.5), (82.5, 19.0), (81.0, 19.3), (79.8, 19.6), (78.4, 19.0), (77.0, 18.4), (75.8, 18.2), (75.0, 18.7),
                  (74.5, 19.2), (74.25, 19.75), (73.8, 20.1), (73.2, 20.2), (72.0, 20.2), (70, 19.5)])
MARATHA = Polygon([(72.3, 19.45), (73.2, 19.5), (73.85, 19.3), (74.3, 18.75), (74.35, 18.2), (74.2, 17.6), (74.05, 16.9), (73.95, 16.1), (73.5, 15.75), (72.5, 15.9)])
G = {'MUG': MUGHAL.intersection(land).difference(MARATHA.buffer(0.03)), 'MAR': MARATHA.intersection(land)}
def pj(geom):
    def fn(x, y, z=None):
        X, Y = proj(np.asarray(x), np.asarray(y)); return X - CX0, CY1 - Y
    return transform(fn, geom)
PG = {k: pj(g).simplify(1.0, preserve_topology=True) for k, g in G.items()}
def chaikin(c, n=2, closed=True):
    c = np.asarray(c, float)
    for _ in range(n):
        if closed: a, b = c, np.roll(c, -1, 0)
        else: a, b = c[:-1], c[1:]
        q, r = .75 * a + .25 * b, .25 * a + .75 * b
        m = np.empty((len(q) * 2, 2)); m[0::2], m[1::2] = q, r
        c = m if closed else np.vstack([c[:1], m, c[-1:]])
    return c
def path_d(geom, min_area=40):
    polys = [geom] if isinstance(geom, Polygon) else list(getattr(geom, 'geoms', []))
    out = []
    for p in polys:
        if p.area < min_area: continue
        for ring in [p.exterior] + list(p.interiors):
            c = chaikin(np.asarray(ring.coords)[:-1])
            out.append('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in c) + 'Z')
    return ''.join(out)
def route_d(pts, n=3):
    c = chaikin(np.array([world(*p) for p in pts], float), n, False)
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in c), [[round(float(x), 1), round(float(y), 1)] for x, y in c]

PTS = {'pune': (73.86, 18.52), 'purandar': (73.98, 18.28), 'rajgad': (73.68, 18.25), 'raigad': (73.44, 18.23), 'agra': (78.01, 27.18), 'aurangabad': (75.34, 19.88),
       'burhanpur': (76.23, 21.31), 'gwalior': (78.18, 26.22), 'mathura': (77.67, 27.49), 'allahabad': (81.85, 25.44), 'benares': (83.0, 25.32), 'gaya': (85.0, 24.79),
       'puri': (85.83, 19.81), 'golconda': (78.40, 17.38), 'delhi': (77.21, 28.61), 'center': (78.5, 22.8), 'mug_c': (78.3, 24.3), 'mar_c': (73.7, 17.9), 'south': (76.3, 23.0)}
PT = {k: [round(float(v), 1) for v in world(*ll)] for k, ll in PTS.items()}
NORTH = [PTS['pune'], PTS['aurangabad'], PTS['burhanpur'], (77.1, 22.6), (77.7, 24.1), PTS['gwalior'], PTS['agra']]
HOME = [PTS['agra'], PTS['mathura'], (79.6, 26.6), PTS['allahabad'], PTS['benares'], PTS['gaya'], (86.0, 22.6), PTS['puri'], (83.3, 19.0), (80.8, 18.2), PTS['golconda'], (76.2, 17.6), PTS['rajgad']]
ARMY = [PTS['delhi'], PTS['agra'], (77.6, 24.0), PTS['burhanpur'], PTS['aurangabad'], PTS['purandar']]
SOUTHX = [PTS['agra'], (77.6, 24.6), (76.6, 22.2), (75.4, 20.2)]
routes, rpts = {}, {}
for k, v, n in (('north', NORTH, 3), ('home', HOME, 3), ('army', ARMY, 3), ('southx', SOUTHX, 2)): routes[k], rpts[k] = route_d(v, n)

dw, dh = int(DX1 - DX0), int(DY1 - DY0)
Image.fromarray(grade(plate(DX0, DX1, DY0, DY1, dw, dh))).save(os.path.join(OUT, 'detail.jpg'), quality=90)
cs = 3.0
Image.fromarray(grade(plate(CX0, CX1, CY0, CY1, int(W / cs), int(H / cs)))).save(os.path.join(OUT, 'context.jpg'), quality=88)
M = {'cities': [], 'W': W, 'H': H, 'detail': [DX0 - CX0, CY1 - DY1, dw, dh], 'context': [0, 0, W, H], 'R': R,
     'paths': {k: path_d(PG[k]) for k in PG}, 'routes': routes, 'rpts': rpts, 'bbox': {k: [round(v, 1) for v in PG[k].bounds] for k in PG}, 'pt': PT}
json.dump(M, open(os.path.join(OUT, 'map.json'), 'w'))
print('world', W, H, 'detail', dw, dh, {k: len(v) for k, v in M['paths'].items()}); print(PT)

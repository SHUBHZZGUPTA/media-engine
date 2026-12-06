# Camera framing per country: centre (lon, lat), distance and view offset so the shape fills the free box
# (x 80..1000, y 380..1170: below the title, above the caption band) on a portrait 1080x1920, fov 30 camera.
import json, math, numpy as np
from PIL import Image
A = '/home/claude/work/quiz/art/'; M = json.load(open(A + 'countries.json'))
ORDER = ['BRA', 'FRA', 'NOR', 'ZAF', 'PRT', 'JPN', 'ARG', 'CHL']
FOV = 30; ASP = 1080 / 1920; TV = math.tan(math.radians(FOV / 2)); TH = TV * ASP
BOX = (80, 1000, 380, 1170); BCX, BCY = (BOX[0] + BOX[1]) / 2, (BOX[2] + BOX[3]) / 2
def v(lon, lat):  # same convention as the template's ll()
    ph, th = math.radians(lon + 180), math.radians(90 - lat)
    return np.array([-math.cos(ph) * math.sin(th), math.cos(th), math.sin(ph) * math.sin(th)])
def pts(K):
    f = np.asarray(Image.open(A + f'fx_{K}.png'))[..., 0]; lo0, la0, lo1, la1 = M[K]['patch']; h, w = f.shape
    ys, xs = np.nonzero(f[::8, ::8] > 127); ys = ys * 8; xs = xs * 8
    return np.stack([lo0 + (xs + .5) / w * (lo1 - lo0), la1 - (ys + .5) / h * (la1 - la0)], 1)
def project(P, lon, lat, d):
    c = v(lon, lat) * d; f = -c / np.linalg.norm(c); up = np.array([0, 1, 0.])
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    Q = np.array([v(a, b) for a, b in P]) - c
    z = Q @ f; x = (Q @ r) / z / TH; y = (Q @ u) / z / TV
    return (x + 1) / 2 * 1080, (1 - y) / 2 * 1920
out = {'order': ORDER, 'cams': {}, 'glide': []}
TALL = {'ARG': (80, 1000, 330, 1300), 'CHL': (80, 1000, 330, 1300), 'NOR': (80, 1000, 340, 1240), 'JPN': (80, 1000, 350, 1220)}
for K in ORDER:
    BOX = TALL.get(K, (80, 1000, 380, 1170)); BCY = (BOX[2] + BOX[3]) / 2
    P = pts(K); lon, lat = M[K]['centre']
    for _ in range(4):   # re-centre on the projected bbox
        X, Y = project(P, lon, lat, 3)
        cx, cy = (X.min() + X.max()) / 2, (Y.min() + Y.max()) / 2
        lon += (cx - 540) / 1080 * 20 / (1 + 0 * lat); lat -= (cy - 960) / 1920 * 20
        # small Newton-ish steps are enough at d=3
    lo, hi = 1.05, 8
    for _ in range(40):
        d = (lo + hi) / 2; X, Y = project(P, lon, lat, d)
        if (X.max() - X.min()) <= BOX[1] - BOX[0] and (Y.max() - Y.min()) <= BOX[3] - BOX[2]: hi = d
        else: lo = d
    d = hi; X, Y = project(P, lon, lat, d); cy = (Y.min() + Y.max()) / 2; cx = (X.min() + X.max()) / 2
    oy = round(960 - BCY + (cy - 960), 1)   # setViewOffset shift that moves the shape centre to the box centre
    out['cams'][K] = {'lon': round(float(lon), 3), 'lat': round(float(lat), 3), 'dist': round(float(d), 4), 'oy': float(oy), 'w': int(X.max() - X.min()), 'h': int(Y.max() - Y.min()), 'cx': int(cx)}
prev = (-45.0, -12.0)   # opening pose centre
for K in ORDER:
    c = out['cams'][K]; a = v(*prev); b = v(c['lon'], c['lat']); ang = math.degrees(math.acos(max(-1, min(1, a @ b))))
    out['glide'].append(round(min(2.5, max(1.35, 1.2 + ang / 180 * 1.4)), 2)); prev = (c['lon'], c['lat'])
out['open'] = {'lon': -45.0, 'lat': -12.0, 'dist': 4.3, 'oy': 0}
json.dump(out, open('cam.json', 'w'), indent=1)
for K in ORDER: print(K, out['cams'][K])
print('glides', out['glide'])

# Build the HyperFrames project for "You can't drive to these 5 places in America" (18 Dec 2026).
# Usage: python3 build.py <out_dir> [hi]
import json, os, sys, shutil, math
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; HI = len(sys.argv) > 2 and sys.argv[2] == 'hi'
S = json.load(open(os.path.join(HERE, 'script_hi.json' if HI else 'script.json'))); TIM = json.load(open(os.path.join(HERE, 'audio_hi/timing.json' if HI else 'audio/timing.json')))
MAP = json.load(open(os.path.join(HERE, 'map.json')))
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
DUR = round(TIM['lines'][-1]['end'] + .2, 3)
chunks, Cd = [], {}
for li, L in enumerate(S['lines']):
    for ci, txt in enumerate(L['chunks']):
        tk = TIM['lines'][li]['chunks'][ci]['tok']; caps = txt.split(' ')
        wt = [round(tk[min(len(tk) - 1, int(k * len(tk) / len(caps)))] - .03, 3) for k in range(len(caps))]
        sn = round(tk[0] - .06, 3); chunks.append({'txt': txt, 'sn': sn, 'wt': wt}); Cd[f'{li}.{ci}'] = round(tk[0], 3)
for i, c in enumerate(chunks): c['en'] = chunks[i + 1]['sn'] if i < len(chunks) - 1 else DUR - .45
def C(li, ci=0, off=0.0): return round(Cd[f'{li}.{ci}'] + off, 3)
P = MAP['pt']
R = 6378137.0; U = MAP['U']
def Wp(lon, lat):
    mx = lambda l: R * math.radians(l); my = lambda l: R * math.log(math.tan(math.pi / 4 + math.radians(l) / 2))
    return [(mx(lon) - mx(-170)) / U, (my(73) - my(lat)) / U]
def gk(km, lat): return km * 1000 / U / math.cos(math.radians(lat))        # ground km -> world units at a latitude
mid = lambda a, b, f=.5: [P[a][0] + (P[b][0] - P[a][0]) * f, P[a][1] + (P[b][1] - P[a][1]) * f]
xs = [P[k][0] for k in ('nwa', 'sup', 'pr', 'utq', 'jnu')]; ys = [P[k][1] for k in ('nwa', 'sup', 'pr', 'utq', 'jnu')]
WIDE = dict(x=(min(xs) + max(xs)) / 2, y=(min(ys) + max(ys)) / 2 + 300, w=max((max(xs) - min(xs)) * 1.3, (max(ys) - min(ys)) * 1.2))
K = [dict(at=0, dur=0, **WIDE)]
def k(at, dur, x, y, w, mode='glide', **o):
    at = round(at, 3); pe = K[-1]['at'] + K[-1]['dur']
    if at < pe + .02: print('  cam key delayed %.2f s (was at %.2f)' % (pe + .02 - at, at)); at = round(pe + .02, 3)
    K.append(dict(at=at, dur=round(max(dur, 1.8), 3), x=x, y=y, w=w, mode=mode, **o))
# NW Angle: Warroad -> Angle Inlet through Manitoba
c = mid('warroad', 'nwa'); k(C(1, 0, -.3), 3.0, c[0] - gk(8, 49), c[1] + gk(10, 49), gk(160, 49), 'fly')
k(C(2, 1, -.35), 2.2, c[0] - gk(14, 49), c[1] - gk(6, 49), gk(140, 49))
# Supai: canyon, then the 8-mile trail
c = mid('hilltop', 'sup'); k(C(3, 0, -.3), 3.2, c[0], c[1] + gk(3, 36), gk(46, 36.2), 'fly')
k(C(4, 1, -.35), 2.0, c[0], c[1] + gk(1.0, 36), gk(11.5, 36.2))
# Point Roberts -> Blaine through BC
c = mid('pr', 'blaine'); k(C(5, 0, -.3), 3.0, c[0] - gk(6, 49), c[1] + gk(1, 49), gk(40, 49), 'fly')
k(C(6, 0, .0), 2.4, c[0] - gk(2, 49), c[1] - gk(2, 49), gk(36, 49))
# open loop 2: pull up over Alaska, then Utqiagvik with the end of the Dalton Highway
c = mid('utq', 'jnu'); k(C(7, 0, -.2), 2.4, c[0], c[1] + gk(120, 64), gk(2200, 64), 'fly')
c = mid('utq', 'deadhorse', .45); k(C(8, 0, -.25), 2.2, c[0], c[1] + gk(70, 70.6), gk(560, 70.6), 'fly')
c = mid('utq', 'deadhorse', .3); k(C(9, 0, .3), 2.6, c[0], c[1] + gk(40, 70.9), gk(380, 70.9))
# Juneau: borough + Rhode Island to scale, then the roads that go nowhere
RI = Wp(-136.25, 58.05)
c = [(P['jnu'][0] + RI[0]) / 2 + gk(20, 58.3), (P['jnu'][1] + RI[1]) / 2 - gk(18, 58.3)]
k(C(10, 1, -.35), 3.2, c[0], c[1], gk(230, 58.3), 'fly')
c2 = mid('jnu', 'jnuend', .5); k(C(12, 1, -.4), 2.1, c2[0], c2[1] + gk(4, 58.5), gk(95, 58.5))
# back to the opening shot (loop seam)
tE = C(13, 1, -.2); k(tE, DUR - .08 - max(tE, K[-1]['at'] + K[-1]['dur'] + .02), WIDE['x'], WIDE['y'], WIDE['w'], 'fly')
K[-1]['dur'] = round(DUR - .08 - K[-1]['at'], 3)
LN = [{'a': L['start'], 'b': L['end']} for L in TIM['lines']]
T = {'nwa': 'NORTHWEST ANGLE', 'nwa2': 'MINNESOTA 🇺🇸', 'angle': 'ANGLE INLET', 'mistake': 'MAP MISTAKE',
     'sup': 'SUPAI', 'sup2': 'GRAND CANYON, ARIZONA', 'noroad': 'NO ROAD 🚫', 'trail': 'TRAIL', 'mail': 'MAIL BY MULE',
     'pr': 'POINT ROBERTS', 'pr2': 'WASHINGTON 🇺🇸', 'border': 'BORDER CROSSINGS', 'aday': 'A DAY',
     'utq': 'UTQIAĠVIK', 'utq2': 'ALASKA · FARTHEST NORTH', 'roadends': 'ROAD ENDS ✋',
     'jnu': 'JUNEAU', 'jnu2': 'ALASKA\'S CAPITAL ⭐', 'ice': '❄️ JUNEAU ICEFIELD', 'noroad1': 'NO ROAD OUT 🚫', 'home': 'GOOD LUCK 😅'}
D = {'dur': DUR, 'map': MAP, 'C': Cd, 'LN': LN, 'chunks': chunks, 'cam': K, 'drift': .006, 't': T, 'ri': RI,
     'hook': '<div style="font-size:124px;-webkit-text-stroke-width:20px">🚫🚗 <span class="k">NO ROAD</span> IN</div>',
     'top2': '<div style="font-size:120px;-webkit-text-stroke-width:20px">TOP 2 🤯</div>',
     'cover': (['America की 5 जगहें', 'जहाँ car से', '<span class="box">नहीं जा सकते?</span>'] if HI else ['5 US PLACES', "YOU CAN'T", '<span class="box">DRIVE TO?</span>']), 'lang': 'hi' if HI else 'en'}
A = os.path.join(OUT, 'assets'); Wn = '/home/claude/work/node_modules'
for L in MAP['layers']: shutil.copy(os.path.join(HERE, 'img', os.path.basename(L['src'])), A)
for f in os.listdir(os.path.join(HERE, 'assets')):
    if f.endswith(('.woff2', '.ttf', '.png')): shutil.copy(os.path.join(HERE, 'assets', f), A)
shutil.copy(Wn + '/gsap/dist/gsap.min.js', OUT)
shutil.copy('/home/claude/media-engine/bhugol-v2/motion/motion.js', OUT)
tpl = open(os.path.join(HERE, 'template.html')).read()
open(os.path.join(OUT, 'index.html'), 'w').write(tpl.replace('__DATA__', json.dumps(D, ensure_ascii=False)).replace('__DUR__', '%.3f' % DUR))
json.dump({'dur': DUR, 'C': Cd, 'LN': LN, 'cam': K}, open(os.path.join(OUT, 'times.json'), 'w'), indent=1)
print('built', OUT, 'dur', DUR, 'chunks', len(chunks), 'cam keys', len(K))
for a, b in zip(K, K[1:]): assert b['at'] - (a['at'] + a['dur']) > -0.011, ('camera overlap', a['at'], b['at'])

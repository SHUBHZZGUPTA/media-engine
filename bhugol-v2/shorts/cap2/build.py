# Build the HyperFrames project for "5 MORE capitals everyone gets wrong" (24 Dec 2026), nodr canvas zoom engine.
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
P = MAP['pt']; U = MAP['U']
def gk(km, lat): return km * 1000 / U / math.cos(math.radians(lat))        # ground km -> world units at a latitude
mid = lambda a, b, f=.5: [P[a][0] + (P[b][0] - P[a][0]) * f, P[a][1] + (P[b][1] - P[a][1]) * f]
SITES = ('ankara', 'wellington', 'astana', 'kotte', 'naypyidaw')
xs = [P[k][0] for k in SITES]; ys = [P[k][1] for k in SITES]
_w = min((max(xs) - min(xs)) * 1.1, MAP['W'] * .97)
WIDE = dict(x=min(max((min(xs) + max(xs)) / 2, _w / 2 + 10), MAP['W'] - _w / 2 - 10), y=(min(ys) + max(ys)) / 2, w=_w)
K = [dict(at=0, dur=0, **WIDE)]
def k(at, dur, x, y, w, mode='glide', **o):
    at = round(at, 3); pe = K[-1]['at'] + K[-1]['dur']
    if at < pe + .02: print('  cam key delayed %.2f s (was at %.2f)' % (pe + .02 - at, at)); at = round(pe + .02, 3)
    x = min(max(x, w / 2 + 5), MAP['W'] - w / 2 - 5)   # never past the world's edge (lon 20..180)
    K.append(dict(at=at, dur=round(max(dur, 1.8), 3), x=x, y=y, w=w, mode=mode, **o))
# #5 Turkey: Istanbul -> Ankara
c = mid('istanbul', 'ankara'); k(C(1, 0, -.3), 3.0, c[0], c[1] + gk(60, 40), gk(900, 40), 'fly')
k(C(2, 0, -.2), 2.6, c[0] - gk(20, 40), c[1] + gk(40, 40), gk(720, 40))
# #4 New Zealand: Auckland -> Wellington (the middle), boat from the South Island
c = mid('auckland', 'christchurch', .55); k(C(3, 0, -.6), 3.8, c[0], c[1] - gk(150, -40), gk(1500, -40), 'fly')
c = mid('wellington', 'christchurch', .35); k(C(4, 0, .2), 2.6, c[0], c[1] + gk(50, -41.5), gk(1050, -41.5))
# #3 Kazakhstan: Almaty -> Astana
c = mid('almaty', 'astana'); k(C(5, 0, -.3), 3.2, c[0], c[1] - gk(150, 47), gk(2300, 47), 'fly')
k(C(6, 0, -.1), 2.4, P['astana'][0], P['astana'][1] - gk(150, 51), gk(1500, 51))
# open loop 2: pull up over South Asia
c = mid('kotte', 'naypyidaw'); k(C(7, 0, -.2), 2.4, c[0], c[1] + gk(150, 12), gk(4200, 12), 'fly')
# #2 Sri Lanka, then down to Colombo + Kotte
k(C(8, 0, -.25), 2.4, P['sl'][0], P['sl'][1] + gk(30, 7.8), gk(520, 7.8), 'fly')
c = mid('colombo', 'kotte'); k(C(8, 2, -.35), 2.6, c[0], c[1] + gk(1.5, 6.9), gk(16, 6.9), 'fly')
k(C(9, 0, .0), 1.8, c[0], c[1] + gk(1.0, 6.9), gk(12.5, 6.9))
# #1 Myanmar: Yangon -> Naypyidaw, then the empty 20-lane road
c = mid('yangon', 'naypyidaw'); k(C(10, 0, -.5), 3.0, c[0], c[1] - gk(60, 18), gk(820, 18), 'fly')
k(C(11, 0, .0), 2.2, P['naypyidaw'][0], P['naypyidaw'][1] + gk(20, 19.7), gk(300, 19.7), 'fly')
k(C(12, 0, -.35), 2.6, P['hw'][0], P['hw'][1], gk(7.5, 19.75), 'fly')
# back to the opening shot (loop seam)
tE = C(13, 0, .3); k(tE, DUR - .08 - max(tE, K[-1]['at'] + K[-1]['dur'] + .02), WIDE['x'], WIDE['y'], WIDE['w'], 'fly')
K[-1]['dur'] = round(DUR - .08 - K[-1]['at'], 3)
LN = [{'a': L['start'], 'b': L['end']} for L in TIM['lines']]
T = {'tr': 'TURKEY', 'tr2': '🇹🇷 CAPITAL', 'nz': 'NEW ZEALAND', 'nz2': '🇳🇿 CAPITAL', 'kz': 'KAZAKHSTAN', 'kz2': '🇰🇿 CAPITAL',
     'sl': 'SRI LANKA', 'sl2': '🇱🇰 CAPITAL', 'mm': 'MYANMAR', 'mm2': '🇲🇲 CAPITAL',
     'istanbul': 'ISTANBUL', 'ankara': 'ANKARA', 'auckland': 'AUCKLAND', 'wellington': 'WELLINGTON', 'almaty': 'ALMATY', 'astana': 'ASTANA',
     'colombo': 'COLOMBO', 'kotte': 'KOTTE', 'yangon': 'YANGON', 'naypyidaw': 'NAYPYIDAW',
     'bigger': 'PEOPLE', 'capital': 'CAPITAL SINCE', 'moved': 'MOVED', 'middle': '📍 MIDDLE', 'names': 'SINCE 1997',
     'half': 'HALF RIGHT', 'full': 'SRI JAYAWARDENEPURA KOTTE', 'try': 'TRY IT 3× 😵', 'notice': 'NOTICE', 'lanes': 'LANES', 'nocars': 'NO CARS?! 🦗'}
D = {'dur': DUR, 'map': MAP, 'C': Cd, 'LN': LN, 'chunks': chunks, 'cam': K, 'drift': .006, 't': T,
     'hook': '<div style="font-size:100px;-webkit-text-stroke-width:18px">🤫 NOT THE <span class="k">BIG CITY</span></div>',
     'top2': '<div style="font-size:120px;-webkit-text-stroke-width:20px">TOP 2 🤯</div>',
     'cover': (['5 और capitals', 'जो सब गलत', '<span class="box">बताते हैं?</span>'] if HI else ['5 MORE CAPITALS', 'EVERYONE GETS', '<span class="box">WRONG?</span>']), 'lang': 'hi' if HI else 'en'}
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

# Builds the quiz HyperFrames page. Usage: python3 build.py <timing_dir> <out_dir> [en|hi]
import json, os, sys, shutil, re, math
TD, OUT = sys.argv[1:3]; LANG = sys.argv[3] if len(sys.argv) > 3 else 'en'
HERE = os.path.dirname(os.path.abspath(__file__)); ART = '/home/claude/work/quiz/art'; NM = '/home/claude/hf/node_modules'
GTAF = '/home/claude/media-engine/bhugol-gta/engine/fonts'; MOT = '/home/claude/media-engine/bhugol-v2/motion'
S = json.load(open(os.path.join(HERE, 'script.json' if LANG == 'en' else 'script_hi.json')))
TIM = json.load(open(os.path.join(TD, 'timing.json'))); CAM = json.load(open(os.path.join(HERE, 'cam.json'))); META = json.load(open(ART + '/countries.json'))
os.makedirs(OUT + '/assets', exist_ok=True)
DUR = TIM['dur']; PLAN = TIM['plan']
# ---- caption chunks: display words -> spoken token times (a number absorbs the extra spoken tokens) ----
NUM = re.compile(r'\d'); chunks = []; Tn = {}
for li, L in enumerate(S['lines']):
    for ci, cap in enumerate(L['chunks']):
        tch = TIM['lines'][li]['chunks'][ci]; ws = tch['tok']; toks = cap.split(' '); extra = len(ws) - len(toks)
        idx = []; k = 0
        for t in toks:
            idx.append(min(k, len(ws) - 1)); k += 1
            if extra > 0 and NUM.search(t): k += extra; extra = 0
        wt = [round(ws[i] - .03, 3) for i in idx]
        chunks.append({'li': li, 'ci': ci, 'txt': cap, 'sn': round(tch['start'] - .06, 3), 'wt': wt}); Tn[f'L{li}C{ci}'] = tch['start']
CDT = {1 + 2 * k: p['cd'] - .14 for k, p in enumerate(PLAN['countries'])}   # a cue caption clears before the 3-2-1 ring
for i, c in enumerate(chunks):
    nxt = chunks[i + 1]['sn'] if i < len(chunks) - 1 else DUR - .02
    endw = TIM['lines'][c['li']]['chunks'][c['ci']]['end'] + .35
    if c['li'] in CDT: endw = min(endw, CDT[c['li']])
    c['en'] = round(min(nxt, endw) if TIM['lines'][c['li']]['kind'] != 'loop' or i < len(chunks) - 1 else DUR - .03, 3)
LOOPL = len(S['lines']) - 1; Tn['again'] = Tn[f'L{LOOPL}C{len(S["lines"][-1]["chunks"]) - 1}']
# ---- per-country facts (times by line/chunk; Hindi chunk order differs for Brazil and Portugal) ----
A = lambda k: 2 + 2 * k   # answer line index of country k
ch = lambda k, en, hi=None: f'L{A(k)}C{en if (LANG == "en" or hi is None) else hi}'
FACTS = {
 'BRA': [{'kind': 'card', 'at': ch(0, 1, 2), 'to': 47, 'pre': '≈ ', 'suf': '% OF SOUTH AMERICA'}],
 'FRA': [{'kind': 'card', 'at': ch(1, 2), 'to': 12, 'pre': '🕐 ', 'suf': 'TIME ZONES', 'dur': .7}],
 'NOR': [{'kind': 'circle', 'at': ch(2, 1), 'lon': 6.8, 'lat': 61.3, 'r': [120, 150]}, {'kind': 'card', 'at': ch(2, 3), 'to': 100915, 'suf': 'KM OF COAST', 'dur': 1.1}],
 'ZAF': [{'kind': 'circle', 'at': ch(3, 1), 'lon': 28.25, 'lat': -29.58, 'r': [92, 84]},
         {'kind': 'label', 'at': ch(3, 3), 'text': '🇱🇸 LESOTHO', 'lon': 28.25, 'lat': -29.58, 'dy': -118, 'fs': 60}],
 'PRT': [{'kind': 'card', 'at': ch(4, 3, 2), 'to': 1297, 'from': 2026, 'pre': 'SINCE ', 'suf': '', 'dur': 1.0, 'year': 1, 'x': 1040, 'right': 1, 'y': 520}],
 'JPN': [{'kind': 'card', 'at': ch(5, 2), 'to': 14125, 'suf': 'ISLANDS', 'dur': 1.0}],
 'ARG': [{'kind': 'pin', 'at': ch(6, 1), 'lon': -70.011, 'lat': -32.653},
         {'kind': 'label', 'at': ch(6, 1), 'text': '⛰️ ACONCAGUA', 'lon': -70.011, 'lat': -32.653, 'dx': 150, 'dy': -62, 'fs': 50},
         {'kind': 'card', 'at': ch(6, 2), 'to': 6961, 'suf': 'M', 'x': 1040, 'right': 1, 'y': 900, 'dur': .9}],
 'CHL': [{'kind': 'measure', 'at': ch(7, 1), 'a': [-70.3, -18.2], 'b': [-67.7, -55.4], 'until': ch(7, 3)},
         {'kind': 'card', 'at': ch(7, 1), 'off': .15, 'to': 4270, 'suf': 'KM LONG', 'x': 1040, 'right': 1, 'y': 640, 'until': ch(7, 3), 'uoff': -.05},
         {'kind': 'card', 'at': ch(7, 3), 'to': 177, 'pre': '≈ ', 'suf': 'KM WIDE', 'x': 1040, 'right': 1, 'y': 640, 'dur': .7}],
}
NAMES = {'BRA': '🇧🇷 BRAZIL', 'FRA': '🇫🇷 FRANCE', 'NOR': '🇳🇴 NORWAY', 'ZAF': '🇿🇦 SOUTH AFRICA', 'PRT': '🇵🇹 PORTUGAL', 'JPN': '🇯🇵 JAPAN', 'ARG': '🇦🇷 ARGENTINA', 'CHL': '🇨🇱 CHILE'}
SIZE = {'ZAF': 92, 'ARG': 96, 'PRT': 100, 'CHL': 104}
NAMEAT = {K: META[K]['centre'] for K in CAM['order']}
NAMEAT.update({'ZAF': [24.2, -31.6], 'NOR': [13.0, 64.2], 'JPN': [139.0, 37.0], 'CHL': [-70.9, -36.5], 'ARG': [-64.5, -35.0]})
# long hops lift the camera out mid-way so the globe turns under it
def v(lon, lat):
    ph, th = math.radians(lon + 180), math.radians(90 - lat); return (-math.cos(ph) * math.sin(th), math.cos(th), math.sin(ph) * math.sin(th))
HOP = []; prev = (CAM['open']['lon'], CAM['open']['lat'])
for K in CAM['order']:
    c = CAM['cams'][K]; a, b = v(*prev), v(c['lon'], c['lat']); ang = math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(a, b))))))
    HOP.append(round(max(0, (ang - 25) / 155 * 2.6), 3)); prev = (c['lon'], c['lat'])
FLAGR = {K: META[K]['flagRect'] for K in CAM['order']}
W_ = 14.0; FLAGR['NOR'] = [round(9.6 - .3125 * W_, 3), round(61.2 - 2.6, 3), round(9.6 + .6875 * W_, 3), round(61.2 + 2.6, 3)]   # cross centred on southern Norway, edges clamp outward
D = {'lang': LANG, 'dur': DUR, 'order': CAM['order'], 'meta': {K: {'patch': META[K]['patch'], 'flagRect': FLAGR[K]} for K in CAM['order']},
     'cams': CAM['cams'], 'open': CAM['open'], 'plan': PLAN, 'hop': HOP, 'names': NAMES, 'nameSize': SIZE, 'nameAt': NAMEAT, 'facts': FACTS, 'T': Tn,
     'chunks': [{k: c[k] for k in ('txt', 'sn', 'en', 'wt')} for c in chunks]}
for f in ['globe.jpg'] + [f'{p}_{K}.{e}' for K in CAM['order'] for p, e in (('p', 'jpg'), ('fx', 'png'), ('flag', 'png'))]:
    s, d = os.path.join(ART, f), os.path.join(OUT, 'assets', f)
    if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(s): shutil.copy(s, d)
FONTS = {'bsd900.woff2': NM + '/@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2', 'arch800.woff2': NM + '/@fontsource/archivo/files/archivo-latin-800-normal.woff2',
         'muk800.woff2': NM + '/@fontsource/mukta/files/mukta-devanagari-800-normal.woff2', 'fr700.woff2': GTAF + '/fr700.woff2', 'in800.woff2': GTAF + '/in800.woff2',
         'emoji.ttf': '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 'bhugol_badge.png': GTAF + '/bhugol_badge.png'}
for d, s in FONTS.items(): shutil.copy(s, os.path.join(OUT, 'assets', d))
shutil.copy(NM + '/gsap/dist/gsap.min.js', OUT + '/gsap.min.js'); shutil.copy(NM + '/three/build/three.min.js', OUT + '/three.min.js'); shutil.copy(MOT + '/motion.js', OUT + '/motion.js')
tpl = open(os.path.join(HERE, 'template.html')).read()
html = (tpl.replace('__DATA__', json.dumps(D, ensure_ascii=False)).replace('__DUR__', str(DUR)).replace('__LANG__', LANG)
        .replace('__KICK__', 'LEVEL <b>·</b> VERY EASY').replace('__TITLE__', 'What country is this?'))
open(os.path.join(OUT, 'index.html'), 'w').write(html)
# visual-event gaps (plan check): glides, landings, beats, reveals, facts, captions
ev = [0]
for p in PLAN['countries']: ev += [p['g0'], p['land'], p['cd'], p['cd'] + (p['R'] - p['cd']) / 3, p['cd'] + 2 * (p['R'] - p['cd']) / 3, p['R']]
for K, F in FACTS.items(): ev += [Tn[f['at']] + f.get('off', 0) for f in F]
ev += [PLAN['loop'][0] - .2, Tn['again'], DUR]; ev.sort(); gaps = [(a, b) for a, b in zip(ev, ev[1:]) if b - a > 3.0]
SFX = []
for p in PLAN['countries']: SFX += [['glide', p['g0']], ['riser', p['R']], ['reveal', p['R']]]
for K, F in FACTS.items(): SFX += [[f['kind'], Tn[f['at']] + f.get('off', 0)] for f in F]
SFX += [['glide', PLAN['loop'][0] - .2], ['reset', Tn['again'] - .05]]
json.dump({'dur': DUR, 'sfx': sorted(SFX, key=lambda x: x[1])}, open(os.path.join(OUT, 'times.json'), 'w'), indent=1)
print('built', OUT, 'dur', DUR, 'events', len(ev), 'mean gap %.2f' % (DUR / len(ev)), 'gaps>3s', [(round(a, 1), round(b, 1)) for a, b in gaps], 'hops', HOP)

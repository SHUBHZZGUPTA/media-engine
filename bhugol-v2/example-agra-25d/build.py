# Build the HyperFrames project for the Escape-from-Agra one-take Short.  Usage: python3 build.py <out_dir> [hi]
import json, os, sys, shutil, glob
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; HI = len(sys.argv) > 2 and sys.argv[2] == 'hi'
S = json.load(open(os.path.join(HERE, 'script_hi.json' if HI else 'script.json'))); TIM = json.load(open(os.path.join(HERE, 'audio_hi/timing.json' if HI else 'audio/timing.json')))
MAP = json.load(open(os.path.join(HERE, 'assets/map.json'))); ART = json.load(open(os.path.join(HERE, 'assets/art.json')))
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
DUR = round(TIM['lines'][-1]['end'] + .2, 3)
chunks, Cd = [], {}
for li, L in enumerate(S['lines']):
    for ci, txt in enumerate(L['chunks']):
        tk = TIM['lines'][li]['chunks'][ci]['tok']; caps = txt.split(' ')
        wt = [round(tk[min(len(tk) - 1, int(k * len(tk) / len(caps)))] - .03, 3) for k in range(len(caps))]
        sn = round(tk[0] - .06, 3); chunks.append({'txt': txt, 'sn': sn, 'wt': wt}); Cd[f'{li}.{ci}'] = round(tk[0], 3)
# chunk starts must be strictly increasing (approximate Hindi word timings)
for i in range(1, len(chunks)):
    if chunks[i]['sn'] <= chunks[i - 1]['sn'] + .25: chunks[i]['sn'] = round(chunks[i - 1]['sn'] + .25, 3)
for i, c in enumerate(chunks): c['en'] = chunks[i + 1]['sn'] if i < len(chunks) - 1 else DUR - .45
def C(li, ci=0, off=0.0): return round(Cd[f'{li}.{ci}'] + off, 3)
WIDE = dict(x=4250, y=6980, z=.42, tilt=0, rot=0)
K = [dict(at=0, dur=0, **WIDE)]
def k(at, dur, x, y, z, tilt=0, ease='glide', **o):
    at = max(at, K[-1]['at'] + K[-1]['dur'] + .02) if len(K) > 1 else at
    K.append(dict(at=round(at, 3), dur=round(dur, 3), x=x, y=y, z=z, tilt=tilt, ease=ease, **o))
AG = (4316, 6020)
k(C(0, 1, -.2), 1.0, 4250, 6960, .46, 10, 'soft')
k(C(1, 0, -.1), 1.0, 4300, 6800, .5, 12)
k(C(2, 1, -.1), 1.1, 4366, 6560, .5, 10)
k(C(3, 0, -.1), 1.0, 4366, 6600, .55, 14)
k(C(4, 0, -.15), .9, 3600, 7740, 1.0, 12, 'snap')
k(C(5, 0, -.1), 1.2, 3900, 6900, .5, 10)
k(C(6, 0, -.1), 1.0, 3560, 7780, 1.25, 14, 'snap')
k(C(7, 0, -.1), 1.0, 3560, 7760, 1.1, 8)
k(C(8, 1, -.2), 1.2, 3900, 6950, .47, 10)
k(C(9, 0, -.1), max(1.6, C(10, 0) - C(9, 0) - .1), AG[0], AG[1] + 20, .95, 14)
k(C(10, 0, .05), 1.0, AG[0], AG[1], 1.25, 10)
k(C(11, 0), 1.0, AG[0], AG[1] - 10, 1.15, 14)
k(C(12, 0, -.1), 1.0, AG[0], AG[1], 1.3, 8)
k(C(14, 1, -.1), 1.0, AG[0] - 26, AG[1], 1.2, 12)
k(C(15, 0, -.1), .6, AG[0], AG[1] - 20, 1.45, 6, 'snap')
k(C(16, 1, -.15), 1.0, AG[0], AG[1], 1.2, 12)
k(C(17, 0), 1.0, AG[0], AG[1] + 10, 1.1, 8)
k(C(18, 0, -.1), 1.0, AG[0], AG[1], 1.35, 10)
k(C(19, 1, -.1), 1.1, AG[0] + 14, AG[1], 1.2, 12)
k(C(20, 1), 1.0, AG[0], AG[1], 1.3, 8)
k(C(22, 0, -.1), 1.0, AG[0], AG[1], 1.15, 12)
k(C(23, 1, -.1), .6, AG[0], AG[1], 1.5, 6, 'snap')
k(C(24, 0, -.1), 1.0, AG[0] + 14, AG[1], 1.2, 12)
k(C(25, 0, -.1), 1.0, AG[0], AG[1], 1.35, 8)
k(C(26, 0, -.1), 1.0, AG[0], AG[1], 1.25, 12)
k(C(28, 1, -.1), 1.0, AG[0], AG[1], 1.1, 8)
k(C(29, 1, -.2), 1.2, 4500, 6850, .38, 8)
k(C(29, 3, -.1), 1.1, 4500, 6870, .39, 13)
k(C(30, 0, -.15), .9, 3560, 7780, 1.0, 12, 'snap')
k(C(31, 2, -.2), .8, 3480, 7820, 1.2, 8, 'snap')
tE = C(32, 0, -.1); K.append(dict(at=round(tE, 3), dur=round(DUR - .08 - tE, 3), x=WIDE['x'], y=WIDE['y'], z=WIDE['z'], tilt=0, ease='glide'))
LN = [{'a': L['start'], 'b': L['end']} for L in TIM['lines']]
D = {'dur': DUR, 'map': MAP, 'art': ART, 'cities': [], 'C': Cd, 'LN': LN, 'chunks': chunks, 'cam': K, 'drift': .006,
     'b1': "THAT'S MY SON'S RANK!", 'b2': 'SWEETS. AGAIN. 🙄', 'lang': 'hi' if HI else 'en'}
A = os.path.join(OUT, 'assets'); W = '/home/claude/work/node_modules'
for f in ['detail.jpg', 'context.jpg'] + [os.path.basename(p) for p in glob.glob(os.path.join(HERE, 'assets/*.png'))]: shutil.copy(os.path.join(HERE, 'assets', f), A)
shutil.copy(W + '/@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2', A + '/bsd900.woff2')
shutil.copy(W + '/@fontsource/big-shoulders-display/files/big-shoulders-display-latin-800-normal.woff2', A + '/bsd800.woff2')
shutil.copy(W + '/@fontsource/archivo/files/archivo-latin-800-normal.woff2', A + '/arch800.woff2')
shutil.copy(W + '/@fontsource/mukta/files/mukta-devanagari-800-normal.woff2', A + '/muk800.woff2')
shutil.copy('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', A + '/emoji.ttf')
shutil.copy('/home/claude/media-engine/citylapse/engine/assets/bhugol_badge.png', A + '/bhugol_badge.png')
shutil.copy(W + '/gsap/dist/gsap.min.js', OUT)
shutil.copy('/home/claude/media-engine/bhugol-v2/motion/motion.js', OUT)
tpl = open(os.path.join(HERE, 'template.html')).read()
open(os.path.join(OUT, 'index.html'), 'w').write(tpl.replace('__DATA__', json.dumps(D)).replace('__DUR__', '%.3f' % DUR))
json.dump({'dur': DUR, 'C': Cd, 'LN': LN, 'cam': K}, open(os.path.join(OUT, 'times.json'), 'w'), indent=1)
print('built', OUT, 'dur', DUR, 'chunks', len(chunks), 'cam keys', len(K))

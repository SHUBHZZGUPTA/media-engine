# Cut the Gemini take into lines and lay them on the quiz timeline: hook, then per country
# [glide -> "Number N" -> silent 3-2-1 -> answer], then the loop line; the video ends right after the loop line (seam).
# Usage: python3 place.py raw.wav words.txt script.json out_dir
import json, re, sys, os, subprocess, difflib, math
import numpy as np, soundfile as sf
RAW, WORDS, SCRIPT, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
TEMPO = float(os.environ.get('TEMPO', '1.05')); SR = 48000
CD = float(os.environ.get('CD', '1.95'))   # countdown 3-2-1 (0.65 s a beat)
x, sr = sf.read(RAW); x = x if x.ndim == 1 else x.mean(1)
S = json.load(open(SCRIPT))
W = []
for ln in open(WORDS):
    a, b, w = ln.split(' ', 2); W.append((float(a), float(b), w.strip()))
norm = lambda s: re.sub(r'[\W_]', '', s.lower())
TOK = [{'li': li, 'ci': ci, 'w': w} for li, L in enumerate(S['lines']) for ci, c in enumerate(L['tc']) for w in c.split()]
def pieces(s): return [p for p in re.split(r'[\s\-]+', s) if norm(p)]
A = [(norm(p), i) for i, t in enumerate(TOK) for p in pieces(t['w'])]
B = [(norm(p), j) for j, w in enumerate(W) for p in pieces(w[2])]
st = [None] * len(TOK); en = [None] * len(TOK); wmap = [None] * len(TOK)
if os.environ.get('FUZZY') == '1':
    # Hindi: Whisper writes everything in Devanagari (Brazil -> ब्राजील). Compare consonant skeletons and align with DP.
    DV = {'क': 'k', 'ख': 'k', 'ग': 'g', 'घ': 'g', 'च': 'c', 'छ': 'c', 'ज': 'j', 'झ': 'j', 'ट': 't', 'ठ': 't', 'ड': 'd', 'ढ': 'd', 'ण': 'n', 'त': 't', 'थ': 't', 'द': 'd', 'ध': 'd',
          'न': 'n', 'प': 'p', 'फ': 'f', 'ब': 'b', 'भ': 'b', 'म': 'm', 'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v', 'श': 's', 'ष': 's', 'स': 's', 'ह': 'h', 'ड़': 'd', 'ढ़': 'd', 'ज़': 'j', 'फ़': 'f', 'ं': 'n', 'ँ': 'n'}
    def skel(w):
        w = w.lower(); o = ''
        for ch in w:
            if ch in DV: o += DV[ch]
            elif 'a' <= ch <= 'z' and ch not in 'aeiou': o += {'z': 'j', 'w': 'v', 'q': 'k', 'x': 'ks'}.get(ch, ch)
            elif '0' <= ch <= '9': o += ch
        return o.replace('ph', 'f').replace('th', 't').replace('sh', 's').replace('ch', 'c') or w[:2]
    a = [skel(t['w']) for t in TOK]; b = [skel(w[2]) for w in W]
    def sim(x, y): return difflib.SequenceMatcher(None, x, y).ratio()
    n, m = len(a), len(b); G = -.45
    Dp = np.zeros((n + 1, m + 1)); Bk = np.zeros((n + 1, m + 1), np.int8)
    Dp[1:, 0] = np.arange(1, n + 1) * G; Dp[0, 1:] = np.arange(1, m + 1) * G
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = [Dp[i - 1, j - 1] + sim(a[i - 1], b[j - 1]) * 2 - .8, Dp[i - 1, j] + G, Dp[i, j - 1] + G]; k = int(np.argmax(c)); Dp[i, j] = c[k]; Bk[i, j] = k
    i, j = n, m
    while i > 0 and j > 0:
        k = Bk[i, j]
        if k == 0:
            if sim(a[i - 1], b[j - 1]) > .34: st[i - 1], en[i - 1], wmap[i - 1] = W[j - 1][0], W[j - 1][1], j - 1
            i -= 1; j -= 1
        elif k == 1: i -= 1
        else: j -= 1
else:
    sm = difflib.SequenceMatcher(a=[a for a, _ in A], b=[b for b, _ in B], autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            ti = A[blk.a + k][1]; wj = B[blk.b + k][1]
            if st[ti] is None: st[ti] = W[wj][0]; wmap[ti] = wj
            en[ti] = W[wj][1]
i = 0
while i < len(TOK):
    if st[i] is not None: i += 1; continue
    j = i
    while j < len(TOK) and st[j] is None: j += 1
    p = i - 1; q = j if j < len(TOK) else None
    w0 = (wmap[p] + 1) if p >= 0 else 0; w1 = wmap[q] if q is not None else len(W)
    if w1 > w0:
        a, b = W[w0][0], W[w1 - 1][1]; n = j - i
        for k in range(n): st[i + k] = a + (b - a) * k / n; en[i + k] = a + (b - a) * (k + 1) / n
    i = j
miss = [TOK[i]['w'] for i in range(len(TOK)) if st[i] is None]
print('unmatched tokens:', len(miss), miss[:20])
hop0 = int(sr * .01); e0 = np.sqrt(np.convolve(x ** 2, np.ones(hop0) / hop0, 'same')); VE = (np.nonzero(e0 > .02)[0][-1]) / sr + .05
lastm = max(i for i in range(len(TOK)) if st[i] is not None)
if lastm < len(TOK) - 1:   # Whisper dropped the tail (Hindi): spread the trailing tokens up to the end of speech
    a0 = en[lastm] + .08; n = len(TOK) - 1 - lastm
    for k in range(n): st[lastm + 1 + k] = a0 + (VE - a0) * k / n; en[lastm + 1 + k] = a0 + (VE - a0) * (k + 1) / n
idx = [i for i in range(len(TOK)) if st[i] is not None]
for i in range(len(TOK)):
    if st[i] is None:
        p = max([j for j in idx if j < i], default=None); q = min([j for j in idx if j > i], default=None)
        if p is None: st[i], en[i] = 0, st[q]
        elif q is None: st[i] = en[p]; en[i] = en[p] + .3
        else: f = (i - p) / (q - p); st[i] = en[p] + (st[q] - en[p]) * f; en[i] = st[i] + .25
for i in range(len(TOK)): en[i] = max(en[i], st[i] + .05)
hop = int(sr * .005); e = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, 'same'))
def quiet_after(t, lim):   # first quiet moment after t (speech tail), up to lim
    i0 = int(t * sr); i1 = min(len(x), int(lim * sr))
    q = np.nonzero(e[i0:i1] < .01)[0]
    return (i0 + q[0]) / sr if len(q) else lim
def quiet_before(t, lim):
    i0 = max(0, int(lim * sr)); i1 = int(t * sr)
    q = np.nonzero(e[i0:i1] < .01)[0]
    return (i0 + q[-1]) / sr if len(q) else lim
def silent_span(a, b):
    i0, i1 = int(a * sr), int(b * sr)
    if i1 - i0 < int(.06 * sr): return None
    seg = e[i0:i1] < .012
    best = (0, 0); s = None
    for k, v in enumerate(np.append(seg, False)):
        if v and s is None: s = k
        if not v and s is not None:
            if k - s > best[1] - best[0]: best = (s, k)
            s = None
    return None if best[1] == best[0] else ((i0 + best[0]) / sr, (i0 + best[1]) / sr)
# ---- per line clip (intra-line pauses capped), tempo applied, token times relative to clip ----
clips = []
for li, L in enumerate(S['lines']):
    ix = [i for i, t in enumerate(TOK) if t['li'] == li]
    prev_end = en[ix[0] - 1] if ix[0] > 0 else 0; next_st = st[ix[-1] + 1] if ix[-1] + 1 < len(TOK) else len(x) / sr
    a = max(quiet_before(st[ix[0]], max(prev_end, st[ix[0]] - .25)) - .02, 0)
    lim = min(next_st - .02, en[ix[-1]] + .6) if li < len(S['lines']) - 1 else len(x) / sr; i0, i1 = int(st[ix[-1]] * sr), int(lim * sr)
    vo = np.nonzero(e[i0:i1] > .02)[0]
    b = min((i0 + vo[-1]) / sr + .07 if len(vo) else en[ix[-1]] + .06, len(x) / sr)
    en[ix[-1]] = min(en[ix[-1]], b - .02)
    cuts = []
    for k in ix[1:]:
        cap = .3 if TOK[k]['ci'] != TOK[k - 1]['ci'] else .2
        if TOK[k - 1]['ci'] == 0 and L.get('kind') == 'ans': cap = .32     # breath after the country name
        sp = silent_span(en[k - 1], st[k] + .02)
        if sp: 
            ex = (sp[1] - sp[0]) - cap
            if ex > .02: m = (sp[0] + sp[1]) / 2; cuts.append((m - ex / 2, m + ex / 2))
    segs = []; pos = a
    for c0, c1 in cuts: segs.append((pos, c0)); pos = c1
    segs.append((pos, b)); fade = int(.012 * sr); outa = np.zeros(0)
    for s0, s1 in segs:
        piece = x[int(s0 * sr):int(s1 * sr)].copy()
        if len(outa) and len(piece) > fade: r = np.linspace(0, 1, fade); outa[-fade:] = outa[-fade:] * (1 - r) + piece[:fade] * r; piece = piece[fade:]
        outa = np.concatenate([outa, piece])
    def warp(t):
        rem = 0
        for c0, c1 in cuts:
            if t >= c1: rem += (c1 - c0) - .012
            elif t > c0: rem += t - c0; break
        return (t - a - rem) / TEMPO
    tmp = f'/tmp/_cl{li}.wav'; sf.write(tmp, outa, sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', tmp + '.t.wav'], check=True)
    y, _ = sf.read(tmp + '.t.wav')
    edge = int(.006 * SR); y[:edge] *= np.linspace(0, 1, edge); y[-edge:] *= np.linspace(1, 0, edge)
    chunks = []
    for ci in range(len(L['tc'])):
        jx = [i for i in ix if TOK[i]['ci'] == ci]
        chunks.append({'start': warp(st[jx[0]]), 'tok': [warp(st[i]) for i in jx], 'end': warp(en[jx[-1]])})
    clips.append({'y': y, 'dur': len(y) / SR, 'w0': warp(st[ix[0]]), 'w1': warp(en[ix[-1]]), 'chunks': chunks, 'kind': L.get('kind')})
# ---- schedule ----
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cam.json')))   # per country: glide seconds
ORDER = C['order']; GD = C['glide']
place = [None] * len(clips); plan = {'countries': []}
t = .04; place[0] = t - clips[0]['w0'] + .0; t_end = place[0] + clips[0]['w1']
plan['hook'] = [round(place[0] + clips[0]['w0'], 3), round(t_end, 3)]
for k, K in enumerate(ORDER):
    ci, ai = 1 + 2 * k, 2 + 2 * k
    gd = GD[k]
    if k == 0: g0 = place[0] + clips[0]['chunks'][-1]['start'] - .1     # start flying to Brazil on "How many can you name?"
    else: g0 = t_end - .35
    land = g0 + gd
    cue_st = max(land - .75, t_end + .25)
    place[ci] = cue_st - clips[ci]['w0']; cue_end = place[ci] + clips[ci]['w1']
    cd = max(land, cue_end) + .12; R = cd + CD
    place[ai] = R + .02 - clips[ai]['w0']; t_end = place[ai] + clips[ai]['w1']
    plan['countries'].append({'K': K, 'g0': round(g0, 3), 'land': round(land, 3), 'cue': round(cue_st, 3), 'cd': round(cd, 3), 'R': round(R, 3), 'aend': round(t_end, 3)})
li = len(clips) - 1; lst = t_end + .3; place[li] = lst - clips[li]['w0']; lend = place[li] + clips[li]['w1']
DUR = round(lend + .16, 3)
plan['loop'] = [round(lst, 3), round(lend, 3)]; plan['dur'] = DUR
# ---- mix voice ----
v = np.zeros(int((DUR + .5) * SR))
for c, p in zip(clips, place):
    i0 = int(round(p * SR)); seg = c['y']; i1 = min(len(v), i0 + len(seg))
    if i0 < 0: seg = seg[-i0:]; i0 = 0
    v[i0:i1] += seg[:i1 - i0]
v = v[:int(DUR * SR)]
sf.write(os.path.join(OUT, 'voice.wav'), v, SR)
lines = []
for c, p in zip(clips, place):
    lines.append({'start': round(p + c['w0'], 3), 'end': round(p + c['w1'], 3), 'kind': c['kind'],
                  'chunks': [{'start': round(p + q['start'], 3), 'end': round(p + q['end'], 3), 'tok': [round(p + z, 3) for z in q['tok']]} for q in c['chunks']]})
json.dump({'dur': DUR, 'lines': lines, 'plan': plan}, open(os.path.join(OUT, 'timing.json'), 'w'), indent=1)
print('DUR', DUR, 'speech/line', [round(c['w1'] - c['w0'], 2) for c in clips])
for c in plan['countries']: print(c)
print('loop', plan['loop'])

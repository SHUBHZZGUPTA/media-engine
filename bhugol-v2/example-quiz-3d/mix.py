# Mix: Gemini voice + light synthesized BHUGOL bed (constant level, wraps around the loop seam) + SFX on every glide/reveal/fact.
# No pop, click or tick sounds (Shubham, 16 Nov 2026). Usage: python3 mix.py <build_dir> <audio_dir>
import json, os, sys, subprocess
import numpy as np, soundfile as sf
SR = 48000
BD, AD = sys.argv[1:3]
T = json.load(open(os.path.join(BD, 'times.json'))); DUR = T['dur']; N0 = int(round(DUR * SR)); N = N0
LIB = '/home/claude/media-engine/money-mirage/mm3/library/sfx/'
def load(p):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64); return x / (np.abs(x).max() or 1)
CACHE = {}
def S(n):
    if n not in CACHE: CACHE[n] = load(LIB + n)
    return CACHE[n]
fx = np.zeros(N)
def place(x, t, gain, mode='onset', maxlen=None):
    if maxlen: m = int(maxlen * SR); x = x[:m].copy(); f = min(2400, len(x)); x[-f:] *= np.linspace(1, 0, f)
    if mode == 'peak': st = int(round(t * SR)) - int(np.argmax(np.abs(x)))
    elif mode == 'end': st = int(round(t * SR)) - len(x)
    else: st = int(round(t * SR)) - max(0, int(np.argmax(np.abs(x) > .25)) - int(.006 * SR))
    s0 = max(0, st); x = x[s0 - st:]; n = min(len(x), N - s0 - int(.2 * SR))   # nothing rings into the loop seam
    if n > 0: fx[s0:s0 + n] += x[:n] * gain
rot = {}
def pick(names):
    i = rot.get(names[0], 0); rot[names[0]] = i + 1; return names[i % len(names)]
for k, t in T['sfx']:
    if k == 'glide': place(S(pick(['whoosh.mp3', 'whoosh-short.mp3'])), t + .05, .34)
    elif k == 'riser': r = S('riser.mp3'); place(r[:int(min(len(r) / SR, 2.0) * SR)] * np.linspace(.2, 1, int(min(len(r) / SR, 2.0) * SR)), t - .02, .22, 'end')
    elif k == 'reveal': place(S('impact-bass-1.mp3'), t, .55, 'peak'); place(S('sparkle.mp3'), t + .03, .3)
    elif k in ('card', 'label', 'pin'): place(S('whoosh-short.mp3'), t, .2, maxlen=.6)
    elif k == 'circle' or k == 'measure': place(S('whoosh-short.mp3'), t, .16, maxlen=.5)
    elif k == 'reset': place(S('whoosh-cinematic.mp3'), t, .28)
fx *= .6
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(AD, 'voice.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.float32).astype(np.float64); voice = np.zeros(N); m = min(len(v), N); voice[:m] = v[:m]
voice *= .7 / (np.abs(voice).max() or 1)
# bed: a bar-aligned loop whose length is a whole number of bars, stretched so it fits DUR exactly -> seamless wrap
LW = int(.8 * SR); N = N0 + LW; voice = np.r_[voice, np.zeros(LW)]; rng = np.random.default_rng(3)
BPM0 = 104; bars = max(1, round(DUR / (240 / BPM0))); bar = DUR / bars; beat = bar / 4; hz = lambda mm: 440 * 2 ** ((mm - 69) / 12)
CH = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 52, 55, 60], [55, 59, 62, 67]]
pad = np.zeros(N); arp = np.zeros(N); bass = np.zeros(N); drums = np.zeros(N)
def env(n, a, r):
    e = np.ones(n); A = min(n, int(a * SR)); R = min(n - A, int(r * SR))
    if A: e[:A] = np.linspace(0, 1, A)
    if R: e[-R:] = np.linspace(1, 0, R)
    return e
for kk in range(bars + 2):
    c = CH[kk % 4]; a = int(kk * bar * SR); n = min(int(bar * 1.15 * SR), N - a)
    if n <= 0: break
    tt = np.arange(n) / SR; e = env(n, .3, .6)
    for mm in c: pad[a:a + n] += (np.sin(2 * np.pi * hz(mm) * tt) * .6 + np.sin(2 * np.pi * hz(mm) * 2.002 * tt) * .12) * e / 4
    bn = min(int(bar * SR), N - a); tb = np.arange(bn) / SR; bass[a:a + bn] += np.sin(2 * np.pi * hz(c[0] - 12) * tb) * np.exp(-tb * 1.4) * .7
    for j in range(8):
        s = a + int(j * beat / 2 * SR); pn = min(int(.5 * SR), N - s)
        if pn <= 0: continue
        mm = c[[0, 1, 2, 3, 2, 1, 3, 2][j]] + 12; tp = np.arange(pn) / SR
        arp[s:s + pn] += (np.sin(2 * np.pi * hz(mm) * tp) + .3 * np.sin(2 * np.pi * hz(mm) * 3 * tp) * np.exp(-tp * 9)) * np.exp(-tp * 6) * .35
    for j in range(4):
        s = a + int(j * beat * SR); kn = min(int(.25 * SR), N - s)
        if kn <= 0: continue
        tk = np.arange(kn) / SR
        if j in (0, 2): drums[s:s + kn] += np.sin(2 * np.pi * (55 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 14) * .8
        else: drums[s:s + kn] += np.sin(2 * np.pi * 180 * tk) * np.exp(-tk * 30) * .25 + rng.normal(0, 1, kn) * np.exp(-tk * 40) * .12
        h = s + int(beat / 2 * SR); hn = min(int(.06 * SR), N - h)
        if hn > 0: drums[h:h + hn] += rng.normal(0, 1, hn) * np.exp(-np.arange(hn) / SR * 70) * .1
music = pad * .9 + arp * .5 + bass * .5 + drums * .5
music = np.convolve(music, np.ones(6) / 6, 'same'); music = music / (np.sqrt((music ** 2).mean()) or 1) * .03
fi = np.linspace(0, 1, LW); music[:LW] = music[:LW] * fi + music[N0:N0 + LW] * (1 - fi); music = music[:N0]; voice = voice[:N0]; N = N0
# ducking computed on the wrapped voice so the gain at the seam matches on both sides
hop = SR // 100; PRE = 4 * SR; vv = np.r_[voice[-PRE:], voice]; e = np.sqrt(np.convolve(vv ** 2, np.ones(hop) / hop, 'same'))[::hop]
act = (e > .01).astype(float); sm = np.zeros_like(act); g = 0
for i, x in enumerate(act): g = g + (x - g) * (.3 if x > g else .012); sm[i] = g
sm = sm[PRE // hop:]; duck = np.interp(np.arange(N) / SR, np.arange(len(sm)) * hop / SR, 1 - .6 * sm)
mix = voice + music * duck + fx
pk = np.abs(mix).max(); mix = mix / pk * .89 if pk > .89 else mix
sf.write(os.path.join(AD, 'mix_raw.wav'), np.stack([mix, mix], 1), SR)
print('mix', round(len(mix) / SR, 3), 's, sfx', len(T['sfx']), 'bars', bars, 'bpm %.1f' % (240 / bar))

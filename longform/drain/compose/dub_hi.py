#!/usr/bin/env python3
"""Fit a Hindi narration take onto the English video timeline (the 3D clips were rendered for English timing).
Each Hindi script line is cut out of the take and placed so it starts where the English line starts
(or right after the previous Hindi line if that one runs long). No speed change.
usage: python3 dub_hi.py <hindi.wav> <hindi words.txt> <out align id> [atempo]
writes: vo_hi_slotted.wav, outputs/align/<id>/words.txt (slotted time), en_tok.json (English token times for plan wt())"""
import json, re, os, sys, difflib, unicodedata, subprocess, wave
import numpy as np
ME = '/home/claude/media-engine'; P = '/home/claude/drain'
HWAV, HWORDS, OUTID = sys.argv[1:4]
norm = lambda w: ''.join(c for c in w.lower() if unicodedata.category(c)[0] in 'LMN' and (c.isascii() is False or c.isalnum()))
def script(lang):
    L = {}
    for l in open(f'{P}/script_{lang}.txt'):
        m = re.match(r'^(\d+) (.*)', l.strip())
        if m: L[int(m.group(1))] = m.group(2)
    return [L[i] for i in range(1, 75)]
def words(f):
    W = []
    for l in open(f):
        p = l.split(None, 2)
        if len(p) == 3 and p[0][0].isdigit(): W.append((float(p[0]), float(p[1]), p[2].strip()))
    return W
SPOKEN = {'storey': 'story', 'modelled': 'modeled', 'Krishna-Godavari': 'Krishna Godavari', 'ruler-straight': 'ruler straight', 'hot spots': 'hotspots', 'metres': 'meters', 'metre': 'meter', 'kilometres': 'kilometers', 'kilometre': 'kilometer'}
def tokens(S, spoken=True):
    sw, sl = [], []
    for i, l in enumerate(S):
        for w in l.replace('*', '').split():
            sp = w
            if spoken:
                for a, b in SPOKEN.items(): sp = sp.replace(a, b)
            for x in sp.split():
                n = norm(x)
                if n: sw.append(n); sl.append(i)
    return sw, sl

# ---------- English token times (same matching as make_drain.py, English branch) ----------
SE = script('en'); swe, sle = tokens(SE)
WE = words(f'{ME}/outputs/align/drain-en-full1x/words.txt'); wne = [norm(w[2]) for w in WE]
sm = difflib.SequenceMatcher(None, swe, wne, autojunk=False); M = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): M[a + k] = b + k
EN = json.load(open(f'{P}/en_times.json')); DUR = EN['DUR']
tte = [None] * len(swe)
for k in range(len(swe)):
    if k in M: tte[k] = (WE[M[k]][0], WE[M[k]][1])
for k in range(len(swe)):
    if tte[k] is None:
        pv = next((tte[j] for j in range(k - 1, -1, -1) if tte[j]), (0, 0)); nx = next((tte[j] for j in range(k + 1, len(swe)) if tte[j]), (DUR, DUR))
        tte[k] = (pv[1], max(pv[1] + .05, min(nx[0], pv[1] + .3)))
STE = [tte[[k for k in range(len(swe)) if sle[k] == i][0]][0] for i in range(74)]
assert max(abs(a - b) for a, b in zip(STE, EN['ST'][:74])) < .02, 'English ST mismatch'
ENDE = [tte[[k for k in range(len(swe)) if sle[k] == i][-1]][1] for i in range(74)]
json.dump({'ST': EN['ST'], 'DUR': DUR, 'tok': [[sle[k], swe[k], round(tte[k][0], 3), round(tte[k][1], 3)] for k in range(len(swe))]}, open(f'{P}/en_tok.json', 'w'))

# ---------- Hindi line times in the take (phonetic matching, as make_drain.py) ----------
from indic_transliteration import sanscript as _sc
from indic_transliteration.sanscript import transliterate as _tr
def _rom(x):
    x = re.sub(r'[^a-z0-9]', '', _tr(x, _sc.DEVANAGARI, _sc.ITRANS).lower())
    for p, q in [('aa','a'),('ee','i'),('ii','i'),('oo','u'),('uu','u'),('w','v'),('ph','f'),('sh','s'),('chh','c'),('ch','c'),('y','i'),('e','i'),('o','u'),('h',''),('n','m')]: x = x.replace(p, q)
    return x
SH = script('hi'); swh, slh = tokens(SH, spoken=False)
WH = words(HWORDS); swr = [_rom(x) for x in swh]; wnr = [_rom(w[2]) for w in WH]
sm = difflib.SequenceMatcher(None, swr, wnr, autojunk=False); M = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): M[a + k] = b + k
bounds = [(-1, -1)] + [(k, M[k]) for k in sorted(M)] + [(len(swh), len(WH))]
for (a0, b0), (a1, b1) in zip(bounds, bounds[1:]):
    bj = b0 + 1
    for k in range(a0 + 1, a1):
        best, bi = 0.0, None
        for j in range(bj, min(b1, bj + 4)):
            r = difflib.SequenceMatcher(None, swr[k], wnr[j]).ratio()
            if r > best: best, bi = r, j
        if bi is not None and best >= .55: M[k] = bi; bj = bi + 1
print(f'Hindi tokens matched {len(M)}/{len(swh)}')
HS, HE, LW = [], [], []        # per line: speech start/end in take, ASR word index range
for i in range(74):
    ks = [k for k in range(len(swh)) if slh[k] == i and k in M]
    if not ks: raise SystemExit(f'line {i + 1}: no matched words')
    HS.append(WH[M[ks[0]]][0]); HE.append(WH[M[ks[-1]]][1]); LW.append((M[ks[0]], M[ks[-1]]))
# extend each line over unmatched ASR words that sit between its last match and the next line's first match
for i in range(74):
    j1 = LW[i + 1][0] if i < 73 else len(WH)
    j0 = LW[i][1]
    while j0 + 1 < j1 and (i == 73 or WH[j0 + 1][1] <= HS[i + 1] - .05) and WH[j0 + 1][0] - WH[j0][1] < .6: j0 += 1
    HE[i] = max(HE[i], WH[j0][1]); LW[i] = (LW[i][0], j0)
# and back over unmatched ASR words before its first match (e.g. a year the ASR wrote as digits)
for i in range(74):
    j0 = LW[i][0]; jp = LW[i - 1][1] if i else -1
    while j0 - 1 > jp and WH[j0][0] - WH[j0 - 1][1] < .6: j0 -= 1
    HS[i] = min(HS[i], WH[j0][0]); LW[i] = (j0, LW[i][1])

# ---------- place lines on the English timeline ----------
TEMPO = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0     # >1 shortens (never above 1.05)
assert 1.0 <= TEMPO <= 1.05
with wave.open(HWAV) as w_:
    sr = w_.getframerate(); x = np.frombuffer(w_.readframes(w_.getnframes()), dtype=np.int16).astype(np.float32)
out = np.zeros(int((DUR + 1) * sr), np.float32)
# placement: lines packed with short natural pauses, then offset so drift vs the English line starts is as small as
# possible overall (isotonic regression: Hindi can run a little ahead of or behind the visuals, never overlap itself)
LEN = [(HE[i] - HS[i]) / TEMPO for i in range(74)]
MG = [0] + [max(.18, min(HS[i] - HE[i - 1], .35)) for i in range(1, 74)]
PK = [0.0]
for i in range(1, 74): PK.append(PK[-1] + LEN[i - 1] + MG[i])
Y = [STE[i] - PK[i] for i in range(74)]
blocks = []                       # PAVA: [sum, count]
for y in Y:
    blocks.append([y, 1])
    while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
        s_, c_ = blocks.pop(); blocks[-1][0] += s_; blocks[-1][1] += c_
YF = []
for s_, c_ in blocks: YF += [s_ / c_] * c_
YF = [max(0.0, y) for y in YF]
for i in range(1, 74): YF[i] = max(YF[i], YF[i - 1])
over = PK[73] + YF[73] + LEN[73] - (DUR - 1.0)
if over > 0: YF = [max(0.0, y - over) for y in YF]
TPL = [PK[i] + YF[i] for i in range(74)]
T, rows, prev_end = [], [], 0.0
for i in range(74):
    gap_prev = HS[i] - HE[i - 1] if i else .5
    pre = min(.12, gap_prev / 2)
    post = min(.30, (HS[i + 1] - HE[i]) / 2) if i < 73 else .5
    a, b = HS[i] - pre, HE[i] + post
    speech = (HE[i] - HS[i]) / TEMPO
    mingap = max(.18, min(gap_prev, .35)) if i else 0
    t = max(TPL[i], prev_end + mingap)
    seg = x[int(a * sr):int(b * sr)]
    if TEMPO != 1.0:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', f'atempo={TEMPO}', '-f', 's16le', '-'], input=seg.astype(np.int16).tobytes(), capture_output=True, check=True)
        seg = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32)
    s0 = int((t - pre / TEMPO) * sr); n = min(len(seg), len(out) - s0)
    out[s0:s0 + n] += seg[:n]
    T.append(t); prev_end = t + speech
    rows.append((i + 1, STE[i], t, t - STE[i], speech, ENDE[i] - STE[i]))
out = np.clip(out, -32768, 32767).astype(np.int16)
with wave.open(f'{P}/vo_hi_slotted.wav', 'w') as w_:
    w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(out.tobytes())
# words in slotted time
os.makedirs(f'{ME}/outputs/align/{OUTID}', exist_ok=True)
with open(f'{ME}/outputs/align/{OUTID}/words.txt', 'w') as f:
    for i in range(74):
        for j in range(LW[i][0], LW[i][1] + 1):
            a, b, w = WH[j]
            f.write(f'{T[i] + (a - HS[i]) / TEMPO:.3f} {T[i] + (b - HS[i]) / TEMPO:.3f} {w}\n')
# coverage: every voiced part of the take must be inside some cut segment
H = int(.05 * sr); cov = np.zeros(len(x) // H, bool)
for i in range(74):
    gp = HS[i] - HE[i - 1] if i else .5; a = HS[i] - min(.12, gp / 2); b = HE[i] + (min(.30, (HS[i + 1] - HE[i]) / 2) if i < 73 else .5)
    cov[max(0, int(a / .05)):int(b / .05)] = True
e = np.array([np.sqrt((x[k * H:(k + 1) * H] ** 2).mean()) for k in range(len(cov))]); vo = 20 * np.log10(e + 1) > 52
miss = np.where(vo & ~cov)[0]
runs = []
for k in miss:
    if runs and k == runs[-1][1] + 1: runs[-1][1] = k
    else: runs.append([k, k])
print('voiced audio left out:', [(round(a * .05, 2), round((b + 1) * .05, 2)) for a, b in runs if b - a >= 2] or 'none')
print('line  en_start  hi_start  drift  hi_len  en_len')
for r in rows: print('%3d  %7.2f  %7.2f  %+5.2f  %5.2f  %5.2f' % r)
print('take length %.1f s (speech %.1f–%.1f), end of last Hindi line %.2f, video %.2f, max drift %.2f s' % (len(x) / sr, HS[0], HE[-1], prev_end, DUR, max(r[3] for r in rows)))

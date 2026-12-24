# Hand map of the Hindi take (cap2-hi2-g38) tc tokens -> Whisper word indices (Whisper's Hindi spelling is garbled; -1 = interpolate)
import json
S = json.load(open('script_hi.json')); W = [l.split(' ', 2) for l in open('words_hi_raw.txt')]
MAP = [[0, 1, 3], [4, 5, 6, 7, 8, -1],
       [9, 10, 11], [12, 14], [15],
       [16, 18, 19, 20, 21, 22], [23, 24, -1, 25, 26, -1, 29, 30],
       [31, 32, 34, 35], [36, 37], [38],
       [39, -1, 40, 41, 42, 43, 44, 45], [46, 47, 48, 49, 50, 51, 52],
       [53, 54, 55], [56, 57], [58],
       [59, -1, 60, 61, 62, 63], [64, 65], [67, 68, 69, 70],
       [71, 72, 73], [74, 75, 76],
       [77, 78, 79, 80], [81, 82, 83], [84, 85, 86], [87, 88, 91],
       [92, 93], [94, 95, 96, 97, 99],
       [100, 101, 102, 103], [104, 105], [106],
       [108, -1, -1, 109, 110, 111, 112, 113], [114, 115, 116, 117, 118, 119],
       [120, 121, 122, 124, 125], [126, 127, 128, 129],
       [130, 131, 132, 133, -1, 134], [135], [136, 137]]
toks = [c.split() for L in S['lines'] for c in L['tc']]
assert len(toks) == len(MAP), (len(toks), len(MAP))
out = []
for tk, mp in zip(toks, MAP):
    assert len(tk) == len(mp), (tk, mp)
    for t, i in zip(tk, mp):
        if i >= 0: out.append(f'{W[i][0]} {W[i][1]} {t}')
open('words_hi_fix.txt', 'w').write('\n'.join(out) + '\n'); print(len(out), 'mapped')

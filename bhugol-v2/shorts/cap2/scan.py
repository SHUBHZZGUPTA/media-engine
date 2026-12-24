# QC scan of a finished Short: sudden jumps (frame-to-frame change), frozen stretches, flat-colour frames.
import sys, subprocess, numpy as np
F = sys.argv[1]; W, H = 108, 192
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', F], capture_output=True, text=True).stdout)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', F, '-vf', f'fps=30,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.int16)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2, 3)); t = (np.arange(len(d)) + 1) / 30
med = np.median(d) + 1e-6
jumps = [round(float(x), 2) for x, v in zip(t, d) if v > max(25, 6 * med) and x > .2]
frozen, run = [], 0
for i, v in enumerate(d):
    run = run + 1 if v < .25 else 0
    if run == 20 and .5 < t[i] < dur - .5: frozen.append(round(float(t[i] - 20 / 30), 2))
q = (fr // 32).reshape(len(fr), -1, 3); flat = []
for i in range(0, len(q), 3):
    _, c = np.unique(q[i], axis=0, return_counts=True)
    if c.max() / q.shape[1] > .45: flat.append(round(i / 30, 2))
print(f'{F}: {len(fr)} frames, {dur:.2f} s, median change {med:.2f}')
print(' jumps (big frame-to-frame change):', jumps[:30])
print(' frozen mid-video:', frozen)
print(' flat-colour frames (>45% one colour):', len(flat), flat[:20])

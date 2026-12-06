"""RIFE frame-interpolation smoother for Kaggle (T4 GPU), 6 Dec 2026.

Fixes choppy AI video (Google Flow / Veo motion control) with Practical-RIFE (hzwer, MIT), model 4.25 by default.
Flow clips are 24 fps containers, but motion-control output often holds only ~18 real frames a second, padded to 24 by
repeating every 4th frame (step-step-step-freeze judder). Plain interpolation keeps that freeze, so this script:
  1. measures frame-to-frame change, finds repeated frames (and a regular repeat cadence if there is one) and drops them;
  2. treats the remaining unique frames as evenly spaced over the clip's real duration;
  3. rebuilds every output frame at its exact time with RIFE's arbitrary-timestep inference (v4.x), at each target fps.
It also renders the plain variant (RIFE on the original frames, no dedup) when asked, so the two can be compared.

Params (JSON, prepended by tools/kaggle_run.py as JOB_PARAMS):
  name          output prefix
  src_dir       folder under gpu/ holding the input clip(s)
  src_file      the clip file name (or src_parts: [..] + src_sha256 for a split file)
  drive_parts   instead of src_dir/src_file: Google Drive file ids (link-shared for the run only) joined in order;
                use this for clips that must not go into this public repo
  src_sha256    optional check of the joined input
  targets       list of output fps, e.g. [60, 24]
  plain_fps     optional: also render plain RIFE (no dedup) at this fps for comparison
  model         "4.25" (default) or "4.26"
  scale         RIFE flow scale, 1.0 for <=1080p (default), 0.5 for 4K
  dedup_ratio   a frame counts as a repeat when its change is below this share of the local median change (default 0.3)
  montage       true -> also writes original | smoothed side by side at the first target fps
  crf           x264 quality for the outputs (default 14)
  encrypt_pubkey  RSA public key (PEM). When set, videos and stills leave Kaggle only as <name>.tar.enc.partNN plus
                <name>.key.enc (AES-256 key wrapped with RSA-OAEP), so private clips never appear in this public repo
Outputs (each < 38 MB, else split into .partNN): <name>_<fps>fps.mp4, <name>_plain_<fps>fps.mp4, <name>_compare.mp4,
stills/ (original vs smoothed crops for QC), <name>.json (diagnosis, dropped frames, timings).
"""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

OUT = "/kaggle/working"
W = "/tmp/rife"
P = json.loads(JOB_PARAMS)  # noqa: F821  (prepended by tools/kaggle_run.py)
NAME = P["name"]
BASE = f"https://raw.githubusercontent.com/SHUBHZZGUPTA/media-engine/main/gpu/{P.get('src_dir', 'rife')}/"
MODEL_IDS = {"4.25": "1ZKjcbmt1hypiFprJPIKW0Tt0lr_2i7bg", "4.26": "1gViYvvQrtETBgU1w8axZSsr7YUuw31uy"}
os.makedirs(OUT, exist_ok=True)
os.makedirs(W, exist_ok=True)
RES = {"params": P, "steps": {}}
REP = f"{OUT}/{NAME}.json"


def save():
    json.dump(RES, open(REP, "w"), indent=1)


def sh(cmd, timeout=900, cwd=None):
    t = time.time()
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        return p.returncode, round(time.time() - t, 1), p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return 124, round(time.time() - t, 1), "TIMEOUT"


def stop(v):
    RES["verdict"] = v
    save()
    print(v)
    raise SystemExit(0)


# ---- hardware + tools ---------------------------------------------------------------------------------------------
RES["steps"]["hardware"] = sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader")[2].strip()
if sh("which ffmpeg")[0] != 0:
    sh("apt-get update -qq && apt-get install -y -qq ffmpeg", timeout=900)
RES["steps"]["ffmpeg"] = sh("ffmpeg -version")[2].splitlines()[0] if sh("which ffmpeg")[0] == 0 else "missing"
save()

# Older GPUs (P100 = sm_60) can be missing from the newest torch builds: test a real kernel, else install one that has them.
GPU_TEST = ("python -c \"import torch;x=torch.randn(1,3,64,64,device='cuda');"
            "print(torch.nn.functional.conv2d(x,torch.randn(3,3,3,3,device='cuda')).sum().item())\"")
c, s, o = sh(GPU_TEST, timeout=300)
RES["steps"]["gpu_test"] = [c, o[-300:]]
if c != 0:
    c2, s2, o2 = sh("pip install -q torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121",
                    timeout=1200)
    c, s, o = sh(GPU_TEST, timeout=300)
    RES["steps"]["torch_reinstall"] = [c2, c, o[-300:]]
    if c != 0:
        stop("GPU KERNELS UNAVAILABLE for this torch/GPU pair")
save()

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch.nn import functional as F  # noqa: E402

if not torch.cuda.is_available():
    stop("NO GPU: torch cannot see CUDA")
dev = torch.device("cuda")
torch.set_grad_enabled(False)
torch.backends.cudnn.enabled = True
torch.backends.cudnn.benchmark = True

# ---- input clip ---------------------------------------------------------------------------------------------------
src = f"{W}/input.mp4"
sh("pip install -q gdown", timeout=300)
if P.get("drive_parts"):  # private clips: Drive file ids shared by link only for the run, never stored in the repo
    with open(src, "wb") as f:
        for k, fid in enumerate(P["drive_parts"]):
            part = f"{W}/in.part{k:02d}"
            sh(f"gdown -q {fid} -O {part} || gdown -q --id {fid} -O {part}", timeout=300)
            if not os.path.exists(part):
                stop(f"DRIVE PART {k} DOWNLOAD FAILED")
            f.write(open(part, "rb").read())
elif P.get("src_parts"):
    with open(src, "wb") as f:
        for part in P["src_parts"]:
            f.write(urllib.request.urlopen(BASE + part, timeout=120).read())
else:
    urllib.request.urlretrieve(BASE + P["src_file"], src)
if P.get("src_sha256") and hashlib.sha256(open(src, "rb").read()).hexdigest() != P["src_sha256"]:
    stop("INPUT SHA256 MISMATCH")

# ---- Practical-RIFE code + model ----------------------------------------------------------------------------------
REPO = f"{W}/Practical-RIFE"
c, s, o = sh(f"git clone -q --depth 1 https://github.com/hzwer/Practical-RIFE {REPO}", timeout=300)
RES["steps"]["clone"] = [c, s]
if c != 0:
    stop("CLONE FAILED: " + o[-400:])
want =str(P.get("model", "4.25"))
order = [want] + [m for m in MODEL_IDS if m != want]
got = None
for m in order:
    z = f"{W}/rife_{m}.zip"
    c, s, o = sh(f"gdown -q {MODEL_IDS[m]} -O {z} || gdown -q --id {MODEL_IDS[m]} -O {z}", timeout=600)
    if os.path.exists(z) and os.path.getsize(z) > 1_000_000:
        sh(f"rm -rf {W}/m && mkdir -p {W}/m && cd {W}/m && unzip -q -o {z}")
        pk = glob.glob(f"{W}/m/**/flownet.pkl", recursive=True)
        if pk:
            d = os.path.dirname(pk[0])
            os.makedirs(f"{REPO}/train_log", exist_ok=True)
            for fpath in glob.glob(f"{d}/*"):
                shutil.copy(fpath, f"{REPO}/train_log/")
            got = m
            break
    RES["steps"][f"model_{m}_download"] = o[-300:]
RES["steps"]["model"] = got
save()
if not got:
    stop("MODEL DOWNLOAD FAILED (Google Drive)")

sys.path.insert(0, REPO)
os.chdir(REPO)
from train_log.RIFE_HDv3 import Model  # noqa: E402

model = Model()
model.load_model(f"{REPO}/train_log", -1)
model.eval()
model.device()
RES["steps"]["model_version"] = getattr(model, "version", None)
save()

# ---- read frames + diagnose repeats -------------------------------------------------------------------------------
cap = cv2.VideoCapture(src)
fps_in = cap.get(cv2.CAP_PROP_FPS) or 24.0
frames = []
while True:
    ok, fr = cap.read()
    if not ok:
        break
    frames.append(fr)
cap.release()
n = len(frames)
if n < 3:
    stop(f"TOO FEW FRAMES ({n})")
H, Wd = frames[0].shape[:2]
dur = n / fps_in


def small(fr):
    return cv2.cvtColor(cv2.resize(fr, (Wd // 4, H // 4)), cv2.COLOR_BGR2GRAY).astype(np.float32)


sm = [small(f) for f in frames]
diff = np.array([np.abs(sm[i + 1] - sm[i]).mean() for i in range(n - 1)])  # diff[i]: frame i -> i+1
loc = np.array([np.median(diff[max(0, i - 6):i + 7]) for i in range(len(diff))])
ratio = diff / np.maximum(loc, 1e-6)
thr = float(P.get("dedup_ratio", 0.3))
repeat = [i + 1 for i in range(len(diff)) if ratio[i] < thr]  # frame i+1 repeats frame i
# Regular cadence: if one phase (mod 4/5/6) holds most repeats, drop that whole phase so timing stays even.
cadence = None
for period in (4, 5, 6, 3):
    if len(repeat) < 3:
        break
    counts = np.bincount([r % period for r in repeat], minlength=period)
    ph = int(counts.argmax())
    lows = [ratio[i - 1] for i in range(1, n) if i % period == ph]
    others = [ratio[i - 1] for i in range(1, n) if i % period != ph]
    if counts[ph] >= 0.7 * len(repeat) and np.median(lows) < 0.5 * np.median(others):
        cadence = {"period": period, "phase": ph, "repeats_in_phase": int(counts[ph]),
                   "median_ratio_phase": round(float(np.median(lows)), 3),
                   "median_ratio_other": round(float(np.median(others)), 3)}
        break
if cadence:
    drop = sorted(set(i for i in range(1, n) if i % cadence["period"] == cadence["phase"]))
else:
    drop = sorted(set(repeat))
keep = [i for i in range(n) if i not in set(drop)]
uniq_fps = len(keep) / dur
RES["diagnosis"] = {"frames": n, "fps_in": fps_in, "size": [Wd, H], "duration_s": round(dur, 3),
                    "repeat_frames_found": len(repeat), "cadence": cadence, "dropped": len(drop),
                    "unique_frames": len(keep), "unique_fps": round(uniq_fps, 2),
                    "diff_median": round(float(np.median(diff)), 2)}
save()

# ---- RIFE ---------------------------------------------------------------------------------------------------------
scale = float(P.get("scale", 1.0))
tmp = max(128, int(128 / scale))
ph_, pw_ = ((H - 1) // tmp + 1) * tmp, ((Wd - 1) // tmp + 1) * tmp
pad = (0, pw_ - Wd, 0, ph_ - H)
_cache = {}


def tens(idx):
    if idx not in _cache:
        if len(_cache) > 6:
            _cache.pop(next(iter(_cache)))
        t = torch.from_numpy(np.ascontiguousarray(frames[idx][:, :, ::-1].transpose(2, 0, 1))).to(dev).unsqueeze(0).float() / 255.
        _cache[idx] = F.pad(t, pad)
    return _cache[idx]


def to_np(t):
    return (t[0] * 255.).clamp(0, 255).byte().cpu().numpy().transpose(1, 2, 0)[:H, :Wd][:, :, ::-1]


def render(seq, seq_fps, out_fps, path, crf):
    """seq: frame indices treated as evenly spaced at seq_fps; writes out_fps video of the clip's duration + audio."""
    n_out = int(round(dur * out_fps))
    cmd = (f"ffmpeg -y -hide_banner -loglevel error -f rawvideo -pix_fmt bgr24 -s {Wd}x{H} -r {out_fps} -i - "
           f"-i {src} -map 0:v -map 1:a? -c:v libx264 -preset slow -crf {crf} -pix_fmt yuv420p "
           f"-c:a copy -movflags +faststart {path}")
    p = subprocess.Popen(cmd, shell=True, stdin=subprocess.PIPE)
    t0 = time.time()
    for k in range(n_out):
        pos = min(k / out_fps * seq_fps, len(seq) - 1)
        j = int(pos)
        frac = pos - j
        if frac < 1e-3 or j >= len(seq) - 1:
            img = frames[seq[j]]
        elif frac > 1 - 1e-3:
            img = frames[seq[j + 1]]
        else:
            img = to_np(model.inference(tens(seq[j]), tens(seq[j + 1]), frac, scale))
        p.stdin.write(np.ascontiguousarray(img).tobytes())
    p.stdin.close()
    p.wait()
    return {"frames_out": n_out, "seconds": round(time.time() - t0, 1), "rc": p.returncode,
            "mb": round(os.path.getsize(path) / 1e6, 2) if os.path.exists(path) else None}


crf = int(P.get("crf", 14))
targets = P.get("targets", [60])
outs = {}
for fps_out in targets:
    path = f"{W}/{NAME}_{fps_out}fps.mp4"
    RES["steps"][f"render_{fps_out}"] = render(keep, uniq_fps, fps_out, path, crf)
    outs[f"{fps_out}"] = path
    save()
if P.get("plain_fps"):
    pf = P["plain_fps"]
    path = f"{W}/{NAME}_plain_{pf}fps.mp4"
    RES["steps"][f"render_plain_{pf}"] = render(list(range(n)), fps_in, pf, path, crf)
    outs[f"plain_{pf}"] = path
    save()

# ---- side-by-side + QC stills -------------------------------------------------------------------------------------
if P.get("montage") and targets:
    a = outs[str(targets[0])]
    cmp_ = f"{W}/{NAME}_compare.mp4"
    lbl = "drawtext=text='{t}':x=20:y=20:fontsize=44:fontcolor=white:box=1:boxcolor=black@0.6"
    vf = (f"[0:v]fps={targets[0]},scale={Wd // 2}:{H // 2},{lbl.format(t='ORIGINAL')}[l];"
          f"[1:v]scale={Wd // 2}:{H // 2},{lbl.format(t=f'RIFE {got} dedup {targets[0]}fps')}[r];[l][r]hstack[v]")
    c, s, o = sh(f"ffmpeg -y -hide_banner -loglevel error -i {src} -i {a} -filter_complex \"{vf}\" -map [v] -map 1:a? "
                 f"-c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy {cmp_}", timeout=900)
    if c != 0:  # drawtext may lack a font: retry without labels
        vf = vf.replace("," + lbl.format(t="ORIGINAL"), "").replace("," + lbl.format(t=f"RIFE {got} dedup {targets[0]}fps"), "")
        c, s, o = sh(f"ffmpeg -y -hide_banner -loglevel error -i {src} -i {a} -filter_complex \"{vf}\" -map [v] -map 1:a? "
                     f"-c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy {cmp_}", timeout=900)
    RES["steps"]["compare"] = [c, s, o[-300:]]
    outs["compare"] = cmp_
STILLS = f"{W}/stills"
os.makedirs(STILLS, exist_ok=True)
if targets:
    a = outs[str(targets[0])]
    # the frames with the most motion are where interpolation artefacts show (legs, hands)
    top = sorted(np.argsort(diff)[-3:].tolist())
    for i in top:
        t = (i + 0.5) / fps_in
        sh(f"ffmpeg -y -hide_banner -loglevel error -ss {t:.3f} -i {a} -frames:v 1 -q:v 2 {STILLS}/smooth_t{t:.2f}.jpg")
        sh(f"ffmpeg -y -hide_banner -loglevel error -ss {t:.3f} -i {src} -frames:v 1 -q:v 2 {STILLS}/orig_t{t:.2f}.jpg")

# ---- copy outputs (< 38 MB each, else split) ----------------------------------------------------------------------
pub = P.get("encrypt_pubkey")
if pub:
    # Private clip: the repo is public, so nothing viewable leaves Kaggle. Videos + stills go into one tar, encrypted
    # with a fresh AES key that is itself encrypted to the given RSA public key (only the chat holds the private key).
    pack = f"{W}/pack"
    os.makedirs(pack, exist_ok=True)
    for path in outs.values():
        if os.path.exists(path):
            shutil.copy(path, pack)
    shutil.copytree(STILLS, f"{pack}/stills")
    open(f"{W}/pub.pem", "w").write(pub)
    cmds = [f"tar -C {pack} -cf {W}/out.tar .",
            f"openssl rand -hex 32 > {W}/aes.key",
            f"openssl enc -aes-256-cbc -pbkdf2 -salt -in {W}/out.tar -out {W}/out.tar.enc -pass file:{W}/aes.key",
            f"openssl pkeyutl -encrypt -pubin -inkey {W}/pub.pem -pkeyopt rsa_padding_mode:oaep "
            f"-in {W}/aes.key -out {OUT}/{NAME}.key.enc",
            f"split -b 36m -d -a 2 {W}/out.tar.enc {OUT}/{NAME}.tar.enc.part"]
    for cmd in cmds:
        c, s, o = sh(cmd, timeout=900)
        if c != 0:
            stop("ENCRYPT FAILED: " + o[-300:])
    RES["encrypted"] = True
else:
    shutil.copytree(STILLS, f"{OUT}/stills", dirs_exist_ok=True)
    for key, path in outs.items():
        if not os.path.exists(path):
            continue
        if os.path.getsize(path) < 38_000_000:
            shutil.copy(path, OUT)
        else:
            sh(f"split -b 36m -d -a 2 {path} {OUT}/{os.path.basename(path)}.part")
RES["outputs"] = sorted(os.listdir(OUT))
RES["verdict"] = "OK"
save()
print(json.dumps(RES, indent=1))

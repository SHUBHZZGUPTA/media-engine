"""Runs on Kaggle (T4 GPU). Renders BHUGOL "drain the sea" 3D clips (three.js pages built by longform/drain/engine/clips.py)
ON THE GPU ONLY. Copy of india_clips_render.py (Dec 2026) with the source taken from gpu/<src_dir>/<src_parts> (cat'd in order).

Same GPU recipe as snake3d_render.py (proven on this account): Chrome headless shell + NVIDIA GL user-space libs from the
matching driver debs + --use-gl=angle --use-angle=gl-egl. A probe checks the WebGL renderer string first; if it is not the
NVIDIA T4, the job stops and renders nothing (no CPU fallback).
Source = gpu/<src_dir>/<src_parts...> joined (checked by sha256): one folder per clip with index.html (seekable via
window.__timelines.main). Each clip is rendered at 1920x1080, 30 fps -> /kaggle/working/<id>.mp4 + <id>_last.jpg.
"""
import hashlib
import json
import os
import re
import subprocess
import time
import urllib.request

OUT = "/kaggle/working"
W = "/tmp/clips"
P = json.loads(JOB_PARAMS)  # noqa: F821  (prepended by tools/kaggle_run.py)
BASE = f"https://raw.githubusercontent.com/SHUBHZZGUPTA/media-engine/{P.get('branch', 'main')}/gpu/{P['src_dir']}/"
os.makedirs(OUT, exist_ok=True)
RES = {"params": {k: v for k, v in P.items() if k != "clips"}, "steps": {}}


def save():
    json.dump(RES, open(f"{OUT}/{P.get('name', 'drain')}.json", "w"), indent=1)


def sh(cmd, timeout=900, cwd=None):
    t = time.time()
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        return p.returncode, round(time.time() - t, 1), p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return 124, round(time.time() - t, 1), "TIMEOUT"


def stop(v):
    RES["verdict"] = v; save(); print(v); raise SystemExit(0)


_, _, smi = sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader")
RES["steps"]["hardware"] = smi.strip()
DRIVER = smi.strip().splitlines()[0].split(",")[-1].strip() if smi.strip() else ""
if not DRIVER:
    stop("NO GPU")
code, _, out = sh("node -v")
if code != 0 or int(out.strip().lstrip("v").split(".")[0] or 0) < 20:
    sh("pip install -q nodejs-wheel-binaries", timeout=600)
CHROME_LIBS = ("libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libxrandr2 libxkbcommon0 libxfixes3 libxcomposite1 "
               "libxdamage1 libgbm1 libcups2 libpango-1.0-0 libcairo2 libegl1 libgl1 libvulkan1 pciutils fonts-dejavu-core")
c, _, _ = sh(f"apt-get update -qq && apt-get install -y -qq {CHROME_LIBS} libasound2", timeout=600)
if c != 0:
    sh(f"apt-get install -y -qq {CHROME_LIBS} libasound2t64", timeout=600)
major_v = DRIVER.split(".")[0]
cmd = ("export DEBIAN_FRONTEND=noninteractive; mkdir -p /tmp/debs && cd /tmp/debs && "
       f"for p in libnvidia-gl-{major_v} libnvidia-gpucomp-{major_v} libnvidia-egl-wayland1; do "
       f"V=$(apt-cache madison $p | awk '{{print $3}}' | grep '^{DRIVER}' | head -1); "
       "[ -z \"$V\" ] && V=$(apt-cache madison $p | awk '{print $3}' | head -1); "
       "[ -n \"$V\" ] && apt-get download -qq $p=$V; done; for d in *.deb; do dpkg -x $d / && echo unpacked $d; done; ldconfig")
RES["steps"]["nvidia_debs"] = re.findall(r"unpacked (\S+)", sh(cmd, timeout=900)[2])
sh("pip install -q imageio-ffmpeg", timeout=600)
FF = sh("python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())'")[2].strip().splitlines()[-1]
save()

os.makedirs(f"{W}/web", exist_ok=True)
tgz = f"{W}/web.tgz"
with open(tgz, "wb") as fo:
    for part in P["src_parts"]:
        fo.write(urllib.request.urlopen(BASE + part, timeout=600).read())
sha = hashlib.sha256(open(tgz, "rb").read()).hexdigest()
RES["steps"]["source"] = {"sha256": sha, "ok": sha == P["src_sha256"]}
if sha != P["src_sha256"]:
    stop("SOURCE MISMATCH")
sh(f"tar -xzf {tgz} -C {W}/web")
json.dump({"name": "clips", "private": True, "type": "module", "dependencies": {"puppeteer-core": "23.11.1", "@puppeteer/browsers": "2.6.1"}},
          open(f"{W}/package.json", "w"))
c, _, log = sh("npm install --no-audit --no-fund 2>&1 | tail -3 && npx @puppeteer/browsers install chrome-headless-shell@stable --path /tmp/chs 2>&1 | tail -2", cwd=W, timeout=900)
RES["steps"]["npm"] = {"exit": c, "tail": log[-400:]}
CH = sh("find /tmp/chs -type f -name chrome-headless-shell | head -1")[2].strip()
if not CH:
    stop("NO BROWSER")
save()
srv = subprocess.Popen(["python3", "-m", "http.server", "8765"], cwd=f"{W}/web", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)

RENDER = r'''import puppeteer from "puppeteer-core";
import { spawn } from "node:child_process";
import fs from "node:fs";
const [chrome, ff, outDir, clipsJson, q] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath: chrome, headless: "shell", protocolTimeout: 900000,
  args: ["--no-sandbox", "--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--use-gl=angle", "--use-angle=gl-egl"] });
const p = await b.newPage(); await p.setViewport({ width: 1920, height: 1080 });
p.on("pageerror", e => console.log("PAGEERR", e.message)); p.on("console", m => console.log("CONSOLE", m.text().slice(0, 160)));
p.on("response", r => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url()); });
let checked = false;
for (const [cid, dur] of JSON.parse(clipsJson)) {
  await p.goto(`http://127.0.0.1:8765/${cid}/index.html`);
  const tl0 = Date.now(); let ok = false;
  for (let i = 0; i < 120; i++) {
    const s = await p.evaluate(() => ({ tl: !!(window.__timelines && window.__timelines.main), fonts: document.fonts.status, ready: document.readyState }));
    if (s.tl) { ok = true; break; }
    if (i % 10 == 0) console.log("WAIT", cid, JSON.stringify(s));
    await new Promise(r => setTimeout(r, 1000));
  }
  console.log(ok ? "READY" : "NOT_READY", cid, Date.now() - tl0, "ms"); if (!ok) continue;
  if (!checked) {
    const gl = await p.evaluate(() => { const c = document.querySelector("canvas"); const g = c.getContext("webgl2") || c.getContext("webgl");
      const e = g.getExtension("WEBGL_debug_renderer_info"); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER); });
    fs.writeFileSync(`${outDir}/renderer.txt`, gl); console.log("GLRENDERER", gl);
    if (!/nvidia|tesla|t4/i.test(gl) || /swiftshader|llvmpipe|software/i.test(gl)) { console.log("NOT_GPU"); await b.close(); process.exit(3); }
    checked = true;
  }
  const t0 = Date.now(); const out = `${outDir}/${cid}.mp4`; const n = Math.round(dur * 30);
  const enc = spawn(ff, ["-v", "error", "-y", "-f", "image2pipe", "-framerate", "30", "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "__CRF__", "-pix_fmt", "yuv420p", out], { stdio: ["pipe", "inherit", "inherit"] });
  let last = null;
  for (let f = 0; f < n; f++) {
    await p.evaluate(t => { window.__timelines.main.seek(t, false); }, f / 30);
    const buf = await p.screenshot({ type: "jpeg", quality: Number(q) }); last = buf;
    if (!enc.stdin.write(buf)) await new Promise(r => enc.stdin.once("drain", r));
  }
  enc.stdin.end(); await new Promise(r => enc.on("close", r));
  if (last) fs.writeFileSync(`${outDir}/${cid}_last.jpg`, last);
  console.log("CLIP_DONE", cid, n, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
await b.close(); console.log("ALL_DONE");
'''
open(f"{W}/render.mjs", "w").write(RENDER.replace("__CRF__", str(P.get("crf", 16))))
clips = [[c["id"], c["dur"]] for c in P["clips"]]
c, s, log = sh(f"node render.mjs {CH} {FF} {OUT} '{json.dumps(clips)}' {P.get('jpeg_q', 95)}", cwd=W, timeout=P.get("render_timeout_s", 5400))
srv.terminate()
RES["steps"]["render"] = {"exit": c, "secs": s, "tail": log[-1500:]}
RES["renderer"] = open(f"{OUT}/renderer.txt").read() if os.path.exists(f"{OUT}/renderer.txt") else None
done = sorted(f[:-4] for f in os.listdir(OUT) if f.endswith(".mp4"))
for f in done:   # keep every committed file under 38 MB
    fp = f"{OUT}/{f}.mp4"
    if os.path.getsize(fp) > 38 * 2 ** 20: sh(f"split -b 36M -d -a 2 {fp} {fp}.part && rm {fp}")
RES["files"] = done
RES["verdict"] = "GPU RENDER COMPLETE" if c == 0 and len(done) == len(clips) else f"INCOMPLETE exit {c}, {len(done)}/{len(clips)}"
save()
print(RES["verdict"])

#!/usr/bin/env python3
"""Build drain clips (one folder per clip with index.html + assets) from a clips JSON, and pack them for Kaggle.
Usage: python3 clips.py <clips.json> <assets_dir> <work_dir> [--only=a,b] [--tar=out.tgz]
clips.json: {"<id>": {"grid": "<name>", "bbox": [L0,L1,B0,B1], "dur": s, "exag": k, "comp": m, "cam": [[t,lon,lat,dist,az,tilt,(ease)],..],
                     "water": [[t, level_m, satMix,(ease)],..], "labels": [...], "chapter": {...}, "gauge_max": m}}
"""
import json, os, shutil, sys, tarfile
ME = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(ME, "..", "..", ".."))
args = [a for a in sys.argv[1:] if not a.startswith("--")]; CL = json.load(open(args[0])); A = args[1]; WK = args[2]
ONLY = next((a.split("=")[1].split(",") for a in sys.argv if a.startswith("--only=")), None)
TAR = next((a.split("=")[1] for a in sys.argv if a.startswith("--tar=")), None)
NM = "/home/claude/hfwork/node_modules"
FONTS = os.path.join(ROOT, "bhugol-gta", "engine", "fonts")
SH = os.path.join(WK, "_shared"); os.makedirs(SH, exist_ok=True)
def share(src, name, dst):
    if not os.path.exists(os.path.join(SH, name)): shutil.copy(src, os.path.join(SH, name))
    if os.path.lexists(dst): os.remove(dst)
    os.symlink(os.path.relpath(os.path.join(SH, name), os.path.dirname(dst)), dst)
TPL = next((a.split("=")[1] for a in sys.argv if a.startswith("--tpl=")), "drain.html")
tpl = open(os.path.join(ME, TPL)).read()
ids = []
for cid, d in CL.items():
    if ONLY and cid not in ONLY: continue
    P = os.path.join(WK, cid); shutil.rmtree(P, ignore_errors=True); os.makedirs(os.path.join(P, "assets"))
    meta = json.load(open(os.path.join(A, d["grid"] + ".json"))); meta["bbox"] = d["bbox"]; d = dict(d, meta=meta)
    for f in (meta["elev"], meta["sat"]): share(os.path.join(A, f), f, os.path.join(P, "assets", f))
    for f in ("bsd800.woff2", "bsd900.woff2", "in800.woff2"): share(os.path.join(FONTS, f), f, os.path.join(P, "assets", f))
    share(os.path.join(NM, "gsap/dist/gsap.min.js"), "gsap.min.js", os.path.join(P, "gsap.min.js"))
    share(os.path.join(NM, "three/build/three.module.min.js"), "three.module.min.js", os.path.join(P, "three.module.min.js"))
    share(os.path.join(ME, "engine.js"), "engine.js", os.path.join(P, "engine.js"))
    open(os.path.join(P, "index.html"), "w").write(tpl.replace("__DATA__", json.dumps(d)).replace("__DUR__", "%.3f" % d["dur"]))
    ids.append(cid)
print("built", ids)
if TAR:
    with tarfile.open(TAR, "w:gz") as tf:
        tf.add(SH, arcname="_shared")
        for cid in ids: tf.add(os.path.join(WK, cid), arcname=cid)
    print("tar", TAR, os.path.getsize(TAR))

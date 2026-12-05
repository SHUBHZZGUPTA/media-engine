#!/usr/bin/env python3
"""Stage the GPU render station (artifact files) for a set of clips.
Usage: python3 build_station.py <clips.json> <assets_dir> <out_dir>
Writes out_dir/{index.html, engine.js, three.module.min.js, gsap.min.js, mp4-muxer.js, clips.json, assets/*} and prints the file list."""
import json, os, shutil, sys
ME = os.path.dirname(os.path.abspath(__file__)); NM = "/home/claude/hfwork/node_modules"
CL = json.load(open(sys.argv[1])); A = sys.argv[2]; O = sys.argv[3]
os.makedirs(os.path.join(O, "assets"), exist_ok=True)
shutil.copy(os.path.join(ME, "station.html"), os.path.join(O, "index.html")); shutil.copy(os.path.join(ME, "engine.js"), O)
shutil.copy(os.path.join(NM, "three/build/three.module.min.js"), O); shutil.copy(os.path.join(NM, "gsap/dist/gsap.min.js"), O)
shutil.copy(os.path.join(NM, "mp4-muxer/build/mp4-muxer.js"), O)
out = {}
for cid, d in CL.items():
    if cid.startswith("__"): out[cid] = d; continue
    meta = json.load(open(os.path.join(A, d["grid"] + ".json"))); meta["bbox"] = d["bbox"]; out[cid] = dict(d, meta=meta)
    for f in (meta["elev"], meta["sat"]): shutil.copy(os.path.join(A, f), os.path.join(O, "assets", f))
json.dump(out, open(os.path.join(O, "clips.json"), "w"))
for r, _, fs in os.walk(O):
    for f in fs: p = os.path.join(r, f); print(os.path.relpath(p, O), os.path.getsize(p))

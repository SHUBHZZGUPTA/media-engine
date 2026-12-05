#!/usr/bin/env python3
"""Make the depth grid + imagery assets for one drain scene.
Usage: python3 prep_grid.py <dem.tif> <sat.jpg> <out_dir> <name> [--w=2048] [--smooth=1.2]
Writes <out_dir>/<name>_elev.png (RGB-packed metres: v = (el + 11000) / 22000 * (2^24 - 1)), <name>_sat.jpg, <name>.json (meta).
The DEM is NOAA ETOPO 2022 (15 arc-second, bedrock/bathymetry in metres, exported as float32 GeoTIFF over the same bbox as the imagery).
"""
import json, os, sys
import numpy as np, tifffile, cv2
from PIL import Image

dem, sat, out, name = sys.argv[1:5]
opt = dict(a[2:].split("=") for a in sys.argv[5:] if a.startswith("--"))
W = int(opt.get("w", 2048)); SM = float(opt.get("smooth", 1.2))
el = tifffile.imread(dem).astype(np.float64)
if el.ndim == 3: el = el[..., 0]
el[~np.isfinite(el)] = np.nan; el[np.abs(el) > 12000] = np.nan
el = np.where(np.isnan(el), np.nanmedian(el), el)
im = Image.open(sat).convert("RGB"); H = round(W * im.height / im.width)
g = cv2.resize(el.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float64)
if SM > 0: g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), SM * W / el.shape[1]).astype(np.float64)
v = np.clip((g + 11000) / 22000, 0, 1) * (2 ** 24 - 1); v = v.astype(np.uint32)
rgb = np.stack([(v >> 16) & 255, (v >> 8) & 255, v & 255], -1).astype(np.uint8)
os.makedirs(out, exist_ok=True)
Image.fromarray(rgb).save(os.path.join(out, f"{name}_elev.png"), optimize=True)
im.resize((W * 2 if im.width >= W * 2 else im.width, round((W * 2 if im.width >= W * 2 else im.width) * im.height / im.width)), Image.LANCZOS).save(os.path.join(out, f"{name}_sat.jpg"), quality=92)
meta = {"elev": f"{name}_elev.png", "sat": f"{name}_sat.jpg", "size": [W, H], "min": round(float(g.min()), 1), "max": round(float(g.max()), 1)}
json.dump(meta, open(os.path.join(out, f"{name}.json"), "w"))
print(meta)

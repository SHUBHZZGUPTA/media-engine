# Drain-the-sea long-form (BHUGOL, Dec 2026)

Recreation format of Longitude Lab's "We Drained the Sea Around India": real ETOPO 2022 depth grids, a flat water level lowered on
keyframes, a SEA LEVEL counter, place labels and lines projected from the 3D camera, 2D diagrams, CC-BY footage, word-timed captions.

- `engine/engine.js` — the 3D drain renderer (three.js): terrain from an RGB-packed elevation PNG, satellite on land, sand/grey sea floor, depth-coloured water sheet, optional "today's sea level" disc.
- `engine/station.html` — GPU render station published as a Claude artifact; opened in the Claude desktop browser pane it renders clips on the laptop GPU, encodes MP4 with WebCodecs and uploads them as artifact assets.
- `engine/kclip.html` + `gpu/drain_render.py` — the same clips on Kaggle (sources on the `drain-src` branch, not main).
- `engine/prep_grid.py` (NOAA ETOPO exportImage tif + imagery -> assets), `engine/clips.py`, `engine/build_station.py`, `engine/track_gen.mjs` (per-frame HUD/label/line tracks without rendering), `engine/preview.mjs` (CPU stills, QC only).
- `compose/` — fork of bhugol-gta/engine: `make_drain.py` (d3()/clip()/diag() helpers), `engine.html` (+ SEA LEVEL HUD, projected labels and lines), `diagrams.html` + `render_diagrams.mjs` (2D canvas diagrams, CPU is fine).
- `example-india/` — plan, script, kit, credits for the India video.
Never render the 3D clips on Claude's CPU (Shubham's rule); CPU stills for framing checks are fine.

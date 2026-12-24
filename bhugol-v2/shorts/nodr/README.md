# "You Can't Drive to These 5 US Places?" countdown Short (18 Dec 2026), canvas zoom engine

Posted: EN huTpF1S6bng, HI vyN1hvlViso, Instagram DhGFHFHq3NW. EN 48.5 s, HI 39.8 s (tighter Hindi script for the low avg-% alert).

What's new vs the one-take examples: a **continent-to-street camera** in one Web-Mercator world (500 m per unit), drawn on a
`<canvas>` from a pyramid of plates (Blue Marble wide/context, Sentinel-2 cloudless region + close, NAIP close; feathered WebP,
colour-matched to the layer under them, NAIP no-data masked). Camera keys fly with van Wijk & Nuij smooth zoom-pan (`izoom`),
vectors ride in an SVG with the same transform; line widths stay in screen px via the `--iz` CSS variable (non-scaling-stroke
does not counter CSS transforms). The timeline must be registered on `fonts.ready` (not after image decode) or HyperFrames
renders a static page; images sit in a hidden DOM container so the renderer waits for them.

## Rebuild from the repo (nothing local needed)
```
mkdir -p ~/nodr/{fetch,img,assets} && cd ~/nodr && cp /home/claude/media-engine/bhugol-v2/shorts/nodr/* .
cp media-engine/bhugol-gta/engine/fonts/{bsd900,bsd800,arch800}.woff2 media-engine/bhugol-gta/engine/fonts/{emoji.ttf,bhugol_badge.png} assets/
cp media-engine/bhugol-gta/engine/fonts/mukta800.woff2 assets/muk800.woff2
cp media-engine/outputs/fetch/nodr-map/* media-engine/outputs/fetch/nodr-map7/* fetch/ && rm fetch/o_jnu.json
python3 prep_nodr.py fetch img          # plates + map.json (~30 s)
python3 mkscript.py                      # script.json / script_hi.json (+ TTS job files)
python3 retime.py raw_en3.wav words_en3.txt script.json audio            # voice: outputs/tts/nodr-en3-g38, words: outputs/align/nodr-en3
GLOBAL_SIL=1 python3 retime.py raw_hi3.wav words_hi3_fix.txt script_hi.json audio_hi   # voice: outputs/tts/nodr-hi3-g38 (hand-checked word times)
python3 build.py build && python3 build.py build_hi hi
node seek.cjs $PWD/build 1,20,40 shot   # quick check: errors + /tmp/sk_<t>.jpg
source env.sh; cd build && HF_CAPTURE_PARALLEL_STREAM=true hyperframes render --fps 30 --crf 14 --workers 2 --browser-timeout 120 --output ../silent_en.mp4
node evs.cjs $PWD/build; python3 mix.py build audio; bash master.sh audio; node shot_ov.cjs
bash finish2.sh silent_en.mp4 audio/master.wav OUT.mp4 <dur>; python3 scan.py OUT.mp4
```
Tools: npm `hyperframes@0.8.181 gsap@3 puppeteer-core@23` in /home/claude/work; pip `shapely pyshp opencv-python-headless soundfile praat-parselmouth`.

## Lessons
- Voice: Gemini 3.8 Sadaltager came out ~35 Hz lower on 18 Dec than on 16 Dec (same job: 206 -> 171 Hz). A "game-show host"
  line pushed it deeper still (139 Hz). Measure median F0 with parselmouth before rendering; accepted takes were 190-210 Hz.
- GitHub fetch: pending runs in one concurrency group cancel each other; merge jobs instead of pushing several at once.
  Overpass was flaky; OSRM (router.project-osrm.org) and routing.openstreetmap.de (foot) worked for roads and trails.

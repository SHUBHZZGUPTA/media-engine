# cap2: "5 MORE capitals everyone gets wrong" (BHUGOL Short, EN + HI, 24 Dec 2026)

Countdown #2 of H10, on the nodr canvas zoom engine (`../nodr/`). Turkey (Ankara), New Zealand (Wellington),
Kazakhstan (Astana), Sri Lanka (Sri Jayawardenepura Kotte), Myanmar (Naypyidaw).

## Rebuild
Work folder `/home/claude/cap2` (paths in the helpers point there). Tools: npm `hyperframes@0.8.181 gsap@3 puppeteer-core@23`
in `/home/claude/work`; pip `shapely pyshp opencv-python-headless soundfile praat-parselmouth`. Fonts and badge: copy `../nodr/assets/`.

1. Data: `outputs/fetch/cap2-map` + `cap2-map2` (full-height world) + `cap2-map3` (Colombo-Kotte plate) into `fetch/`, then
   `python3 -I prep_cap2.py fetch img` (writes `img/` plates and `map.json`).
2. Voice: `outputs/tts/cap2-en3-g38/narration_en.wav` -> `narr_en3.wav`, `outputs/tts/cap2-hi2-g38/narration_hi.wav` -> `narr_hi2.wav`.
   Words: `outputs/align/cap2-en3/words.txt` -> `words_en3.txt`; Hindi uses the hand map `words_hi_fix.txt`
   (made by `mkwords_hi.py` from `outputs/align/cap2-hi/words.txt` saved as `words_hi_raw.txt`).
3. `python3 retime.py narr_en3.wav words_en3.txt script.json audio` and
   `SIL_CAP=.2 GLOBAL_SIL=1 python3 retime.py narr_hi2.wav words_hi_fix.txt script_hi.json audio_hi`
4. `python3 build.py /home/claude/cap2/build` (and `build_hi hi`), `node evs.cjs <abs build>`, `python3 mix.py <build> <audio>`,
   `bash master.sh <audio>`, render in the build folder with `source ../env.sh; HF_CAPTURE_PARALLEL_STREAM=true hyperframes render
   --fps 30 --crf 14 --workers 2 --browser-timeout 120 --output ../silent.mp4`, then `node shot_ov.cjs` and
   `bash finish2.sh silent.mp4 audio/master.wav OUT.mp4 <dur>`, `python3 scan.py OUT.mp4`.

## Lessons from this one
- Gemini 3.8 TTS: the direction (speech_metadata.style) must stay under ~1,850 characters; 1,864+ came back
  `400 invalid argument`. Keep it under 1,800.
- Gemini 3.8 TTS: a dummy second speaker (`"Chars": "Puck"`) puts the job in multi-speaker mode, which came out much deeper
  (EN 145 Hz, HI 126 Hz). Single speaker `{"Narrator": "Sadaltager"}` gave EN 159 Hz and HI 156 Hz with the same direction.
- The world plate must not end inside a wide camera move: `camApply` clamps x to the world, and `build.py` clamps keys.
- GSAP `seek()` suppresses onUpdate, so count-ups use a setter proxy (`COUNT`), not `MO.countUp`, so seek tests show them.
- A rank badge must leave before the next card lands (HI lines are shorter, so check both languages).
- Encode: the sandbox ffmpeg swaps `-preset slow -crf 19` for veryfast crf16 (about 108 MB); `finish2.sh` now uses
  `-b:v 12M -maxrate 15M -bufsize 24M` (about 75 MB, under the 100 MB upload limit).
- Imagery: NASA GIBS Blue Marble; Sentinel-2 cloudless by EOX (layer `s2cloudless`, Copernicus Sentinel data 2016 & 2017,
  CC BY 4.0); Natural Earth borders. The 20-lane road was traced by hand on the Sentinel-2 plate (Nominatim had no geometry).

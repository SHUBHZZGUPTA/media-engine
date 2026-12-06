# Example: "What Country Is This?" 3D globe quiz Short (7 Dec 2026), code-drawn, no AI images

Remake of the @guessyourflag reel format (8 countries: Brazil, France, Norway, South Africa, Portugal, Japan, Argentina, Chile) in
BHUGOL design language: one continuous WebGL globe camera (no cuts), each country lights up gold with a white edge and a lifted shadow,
silent 3-2-1 ring in the caption slot, then its flag wipes out from the centre and the name slams; one fact visual per country
(count-up cards, red circle on Lesotho, Aconcagua pin, Chile length arrow). Thar typography (kicker rule + Inter + Fraunces title,
BSD captions with yellow keywords), progress dots, seamless loop: the camera glides back to the exact frame-0 pose and the dots + flags
reset on "Try again, because..." -> "It's only the shape". Upbeat Gemini 3.8 Sadaltager EN + HI (Hindi captions).
- `mkscript.py` script (hook / cue / answer / loop line kinds) + both TTS jobs. `prep.py <fetch> <art> [ISO,..]`: graded GIBS global
  8192x4096 with Natural Earth borders, per-country sharp patch, fx texture (R coverage, G edge, B distance for the flag wipe), flag PNG.
  geoBoundaries borders; Falklands and the disputed Kurils/Senkakus/Liancourt left out. `cam.py`: framing per country (free box below the title).
- `place.py raw words script out`: cuts the take into lines and lays them on the quiz timeline (glide -> cue -> 3-2-1 -> answer);
  `FUZZY=1` for Hindi (Whisper writes Latin words in Devanagari: consonant-skeleton DP alignment; trailing words Whisper drops are spread to the end of speech).
- `build.py timing_dir out lang`, `template.html`, `mix.py build audio` (synth bed sized to whole bars of DUR so it wraps, ducking on the wrapped voice,
  whoosh per glide, riser into each reveal + impact + sparkle; no tick/click/pop).
- Patches overlap (BRA/ARG/CHL): imagery for all patches is drawn first, then every overlay with alpha only where active, otherwise a later
  patch's imagery hides an earlier country's fill.
- Render: Kaggle T4 `gpu/hf3d_render.py` (`gpu/quiz8/`, page dirs hf_en / hf_hi). No teal-orange grade on maps (Shubham, 15 Nov).

# Histora Originals: 3D Shorts production runbook (v3, from 2026-11-24)

Channel: Histora Originals (@HistoraOriginals), English, global audience. Vertical 1080x1920 3D cartoon history Shorts, 25-35 s.
Owner: Cüneyt. He uploads to YouTube himself. You deliver finished MP4s + Shorts thumbnails + text packages.

## The goal: retention
Viewers decide in the first 1-2 seconds. Every video must obey:
1. **Hook in the first 3 s.** Rotate between these formulas (each nightly slot uses its own formula, see the prompt):
   - **Cold open:** start inside the most striking moment, then explain. Example: "These warships are climbing a hill. On purpose."
   - **Myth-buster:** "Everything you know about X is wrong", or a direct contradiction of a famous belief.
   - **Number shock:** "Five ships set out to sail around the world. Only one came back."
   - **POV:** "POV: you're the last soldier still fighting a war that ended 29 years ago."
   - **Curiosity gap:** one sharp question, with the answer only at the end.
2. **Frame 0 already moves.** The camera is already travelling and the subject is visible. A big on-screen hook text (OVERLAYS) is up from t=0. The first word is spoken within 0.3 s.
3. **Something changes every 1.5-2 s:** a cut, a camera move, a pop text, a counter or a character expression.
4. **Length 25-35 s (70-85 words).** Short sentences. No intro and no outro. End on a punchline that loops back to the hook.
5. **Facts true and checked** (web search, 1-3 reputable sources). For disputed numbers use "about" or a range. Flag legends as legends.
6. **Respect:** Atatürk, national founders and religious figures only in a respectful tone, never mocking (Turkish law 5816). No humour built on atrocities, sexual violence or the suffering of victims.
7. Read the Drive doc **"ÜRETİM ÖNERİLERİ (güncel)"** (written by the analysis task) before writing. Its advice overrides these defaults.

## Pipeline (one video = one story folder)
```
web/stories/<key>/script.txt   voiceover text (exactly what is spoken)
web/stories/<key>/voice.mp3    ElevenLabs voice (Jay Wayne, voice_id 8Ln42OXYupYsag45MAUy, model eleven_v4, generations_count 1)
web/stories/<key>/words.json   python3 tools/align.py web/stories/<key>/script.txt web/stories/<key>/voice.mp3 web/stories/<key>/words.json
web/stories/<key>/world.js     export async function build(K) -> { update(W, f, camera) }  (3D set, built with kit.js)
web/stories/<key>/story.js     SHOTS, camAt, dofAt, lightFor, worldAt, actorsAt, fxAt, OVERLAYS, TOTAL (frames)
web/stories/<key>/cuts.json    {"dur": <voice s>, "cuts": [shot start seconds], "pops": [overlay start seconds]}
```
Use `web/stories/mehmed/` as the worked example. Copy it and rewrite it for the new story.

### Voice (ElevenLabs connector)
1. `creative_generate_speech`: prompt = script text, model_id `eleven_v4`, voice_id `8Ln42OXYupYsag45MAUy`, generations_count 1. Never retry a call: each call charges.
2. Wait about 20 s, then `creative_get_generations` (flow_id + generation_id) to get `full_res_url`.
3. `curl -s -o web/stories/<key>/voice.mp3 "<url>"`. The host elevenlabsusercontent.com is allowed.

### Building the world (kit.js, `const L = mk(K)`)
- Terrain: ground, hill, hillsRing, mountains, rock, cliff.
- Vegetation: cypress, pine, roundTree, palm, bush, forest.
- Buildings: house, wall, tower, domeHall, tent.
- Props: barrel, crate, log, cannon, chain, flag + waveFlag, flagTex.
- Ships: carrack, galley, longship, sailTex (cross / stripes / crescent / torn), bobShip.
- Water: `K.water(w, d, x, y, z, {scale, flow})`. Raw three.js is available as `K.THREE`, with materials `K.M` and `K.toon({color})`.
- Each topic gets its OWN world built for that story: the place, the era and the key objects of the story must be recognizable. Add new kit pieces when you need them. Keep them low-poly and toon-shaded.
- Scale: a person card is 2.25 m tall. Cards always face the camera.

### Characters
- `C(key, {expr, seed, blink, look, wave}, [x, y, z], {s, flip, roll, tint})` from cast.js.
- Keys: napoleon, viking, mehmed, sailor, elcano, onoda, brit, frsoldier, ottoman, byz, bookseller, traveler, scientist, norse.
- For a new famous person, add an entry to CHARS in scenes2d.js: an outfit (jacket, pants, boots, hat, skin, moustache) plus hat() and over() drawing functions for the recognizable cues.
- Expressions: neutral, smile, grin, laugh, stern, shock, nervous, pained, relief.
- Use blinkAt(f, seed) for blinking. Tint the cards for the light: golden `#ffe2c8`, night `#8fa0d8`.

### Story timing
- Frames are at 30 fps. Shot boundaries come from the speech segments in words.json (`seg`). Aim for 6-10 shots per video.
- Use `camFromKeys` keys for every shot. Every shot must move (dolly, push-in, pan or a crane up/down). Use kicks for impacts.
- Lights: day, golden, night, storm (cast.js LIGHTS).
- `OVERLAYS` are screen texts:
  - `big {t0, t1, t, sub, x, y, size, c}`
  - `counter {t0, t1, from, to, d, pre, suf, sub}`
  - `flash {t0, d, a}`
- Keep overlays at y ≈ 0.13 (top). Captions are drawn automatically at y = 1330 px from words.json.
- `TOTAL` = ceil((voice duration + 0.5) × 30).

### Render, check, finish
```
node tools/render.mjs <key> work/qa_<key> 0,<f1>,<f2>,...      # ~1.7 s/frame: test 8-12 key frames first
python3 -c "contact sheet of work/qa_<key>/*.jpg"  -> LOOK at it. Fix empty frames, camera inside walls, hidden subjects, unreadable text.
node tools/render.mjs <key> work/fr_<key> 0-<TOTAL-1>           # full render (~25-35 min); RESUME=1 continues an interrupted run
python3 tools/audio.py <key>                                     # music + whooshes at cuts + pops
./tools/finish.sh <key> "<Title>"                                # mix, -14 LUFS, encode -> out/<key>.mp4
NOCAP=1 node tools/render.mjs <key> work/thumb_<key> <best frame>
python3 tools/thumb.py work/thumb_<key>/f<NNNN>.jpg out/<key>_thumb_shorts_1080x1920.jpg '{"badge":"…","l1":"…","l2":"…","gold":"…","punch":"…"}'
```
Before delivering, check `out/<key>.mp4` with ffprobe (duration ≈ voice + 0.5 s, 1080x1920) and look at 6 frames from it.

## Text package (per video)
Hook, script, title (≤ 55 chars, matching the thumbnail), description and tags, as in the pilot doc "PAKETLER 2026-11-20 (pilot)" on Drive.
- **Description:** first person and human. It includes "Why I picked this one:" and "Sources I checked:" with real URLs you opened, then the comment question and the subscribe link https://www.youtube.com/@HistoraOriginals?sub_confirmation=1. Never use AI phrasing ("delve", "this recount explores", "fascinating look").
- **Tags:** comma-separated, under 450 characters, always ending with "history shorts, animated history, cartoon history, histora originals".

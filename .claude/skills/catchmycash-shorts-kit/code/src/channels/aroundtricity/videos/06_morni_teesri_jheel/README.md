# Morni Hills ki teesri jheel (`aroundtricity/06_morni_teesri_jheel`)

A Hinglish Reel about Sherla Taal, the third lake of the Morni Hills: the owner's 56 s story (1,680 frames) + a 5 s follow card (1,830 frames).
`KIND` = `edit`: this folder has its own Remotion root. What was rendered and checked: `REPORT.md`. How it was made: `HANDOFF.md` B28.

| File | What |
|---|---|
| `edit.ts` | The cuts (`SEGS`) and the beats (`BEAT`): every frame number of the reel, next to the kit's own `Timeline.csv` |
| `Reel.tsx`, `art.tsx` | The scenes; the drawn parts (title, slots, tags, captions, follow card) |
| `Root.tsx` | Compositions `Video` / `Preview` (captions burned in), `VideoClean` / `PreviewClean` (without captions) |
| `check.ts` | The gates: `VIDEO=aroundtricity/06_morni_teesri_jheel npm run gates` (camera files, cuts, words against pictures, the lake's name, captions, attribution, sounds, footage, model frames) |
| `captions.json`, `captions.srt` | Captions from the final take (made by `audio/place_voice.py`) |
| `audio/` | Voice takes, `place_voice.py` (each line at its time in the brief), `score_v1.py` (music from the channel's own two scores + santoor notes), `sounds_v1.py` (rain, digger, mud, corer: made in code), `cues_v1.py` → the two cue lists, `master_v1.py` → the final mixes and the voice / music / effects stems |
| `blender/` | `build_sherla.py` builds the five scenes (rain, 2023, layers, corer, core), `render.py` renders frames, `kit.py` + `lib.py` are the parts |
| `contours.json`, `shore.json`, `model_anchors.json` | Real 10 m height lines, the lake's outline, pixel positions of the model for the drawn lines |
| `ges/` | The Earth Studio projects (**frozen: rendered**), the camera of the rendered frames (`track_*.json`), keyframe sheet, manifest |
| `facts.md`, `places.ts`, `shots.ts` | The location report, coordinates, the camera plan |
| `REPORT.md` | v1: the files, every check, what is real and what is an illustration, open points |
| `POST_CAPTION.md` | Two captions with every credit: one must go into every post |
| `story/` | The owner's kit texts |

## Build it again
The footage, the kit's pictures and the model frames are not in the repository (`shorts/public/ges/sherla_v1/`, gitignored: 4 map folders, `visuals/`, `model_v1/`).

```bash
python3 audio/place_voice.py          # voice.wav, words.json, captions
python3 audio/score_v1.py             # needs numpy + scipy
python3 audio/sounds_v1.py            # needs numpy + scipy
python3 audio/cues_v1.py
python3 audio/master_v1.py out_folder      # stems + the two final mixes (-14 LUFS)
```

Blender 5.2 with a GPU, in `blender/` (807 frames, 5–17 s each on an RTX 4060 Ti, 2 h 35 min in all; the scene frame is the reel frame):

```bash
blender -b --python build_sherla.py
```
```bash
blender -b --python render.py -- sherla.blend final 1080 96 a645-824,b865-1080,c1070-1160,d1177-1306,e1347-1536
```

```bash
PUBLIC_DIR=$PWD/public/ges/sherla_v1 MASTER=1 bash scripts/cloud_render.sh aroundtricity/06_morni_teesri_jheel out/sherla_v1_silent.mp4 Video lite 4
```

## Things worth knowing
- The lake's name may not appear before frame 555 (18.5 s): in the voice, the captions or the picture. The gates check it.
- Google Earth frames are drawn 1:1, and nothing covers their logo or "Airbus" (below y 1,700), also not in a transition: the strip stays sharp.
- Rings and lake names on the map use Earth Studio's own camera (`ges/track_*.json`), not a guessed pin.
- The soft lamps of the Blender scenes are hidden from reflections; otherwise a white square shows on the first ripple.
- The follow card starts after the 56 s story, so the story alone can be cut at frame 1,680 without losing a word.

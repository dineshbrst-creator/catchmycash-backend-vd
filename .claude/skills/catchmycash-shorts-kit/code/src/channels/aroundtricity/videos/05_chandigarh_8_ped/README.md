# Chandigarh ke 8 ped (`aroundtricity/05_chandigarh_8_ped`)

An 86 s Hinglish quiz Reel, 1080×1920, 30 fps, 2,580 frames: eight stops in Chandigarh, one tree each. `KIND` = `edit`: `remotion.config.ts`
loads this folder's `Root.tsx`.

| File | What it is |
|---|---|
| `Reel.tsx` | The edit: one component per scene, all times are global frames |
| `edit.ts` | The edit's data: which part of each Earth Studio render is used, what the hanging signs say and when, the eight pins |
| `art.tsx` | The drawn parts: hanging street sign with the 01/08–08/08 counter, planted signs, captions, small labels |
| `check.ts` | The gates: camera files, no gaps in the edit, signs against the voice, captions, sound cues, pins, the 62-foot line, footage and model frames |
| `audio/script_pairs.txt` | The script: time, Roman caption, spoken line |
| `audio/place_voice.py` | Puts every sentence of the take on the 86 s sheet; writes `voice.wav`, `words.json`, `captions.json`, `captions.srt` |
| `audio/cues.json` | The mix (voice, the kit's score, sound effects) for `src/engine/tools/mix.py` |
| `blender/build_trees.py`, `lib.py` | Build the eight 3D scenes (original geometry) in named collections and save `trees.blend` and `model_anchors.json` |
| `blender/render.py` | Renders frame ranges of `trees.blend` with Cycles on CUDA; frames that exist are skipped, so a stopped render continues |
| `ges/` | The Earth Studio projects (frozen) and `track_*.json`, Earth Studio's own camera for every frame |
| `facts.md`, `photo_credits.json`, `POST_CAPTION.md` | Sources, the photos with their final crops, the post caption with all credits |
| `story/` | The owner's script, timing, camera plan, credits and research notes |

Not in the repository: the Earth Studio frames, the kit's photos and the rendered model frames. They live in `shorts/public/ges/trees_v1/`:
`<shot>/footage/<shot>_NNN.jpeg`, `photos/*.jpg` (upright copies, no EXIF) and `model/fNNNN.jpg` (named by the global frame).

## Model frames
| Scene | Frames | | Scene | Frames |
|---|---|---|---|---|
| 01 Sector 16 market, Amaltas | 254–308 | | 05 Sector 35-A, Aam, 62 feet | 1179–1419 |
| 02 Sector 27 market, Pink Cassia | 418–459 | | 06 Chukrasia capsule and seed | 1580–1718 |
| 03 Arjun fruit, five wings | 460–632 | | 07 Pilkhan twig, copper to green | 1809–2003 |
| 04 Sector 29-D, Bargad → Kanthala | 866–1073 | | 08 Sector 9-C, Peepals → Kalibard pond | 2126–2381 |

```bash
blender -b --python blender/build_trees.py                                   # writes trees.blend and model_anchors.json
blender -b --python blender/render.py -- trees.blend model 1080 96 254-308,418-632,866-1073,1179-1419,1580-1718,1809-2003,2126-2381
```

## Render the reel (run in `shorts/`)
```bash
export PUBLIC_DIR=public/ges/trees_v1
VIDEO=aroundtricity/05_chandigarh_8_ped npm run gates                        # hard=0, and no "draft size" warning for the final
bash scripts/cloud_render.sh aroundtricity/05_chandigarh_8_ped out/trees8_silent.mp4 Video lite 4
bash scripts/cloud_render.sh aroundtricity/05_chandigarh_8_ped out/trees8_clean_silent.mp4 VideoClean lite 4
python3 src/engine/tools/mix.py src/channels/aroundtricity/videos/05_chandigarh_8_ped/audio/cues.json out/trees8_mix.wav --mux out/trees8_silent.mp4 out/trees8.mp4
```

## Use your own voice
Save the recording in `audio/`, make its word times (`src/engine/tools/hinglish.py`), change `SRC` at the top of `audio/place_voice.py` and run it. The
gates then show every name sign that is away from its spoken word (`NAMES` in `edit.ts`).

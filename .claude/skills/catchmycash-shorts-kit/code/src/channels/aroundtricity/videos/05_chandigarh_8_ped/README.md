# Chandigarh ke 8 ped (`aroundtricity/05_chandigarh_8_ped`)

**v3** (`VERSION`): v2 ("Kya aapko pata hai?", then one sector after another with a new fact each) plus the follow card at the end, and no credit text on the
picture. Kept: v2 in `superseded/v2/` and commit `79f3967`; v1, the quiz, in `superseded/v1/` and commit `84df25b`. **Every post needs one of the two captions in
`POST_CAPTION.md`**: the photo, imagery and map credits are only there.

A 90 s Hinglish Reel, 1080×1920, 30 fps, 2,700 frames: eight stops in Chandigarh, one tree each. `KIND` = `edit`: `remotion.config.ts`
loads this folder's `Root.tsx`.

| File | What it is |
|---|---|
| `Reel.tsx` | The edit: one component per scene, all times are global frames |
| `edit.ts` | The edit's data: one table of shots (`SEGS`), for each Blender scene which of its frames is shown when (`keys`), the hanging signs, the fact plates, the eight pins |
| `art.tsx` | The drawn parts: hanging street sign with the 01/08–08/08 counter, planted signs, captions, small labels |
| `check.ts` | The gates: camera files, no gaps in the edit, signs against the voice, captions, sound cues, pins, the 62-foot line, footage and model frames |
| `audio/script_pairs_v2.txt` | The script: Roman caption, spoken line |
| `audio/place_voice_v2.py` | Sets the silences between the sentences of the take; writes `voice_v2.wav`, `words_v2.json`, `captions_v2.json`, `captions_v2.srt` |
| `audio/place_voice_v3.py` | v2's voice unchanged, plus the follow line; writes `voice_v3.wav`, `words_v3.json`, `captions_v3.json`, `captions_v3.srt` |
| `audio/score_v3.py`, `.sh` | v2's bed made 90 s long with its own loop |
| `audio/score_v2.py`, `.sh` | The kit's score without the transition sounds of v1's cuts, quiet before the pond answer |
| `audio/cues_v3.json` (from `cues_v3.py`) | The mix (voice, the kit's score, sound effects) for `src/engine/tools/mix.py` |
| `blender/build_trees.py`, `lib.py` | Build the eight 3D scenes (original geometry) in named collections and save `trees.blend` and `model_anchors.json` |
| `blender/times.ts` | Writes `model_times.json` (frame of the reel → frame of the Blender scene) from `edit.ts`. Run it after every change to `SEGS` |
| `blender/render.py` | Renders frames of `trees.blend` with Cycles on CUDA; frames that exist are skipped, so a stopped render continues |
| `blender/soften.py` | After the full render: the park's path and the pond's water fade over 7 and 6 frames instead of switching in one |
| `ges/` | The Earth Studio projects (frozen) and `track_*.json`, Earth Studio's own camera for every frame |
| `facts.md`, `photo_credits.json`, `POST_CAPTION.md` | Sources, the photos with their final crops, the two post captions with all credits |
| `REPORT.md` | What was rendered, the checks on the finished files, what is an illustration, known limits |
| `story/` | The owner's script, timing, camera plan, credits and research notes |

Not in the repository: the Earth Studio frames, the kit's photos and the rendered model frames. They live in `shorts/public/ges/trees_v1/`:
`<shot>/footage/<shot>_NNN.jpeg`, `photos/*.jpg` (upright copies, no EXIF) and `model_v2/fNNNN.jpg` (named by the reel's frame).

## Model frames
The scenes' own frames (v1's timing). v2 and v3 play 1,286 frames of them through `model_times.json`.

| Scene | Frames | | Scene | Frames |
|---|---|---|---|---|
| 01 Sector 16 market, Amaltas | 254–308 | | 05 Sector 35-A, Aam, 62 feet | 1179–1419 |
| 02 Sector 27 market, Pink Cassia | 418–459 | | 06 Chukrasia capsule and seed | 1580–1718 |
| 03 Arjun fruit, five wings | 460–632 | | 07 Pilkhan twig, copper to green | 1809–2003 |
| 04 Sector 29-D, Bargad → Kanthala | 866–1073 | | 08 Sector 9-C, Peepals → Kalibard pond | 2126–2381 |

```bash
blender -b --python blender/build_trees.py                                   # writes trees.blend and model_anchors.json
blender -b --python blender/render.py -- trees.blend model_v2 1080 96 times:model_times.json   # add :108-187 for a part
python3 blender/soften.py <folder of the PNGs> public/ges/trees_v1/model_v2                 # after the PNGs are saved there as fNNNN.jpg
```

## Render the reel (run in `shorts/`)
```bash
export PUBLIC_DIR=public/ges/trees_v1
VIDEO=aroundtricity/05_chandigarh_8_ped npm run gates                        # hard=0, and no "draft size" warning for the final
export MASTER=1                                                              # yuv420p, BT.709, crf 11: encode the delivery from it
bash scripts/cloud_render.sh aroundtricity/05_chandigarh_8_ped out/trees8_silent.mp4 Video lite 4
bash scripts/cloud_render.sh aroundtricity/05_chandigarh_8_ped out/trees8_clean_silent.mp4 VideoClean lite 4
python3 src/engine/tools/mix.py src/channels/aroundtricity/videos/05_chandigarh_8_ped/audio/cues_v3.json out/trees8_mix.wav --mux out/trees8_silent.mp4 out/trees8.mp4
```

## Use your own voice
Save the recording in `audio/`, make its word times (`src/engine/tools/hinglish.py`), change `TAKE` at the top of `audio/place_voice_v2.py` and run it. The
gates then show every name sign that is away from its spoken word (`NAMES` in `edit.ts`).

# Chandigarh ka flower colour code: editable project

45 s, 1080×1920, 30 fps, 1,350 frames. `KIND` = `edit`: `remotion.config.ts` loads this folder's `Root.tsx`.

| File | What it is |
|---|---|
| `Reel.tsx` | The edit. One component per scene, all times are global frames |
| `art.tsx` | The sign plate, the two hand-drawn flower symbols, the paper badge, colours |
| `script_pairs.txt`, `script.txt` | The approved script: Roman caption line + spoken line |
| `audio/place_voice.py` | Cuts the voice take at its pauses and puts every sentence on the 45 s timeline. Writes `voice.wav`, `words.json`, `captions.json`, `captions.srt` |
| `audio/cues.json` | The mix: voice, music, sound effects (`src/engine/tools/mix.py`) |
| `blender/build_street.py` | Builds the miniature market street and its cameras (original geometry) and saves `street.blend` |
| `blender/render.py` | Renders one camera range of `street.blend` to PNG frames |
| `model_anchors.json` | Where trees and roads sit on screen in every model frame (written by `build_street.py`) |
| `ges/` | The four Earth Studio projects, their keyframes, and `track_*.json` (Earth Studio's own camera for every frame) |
| `photos/` | The three original photographs, unchanged (CC BY 2.0, see `POST_CAPTION.md`) |
| `facts.md`, `POST_CAPTION.md`, `REPORT.md` | Sources, the caption with all credits, the render report |

Not in the repository (too large): the Earth Studio frames and the rendered model frames. They live in `shorts/public/ges/flower_v1/`:
`01_Sector16/footage/…jpeg`, `02_Sector27/…`, `03_DividingRoad/…`, `04_Chandigarh/…` and `model/{A,B16,B27,C16,C27}/fNNNN.jpg`.

## Render again (run in `shorts/`)
```bash
export PUBLIC_DIR=public/ges/flower_v1
bash scripts/cloud_render.sh aroundtricity/04_flower_colour_code out/flower_silent.mp4 Video lite 4
bash scripts/cloud_render.sh aroundtricity/04_flower_colour_code out/flower_clean_silent.mp4 VideoClean lite 4
python3 src/engine/tools/mix.py src/channels/aroundtricity/videos/04_flower_colour_code/audio/cues.json out/flower_mix.wav --mux out/flower_silent.mp4 out/flower.mp4
```
`Preview` and `PreviewClean` are the same at 540×960.

## Use your own voice
Save the recording as `audio/my_voice.mp3`, make its word times (`src/engine/tools/hinglish.py`), then change `TAKE`, `WORDS` and the cut table `SEG`
at the top of `audio/place_voice.py` and run it. Captions, SRT and voice track follow. Four picture cuts are tied to words: "solah" (frame 164),
"gulaabi" (510), "board hata ke" (641–658, keyed in the Blender scene) and "Arjun" (1046).

## Render the model on a GPU
```bash
blender -b --python blender/render.py -- street.blend "CAM A" 270 389 1 1080 1920 64 model_png/A GPU
```
Ranges: `CAM A` 270–389 (1080×1920) · `CAM B16`, `CAM B27` 600–840 and `CAM C16`, `CAM C27` 1110–1169 (1080×720). Save as JPEG or change the file
ending in `Reel.tsx` (`Model`).

# Sukhna Lake, 190 baandh?

62 s Hinglish Reel for @aroundtricity (1080 × 1920, 30 fps, 1,860 frames): "Chandigarh waalo, Sukhna Lake ko bachaane ke liye 190 baandh? Par itne saare baandh hain kahaan?"
The owner's kit is in `story/` (texts only; its photos, illustrations, films and 3D models are not in this public repository) and `ges/kit/` (its four camera projects, never changed).

| | |
|---|---|
| **Now** | Stage 2 (`story/02_CLAUDE_AFTER_RENDER.txt`): the owner's four map renders are in the edit; voice, 3D scenes, icons, sound and a music proposal are done as a **draft v3** with half-size 3D frames; since then the 3D lake is 35 % less deep (`DEEP` in `blender/build_lake_v2.py` and `build_trap.py`) (v3: mud-wave opening, real-looking lake, the lake's catchment with 190 marks; v2: 3D pins on 13 real dams, four with published names; v1 had water drops) |
| **Next** | the full-size 3D render is done; 14 lake frames (584–597) once more (`RISE` in `blender/build_lake_v2.py`), then finals, report, package |

**Different from the kit, on purpose:** the first five seconds are a 3D opening (a wave of mud, stopped by a dam that is the number 190), not the sunrise photo, and map E1 is cut in later (142 instead of 60); half of the kit's last forest map (E3) is a 3D view of the same land; the lake and the small dam are new 3D scenes with the kit's numbers and labels; a 5 s follow card follows the 62 s story.

- `edit.ts`: every beat. `art.tsx`, `Reel.tsx`, `Root.tsx`: the pictures. `blender/`: the 3D scenes. `audio/`: voice, sounds, music proposal, mix. `POST_CAPTION.md`: caption with credits, goes into every post.
- `ges/README.md`: the owner's steps. `ges/SHOT_MANIFEST.md`, `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: the numbers. `facts.md`: places and claims.
- `shots.ts`: the views and the correction. `places.ts`: lake outline, study points, water places, dam walls (`DAMS`), the lake's catchment (`CATCHMENT`). `check.ts`: the gates.

```bash
export VIDEO=aroundtricity/09_sukhna_190 PUBLIC_DIR=public/ges/sukhna_v1   # the footage (gitignored)
npm run gates                                                              # hard=0; one warning until the full-size 3D frames are in model_v1/
REMOTION_MODEL=draft3 REMOTION_STEP=2 bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 Preview     # the draft: half-size 3D frames, every second one
python3 src/channels/aroundtricity/videos/09_sukhna_190/audio/master_v1.py <out folder>             # the four mixes (with and without music, 67 s and 62 s)
```

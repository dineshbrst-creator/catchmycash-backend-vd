# Sukhna Lake, 190 baandh?

62 s Hinglish Reel for @aroundtricity (1080 × 1920, 30 fps, 1,860 frames): "Chandigarh waalo, Sukhna Lake ko bachaane ke liye 190 baandh? Par itne saare baandh hain kahaan?"
The owner's kit is in `story/` (texts only; its photos, illustrations, films and 3D models are not in this public repository) and `ges/kit/` (its four camera projects, never changed).

| | |
|---|---|
| **Now** | **v3**: the voice repaired at 34–39 s ("… baith jaata hai," runs through; the cut lies at the breath), clean 67 s file delivered. **v2 is kept**: a clearer opening, `blender/build_hook_v3.py` (flood of mud, SUKHNA, 190, BAANDH?); all else as in v1. **v1 is kept**: the owner's four map renders, Rudra's voice, 3D scenes at full size (the lake 35 % less deep than in the drafts, `DEEP` in `blender/build_lake_v2.py` and `build_trap.py`), pins on 13 real dams, the catchment, sound, a music proposal. Drafts v1 to v3 are kept |
| **Next** | nothing open: music approved (C3.46), `sukhna_190_v3_clean.mp4` is the final file; captioned and 62 s versions with v3's voice only if the owner wants them |

**Different from the kit, on purpose:** the first five seconds are a 3D opening (a wave of mud, stopped by a dam that is the number 190), not the sunrise photo, and map E1 is cut in later (142 instead of 60); half of the kit's last forest map (E3) is a 3D view of the same land; the lake and the small dam are new 3D scenes with the kit's numbers and labels; a 5 s follow card follows the 62 s story.

- `edit.ts`: every beat. `art.tsx`, `Reel.tsx`, `Root.tsx`: the pictures. `blender/`: the 3D scenes. `audio/`: voice, sounds, music proposal, mix. `POST_CAPTION.md`: caption with credits, goes into every post.
- `ges/README.md`: the owner's steps. `ges/SHOT_MANIFEST.md`, `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: the numbers. `facts.md`: places and claims.
- `shots.ts`: the views and the correction. `places.ts`: lake outline, study points, water places, dam walls (`DAMS`), the lake's catchment (`CATCHMENT`). `check.ts`: the gates.

```bash
export VIDEO=aroundtricity/09_sukhna_190 PUBLIC_DIR=public/ges/sukhna_v1   # the footage (gitignored)
npm run gates                                                              # hard=0, warnings=0 when the full-size 3D frames are in model_v2/
REMOTION_MODEL=draft3 REMOTION_STEP=2 bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 Preview     # the draft: half-size 3D frames, every second one
python3 src/channels/aroundtricity/videos/09_sukhna_190/audio/master_v1.py <out folder>             # the four mixes (with and without music, 67 s and 62 s)
```

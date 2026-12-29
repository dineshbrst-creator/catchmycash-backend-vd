# Sukhna Lake, 190 baandh?

62 s Hinglish Reel for @aroundtricity (1080 × 1920, 30 fps, 1,860 frames): "Chandigarh waalo, Sukhna Lake ko bachaane ke liye 190 baandh? Par itne saare baandh hain kahaan?"
The owner's kit is in `story/` (texts only; its photos, illustrations, films and 3D models are not in this public repository) and `ges/kit/` (its four camera projects, never changed).

| | |
|---|---|
| **Now** | Stage 1 of the kit (`story/01_CLAUDE_BEFORE_RENDER.txt`): the four supplied projects are checked, one fault found and corrected in copies (`ges/*_v2.esp`). E1 opens fine in the owner's Earth Studio (29 December 2026), so the `_v2` files are frozen; they wait for the owner's four renders |
| **Next** | Stage 2 (`story/02_CLAUDE_AFTER_RENDER.txt`): voice, edit, sound, when `E1.zip` to `E4.zip` arrive |

- `ges/README.md`: the owner's steps. `ges/SHOT_MANIFEST.md`, `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: the numbers. `facts.md`: places and claims.
- `shots.ts`: the views and the correction. `places.ts`: lake outline, study points, water next to them. `check.ts`: the gates.

```bash
npx tsx src/channels/aroundtricity/videos/09_sukhna_190/ges/make_v2.ts     # kit files -> corrected copies (never over a changed file)
VIDEO=aroundtricity/09_sukhna_190 npm run gates                            # hard=0 warnings=0 (4 projects, 750 frames); VERBOSE=1 prints every measurement
```

# Rose Garden se Mohali ke PCA Stadium tak?

50 s Hinglish Reel for @aroundtricity (1080 × 1920, 30 fps, 1,500 frames): "Chandigarh ke Rose Garden ki baarish… Mohali ke PCA Stadium ke paas? Kaise?" One drop's possible path down the N-Choe, past the stadium, to the Ghaggar.
The owner's kit is in `story/` (texts only; its illustration, films, 3D models, photos and viewer statistics are not in this public repository) and `ges/kit/` (its five camera projects, never changed).

| | |
|---|---|
| **Now** | Stage 1 of the kit (`story/01_BEFORE_EARTH.txt`): the five supplied projects are checked. Four are used as they are; E01 has a corrected copy (`ges/E01_Rose_Garden_v2.esp`: the whole garden stays in view). They wait for the owner's import test and renders |
| **Next** | Stage 2 (`story/02_AFTER_EARTH.txt`): voice, edit, sound, when the five ZIPs arrive |

- `ges/README.md`: the owner's render checklist. `ges/SHOT_MANIFEST.md`: change notes and numbers. `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: every camera value. `facts.md`: places, claims, wording.
- `shots.ts`: the views. `places.ts`: outlines and points (OpenStreetMap). `check.ts`: the gates.

```bash
npx tsx src/channels/aroundtricity/videos/10_rose_to_pca/ges/make_v2.ts     # E01: kit file -> corrected copy (never over a changed file)
VIDEO=aroundtricity/10_rose_to_pca npm run gates                            # hard=0 warnings=0 (5 projects, 750 frames); VERBOSE=1 prints every measurement
```

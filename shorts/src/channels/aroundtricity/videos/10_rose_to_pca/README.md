# Rose Garden se Mohali ke PCA Stadium tak?

50 s Hinglish Reel for @aroundtricity (1080 × 1920, 30 fps, 1,500 frames): "Chandigarh ke Rose Garden ki baarish… Mohali ke PCA Stadium ke paas? Kaise?" One drop's possible path down the N-Choe, past the stadium, to the Ghaggar.
The owner's kit is in `story/` (texts only; its illustration, films, 3D models, photos and viewer statistics are not in this public repository) and `ges/kit/` (its five camera projects, never changed).

| | |
|---|---|
| **Now** | **v1** is rendered: 55 s with the follow card, exact 50 s, both clean, all four also without music, cover, project ZIP (`REPORT.md`) |
| **Next** | the owner's verdict, and yes or no to the music |

**Different from the kit, on purpose** (the owner asked for a stunning hook and a hint that is open to the end): the first 7.8 s are one 3D shot with new words (a drop falls from a rose, "Ruko!", the stadium lights up inside it, then only a "?" is left); so the N-Choe is named at 11.4 s instead of 7.5 s. The "?" is answered at 38 s, at the Ghaggar. All other lines are the kit's. The kit's illustration, films and 3D models are not used: four new 3D scenes. A 5 s follow card follows the 50 s story; the 50 s version has none.

- `edit.ts`: every beat. `art.tsx`, `Reel.tsx`, `Root.tsx`: the pictures. `blender/`: the 3D scenes. `audio/`: voice, sounds, music proposal, mix. `POST_CAPTION.md`: caption with credits, goes into every post.
- `ges/README.md`: the owner's render checklist. `ges/SHOT_MANIFEST.md`: change notes and numbers. `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: every camera value. `facts.md`: places, claims, wording.
- `shots.ts`: the views. `places.ts`: outlines and points (OpenStreetMap). `check.ts`: the gates.

```bash
npx tsx src/channels/aroundtricity/videos/10_rose_to_pca/ges/make_v2.ts     # E01: kit file -> corrected copy (never over a changed file)
VIDEO=aroundtricity/10_rose_to_pca npm run gates                            # hard=0 warnings=0 (5 projects, 750 frames); VERBOSE=1 prints every measurement
```

```bash
export VIDEO=aroundtricity/10_rose_to_pca PUBLIC_DIR=public/ges/rosepca_v1   # the footage (gitignored)
REMOTION_MODEL=model_v1 npm run gates                                         # hard=0
REMOTION_MODEL=draft_v1 bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 Preview     # the draft: half-size 3D frames
MASTER=1 bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 Video     # the final (model_v1); VideoClean = no captions, Video50 / Video50Clean = 50 s, Cover = the cover still
python3 src/channels/aroundtricity/videos/10_rose_to_pca/audio/master_v1.py <out folder>        # the four mixes (with and without music, 55 s and 50 s)
```

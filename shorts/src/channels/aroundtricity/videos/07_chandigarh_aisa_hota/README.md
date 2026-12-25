# Chandigarh aisa hota? (`aroundtricity/07_chandigarh_aisa_hota`)

A 58 s Hinglish Reel: what Chandigarh would look like if its first plan (1950, curving roads) had been built instead of the grid (1951).
**Status:** v1 rendered and delivered (C3.27), see `REPORT.md`. Waiting for the owner's verdict.

| File | What |
|---|---|
| `PLAN.md` | The production plan: every shot, the 3D scenes, voice, sound, times, what is needed |
| `plan/storyboard.json` | The storyboard PDF: texts, pictures (reel frames), voice timing. Build it with `scripts/plan_pdf.mjs` (below) |
| `ges/README.md` | The owner's steps in Google Earth Studio: test 01, check 02, render, ZIP |
| `ges/SHOT_MANIFEST.md`, `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv` | Lengths, holds, screen positions, every key |
| `ges/*.esp` | The Earth Studio projects (two, 240 frames). **Frozen**: the owner has rendered them |
| `ges/track_*.json`, `ges/tracks.ts` | Earth Studio's own camera of both renders (`scripts/map_track.ts`); the drawn lines follow it |
| `facts.md` | The chosen crossing, the ground height, the checked claims, what must not appear |
| `places.ts`, `shots.ts`, `check.ts` | Coordinates (OpenStreetMap), the camera plan, the gates: `VIDEO=aroundtricity/07_chandigarh_aisa_hota npm run gates` |
| `edit.ts`, `Reel.tsx`, `art.tsx`, `Root.tsx`, `captions.json` | The edit: cuts, labels, headlines, map lines, portrait card, comment bar, follow card |
| `audio/script_pairs.txt`, `audio/speak.py`, `audio/voice_rudra_v1?.mp3` | The owner's words with their spoken form, the call to ElevenLabs, five takes (d is in the film) |
| `audio/place_voice.py` | Take d on the picture's beats → `voice.wav`, `words.json`, `captions.json`, `captions.srt`. (`audio/estimate.py` made guessed times before the voice existed) |
| `audio/sounds_v1.py`, `audio/cues_v1.py` | 23 sounds made in code; every sound by its frame → four cue lists: 63 s / 58 s, with music / `_nomusic` |
| `audio/score_v1.py` | The music (**approved by the owner on 25 December 2026**): a new cut of the channel's own two 92 bpm scores and the reel's motif. `music_v1_plan.json` = the plan for a new piece, not used (the key has no music permission) |
| `audio/master_v1.py` | Stems and masters at −14 LUFS: `python3 audio/master_v1.py <folder>`, then `src/engine/tools/voice_clear.py` |
| `ges/lines.json` | The middle lines of both avenues and 55 real sector outlines (© OpenStreetMap, `ges/make_lines.py`) |
| `blender/` | The 3D scenes (original geometry, built by code), see `blender/README.md` |
| `REPORT.md` | What was rendered, every check on the finished files, what is real and what is an illustration, open points |
| `POST_CAPTION.md` | The caption with all credits. It must go into every post |
| `story/` | The owner's kit texts: both briefs, camera sheet, timeline, voice text, SRT, references, publish notes, the two plan drawings |

The kit's illustrations, photos, preview video and model are in the owner's ZIP, not here.

## Look at the edit

Compositions: `Video` / `Preview` (story + follow card, 1,890 frames), `Video58` / `Preview58` (exactly the kit's 1,740 frames), `VideoClean` / `PreviewClean` (no captions; the labels that say what a picture is stay).
Files the edit reads from `PUBLIC_DIR`: `01_Straight/footage/01_Straight_000.jpeg` …, `02_Grid/footage/02_Grid_000.jpeg` …, `model_v1/h0044.jpg` …, `photos/01_Le_Corbusier_1964.jpg` (from the kit). `REMOTION_STANDIN=1` writes "PREVIEW: stand-in map" on map frames.

```bash
VIDEO=aroundtricity/07_chandigarh_aisa_hota PUBLIC_DIR=public/ges/aisa_v0 REMOTION_STANDIN=1 node scripts/stills.mjs Video out/aisa_stills 26 50 740 1455
```

The storyboard PDF, in two steps (pictures of the real edit, then the pages):

```bash
VIDEO=aroundtricity/07_chandigarh_aisa_hota PUBLIC_DIR=public/ges/aisa_v0 REMOTION_STANDIN=1 node scripts/stills.mjs Video out/aisa_board $(node scripts/plan_pdf.mjs src/channels/aroundtricity/videos/07_chandigarh_aisa_hota/plan/storyboard.json --frames)
```
```bash
node scripts/plan_pdf.mjs src/channels/aroundtricity/videos/07_chandigarh_aisa_hota/plan/storyboard.json out/aisa_board out/Chandigarh_Aisa_Hota_Plan_v2.pdf
```

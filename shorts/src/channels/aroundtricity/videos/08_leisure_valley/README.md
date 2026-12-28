# Chandigarh ke gardens ka 8 km connection (`aroundtricity/08_leisure_valley`)

58 s Hinglish Reel for @aroundtricity: three familiar gardens turn out to be parts of one 8 km green valley, which rain once cut into the land.
**Status:** v2 rendered and delivered (C3.34), see `REPORT.md`: the 3D valley is less than half as deep as in v1, because the owner found it too deep (`VALLEY_DEPTH` in `blender/make_valley.py`; the real depth is in `facts.md`). Every video exists with the music proposal and without it (`_nomusic`); the owner's verdict and their yes or no to the music are open. v1 (C3.32) is commit `a2e4d97`, the hook of draft v1 (rose photo and paintings) commit `4254888`.

| File | What |
|---|---|
| `ges/README.md` | The owner's steps in Google Earth Studio |
| `ges/SHOT_MANIFEST.md`, `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv` | Lengths, holds, screen positions, every key |
| `ges/*.esp` | The four Earth Studio projects (480 frames). **Frozen**: the owner has them |
| `ges/tracks.ts`, `ges/track_*.json` | Earth Studio's own camera of each render (`scripts/map_track.ts`): lines and labels follow it. At most 9.4 px from the plan, 1.6 px where the 3D land takes over |
| `ges/lines.json`, `ges/make_lines.py` | The green strip (a schematic round the mapped parks), the stream, the frame of the 3D land (© OpenStreetMap contributors) |
| `ges/valley_points.json` | Where the 3D coins and the edge of the land are on the screen (written by `blender/build_valley.py`) |
| `facts.md` | The six places, the ground heights, the checked claims, what must not appear |
| `places.ts`, `shots.ts`, `check.ts` | Coordinates, the camera plan, the gates for cameras and edit |
| `edit.ts`, `Reel.tsx`, `art.tsx`, `Root.tsx`, `captions.json` | The edit: cuts, labels, headlines, markers, 8 km measure, signs, comment bar, follow card |
| `audio/script_pairs.txt`, `audio/speak.py`, `audio/place_voice.py` | The owner's words with their spoken form, the call to ElevenLabs, the takes on the picture's beats → `voice.wav`, `words.json`, `captions.json`, `captions.srt` |
| `audio/sounds_v1.py`, `audio/cues_v1.py` | 36 sounds made in code (the last seven are the hook's); every sound by its frame → four cue lists: 63 s / 58 s, with the music proposal / `_nomusic` |
| `audio/score_v1.py` | The music **proposal**: a cut of three of the channel's own scores at 90 bpm (one beat = 20 frames). It begins with the hint (5.3 s); before that only the sounds of the lid are heard. It needs the owner's yes |
| `audio/master_v1.py` | Stems and masters at −14 LUFS: `python3 audio/master_v1.py <folder>`, then `src/engine/tools/voice_clear.py` |
| `blender/` | The 3D scenes (original geometry, built by code), see `blender/README.md` |
| `REPORT.md` | What was rendered, every check on the finished files, what is real and what is an illustration, open points |
| `POST_CAPTION.md` | The caption with all credits. It must go into every post |
| `story/` | The owner's kit texts |

The kit's illustrations, photos, graphics, film and model are in the owner's ZIP, not here.

## Look at the edit

Compositions: `Video` / `Preview` (story + follow card, 1,890 frames), `Video58` / `Preview58` (exactly the kit's 1,740 frames), `VideoClean` / `PreviewClean` / `Video58Clean` (no captions; the labels that say what a picture is stay).
Files the edit reads from `PUBLIC_DIR`: `01_Rose/footage/01_Rose_000.jpeg` … `04_Valley/footage/04_Valley_209.jpeg`, `model_v1/v0720.jpg` … (3D frames, `.webp` where the ground is transparent; the hook's files `o0088.jpg` … count 100 more than the reel frame, because the loop needs frames before 0), `pics/` (the kit's photos and paintings cut into flat layers). `REMOTION_STANDIN=1` writes "PREVIEW: stand-in map" on map frames.

```bash
VIDEO=aroundtricity/08_leisure_valley PUBLIC_DIR=public/ges/valley_v2 npm run gates
```
```bash
VIDEO=aroundtricity/08_leisure_valley PUBLIC_DIR=public/ges/valley_v2 node scripts/stills.mjs Video out/valley_stills 0 226 660 930 1400
```

## The hook (the owner's wish of 26 December 2026)

| Seconds | Voice | Picture |
|---|---|---|
| 0–3.5 | "Chandigarh ko utha kar dekhein, toh neeche kya milega?" | The question stands on the picture from the first frame. The city at dusk opens like a lid, golden light and petals come out |
| 3.5–4.7 | "Ruko!" | It falls shut on the word; the houses hop, dust |
| 4.7–7.1 | "Pehle ek hint: wahan log roz walk karte hain!" | A sign "Hint", a gap opens again: people walk down there, their shadows cross the table |
| 7.1–8 | | Day breaks, the camera dives and stops exactly on the first picture of map 01 |

The answer (a valley) is neither said nor written before the maps; `check.ts` stops a draft that does. It comes at 28–31 s, when the city is taken away. The last twelve frames are the twelve frames before the opening picture, so the reel loops.

## Four differences from the kit's timeline

1. The erosion is a 3D scene of its own (1056–1140) instead of the still `05_Model_Detail.png`, which shows modern houses while the voice says "mitti kat-ti gayi". Its cut comes 24 frames earlier, on that word.
2. The two starts (Sector 1, Sector 3) are shown on the 3D land instead of the flat drawings `Corridor.png` and `Two_Starts.png`.
3. The monsoon painting is mirrored, so that its bend matches the 3D valley that follows.
4. The new hook replaces the kit's first five pictures (0–240). So the rose photo, the three opening paintings and the photo of Leisure Valley from March 2026 are no longer in the reel, and their two photographers are no longer in the credits.

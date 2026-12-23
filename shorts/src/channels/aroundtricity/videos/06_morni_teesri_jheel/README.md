# Morni Hills ki teesri jheel (`aroundtricity/06_morni_teesri_jheel`)

A 56 s Hinglish Reel about Sherla Taal, the third lake of the Morni Hills. **Only the map camera files exist so far** (step one, C3.20).

| File | What |
|---|---|
| `ges/README.md` | The owner's steps in Google Earth Studio: test 01, check Sherla, render, ZIP |
| `ges/SHOT_MANIFEST.md` | Every shot: length, holds, match cuts, lake positions in pixels, what was checked |
| `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv` | Every key, for building a shot by hand |
| `ges/*.esp` | The Earth Studio projects (four, 630 frames, plus two 500 m spares). Frozen once the owner has rendered them |
| `facts.md` | The location report: what was checked, the ground heights, what changed from the kit's sheet |
| `places.ts`, `shots.ts` | Coordinates (OpenStreetMap, IUAC) and the camera plan |
| `check.ts` | The gates: `VIDEO=aroundtricity/06_morni_teesri_jheel npm run gates` |
| `story/` | The owner's kit texts: both briefs, camera sheet, timeline, voice text, SRT, credits |

Step two starts when the owner sends the rendered ZIPs: ingest (`map_track.ts <export>.jsx track_<shot>.json`), then the reel from
`story/02_Sherla_After_Earth_Studio.txt`, with the follow card at the end "same as previous video". The kit's three photos and five
illustrations are in the owner's ZIP, not here.

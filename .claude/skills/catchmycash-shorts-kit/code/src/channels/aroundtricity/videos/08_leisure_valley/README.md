# Chandigarh ke gardens ka 8 km connection (Leisure Valley)

58 s Hinglish Reel for @aroundtricity: three familiar gardens turn out to be parts of one 8 km green valley. The owner's kit is in `story/` (texts only; its pictures, film
and 3D model are not in this public repository).

| | |
|---|---|
| **Now** | Step 1 of the kit: the four Earth Studio camera projects are ready (`ges/`). They wait for the owner's import test and renders |
| **Next** | Step 2 (`story/02_After_Earth_Studio.txt`): voice, 3D, edit, when the four ZIPs arrive |

- `ges/README.md`: the owner's steps. `ges/SHOT_MANIFEST.md`, `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: the numbers. `facts.md`: places and claims, checked.
- `shots.ts`: the camera plan. `places.ts`: the parks' outlines (© OpenStreetMap contributors). `check.ts`: the gates.

```bash
VIDEO=aroundtricity/08_leisure_valley npx tsx scripts/map_shots.ts     # writes ges/*.esp and KEYFRAMES.csv (never over a rendered project)
VIDEO=aroundtricity/08_leisure_valley npm run gates                    # hard=0 warnings=0 (4 projects, 480 frames); VERBOSE=1 prints every measurement
```

# Dhanas Lake: ye kya tair raha hai?

50 s Hinglish Reel for @aroundtricity (1080 × 1920, 30 fps, 1,500 frames) + 5 s follow card: a mystery thing on a lake turns out to be a solar plant, its secret has to do with fish, and its power was credited in bills about 4 km away.
The owner's kit is in `story/` (texts only; its pictures, sounds, 3D models and viewer statistics are not in this public repository) and `ges/kit/` (its three camera projects, never changed).

| | |
|---|---|
| **Now** | both hooks approved by the owner (31 December 2026). The **whole reel** exists as a moving draft (`Preview`, half size, stand-in maps): all 3D scenes, labels, voice, sound and a music proposal |
| **Next** | the owner's yes to the full-size 3D render (1,203 frames) and their three map renders (`ges/README.md`); then the finals (55 s, exactly 50 s, both also without captions), cover, report |

**The two hooks**
1. *"Chandigarh ki ek jheel par… ye kya tair raha hai? Itna bada, ki space se bhi dikhta hai! Ek hint: iska raaz machhliyon se juda hai."* A 3D flight at dawn: a shape in the mist, "UFO?" "Helipad?", up to the satellite view, down under the water (the hint: a rohu), then "Dhanas Lake … solar panel!" at 10.8 s. The fish is explained at 18–23 s.
2. *"Par asli twist! Bijli bani yahaan… aur bill mein fayda mila kareeb chaar kilometre door! Beech mein koi alag taar bhi nahi. Kaise?"* The real map: a bolt on the lake, the bill hops 4 km to Sector 9, a cable is drawn and cut. Answered at 35–45 s.

**Different from the kit, on purpose** (the owner asked for more factual and more interesting hooks): the kit's first question ("Paani se ya dhoop se?") answered itself after 5 s; its second ("connection kya hai?") had no fact in it. New lines: 1–3, 8–11, 18 of `audio/script_pairs.txt`. **Line 8 is new since the approval**, because the laboratory report of 2019 is stronger than "machhliyan mar rahi thi": *"Aur machhliyan? 2019 mein yahaan kareeb 200 machhliyan mar gayi thi. Wajah: oxygen ki kami."* It makes the story 50 s instead of 48. All other lines are the kit's. The kit's `.esp` files look 203 m beside the plant, so three new ones replace them.

**The pictures after the hooks**
| Reel | Picture | Scene file |
|---|---|---|
| 9.5–14.7 s | the flight over the panels; an electricity meter spins and stops on 500 | `build_hook.py` (P), `Meter` in `middle.tsx` |
| 14.7–17.9 s | light runs through the plant, three fountains rise: 25, 13 and 13 m | `build_fountain.py` (F) |
| 17.9–25.7 s | under water: 200 rohu gasp at the surface, the last bubble of oxygen bursts; then the drops of the fountains bring air | `build_oxygen.py` (O) |
| 33.3–34.8 s | the panels on the map, "Panel yahaan" | `02_Panel_Site_v2` |
| 34.8–45.3 s | a bill as high as a house, its credit line lights up; 14 small houses come out of the lake, then a golden one; a small bill with a tick over each of the 15 | `build_credit.py` (B) |
| 45.3–50 s | "UFO?": the plant takes off; "Helipad?": it lands with an H; the mist closes and is the first picture again | `build_end.py` (E) |

200 fish, 14 + 1 houses and 15 bills are true counts; the houses, their place and the bill are symbols (label "AI + 3D VISUAL · symbolic").

- `edit.ts`: every beat. `art.tsx`, `middle.tsx`, `Reel.tsx`, `Root.tsx`: the pictures. `blender/`: the 3D scenes and icons; `lake.py` is the one world all outdoor scenes are built from. `audio/`: voice, sounds, music proposal, mix. `POST_CAPTION.md`: the caption with its sources, for every post.
- `ges/README.md`: the owner's render steps. `ges/SHOT_MANIFEST.md`: change notes and numbers. `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: every camera value. `facts.md`: claims, sources, wording.
- `shots.ts`: the views. `places.ts`: outlines and points (OpenStreetMap). `check.ts`: the gates.

```bash
VIDEO=aroundtricity/11_dhanas_lake npx tsx scripts/map_shots.ts                   # the three .esp files (frozen once the owner has rendered them)
export VIDEO=aroundtricity/11_dhanas_lake PUBLIC_DIR=public/ges/dhanas_v1 REMOTION_MODEL=draft_v1      # footage and 3D frames (gitignored)
npm run gates                                                                      # hard=0
bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 Preview lite 4                  # Preview = the whole reel, half size; Video = 1080 × 1920; Video50 = without the follow card; …Clean = without captions
python3 src/channels/aroundtricity/videos/11_dhanas_lake/audio/master_v1.py <out folder> full      # full | story (50 s) | hook1 | hook2; third argument cues_v1_nomusic = without music
```

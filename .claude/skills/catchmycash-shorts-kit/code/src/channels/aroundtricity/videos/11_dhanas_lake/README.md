# Dhanas Lake: ye kya tair raha hai?

Hinglish Reel for @aroundtricity (1080 × 1920, 30 fps): the story, 54.7 s (1,640 frames), and a 3D follow and subscribe scene of 5.3 s before its last 12 frames, together exactly 60 s. A mystery thing on a lake turns out to be a solar plant. Its first secret has to do with fish, its second one is locked in 15 buildings: its power was credited in bills about 4 km away.
The owner's kit is in `story/` (texts only; its pictures, sounds, 3D models and viewer statistics are not in this public repository) and `ges/kit/` (its three camera projects, never changed).

| | |
|---|---|
| **Now** | **v1** is rendered (60 s, captioned, approved music; C3.58). By the owner's decision (1 January 2027) it has **no Google Earth renders**: its maps are made from free Sentinel-2 pictures and our 3D model (`ges/standin_s2/`, D143). The 54.7 s, clean versions, cover, `REPORT.md` and project ZIP are made when the owner asks |
| **Next** | **v2, the short one "Raaz" (35.2 s), is being made** (`v2/README.md`): the owner was not happy with v1's effect, refused the lightning hook (no regional touch, no suspense to the end) and gave the line of the new one (C3.61): a lake in Chandigarh you may never have heard of makes electricity, not from a dam, not from a power house. **One question until frame 828: no word and no picture before it may name or show the solar panels** (D145; gates in `v2/check.ts`). Ready: voice (`voice_raaz_b`), captions, the whole edit with stand-in maps, sound, gates, post caption, and the new 3D opening as a scene file (`blender/build_raaz.py`: a sign of light bulbs CHANDIGARH in three scripts, power cut, lightning out of the lake, a dam and a power house struck out, a golden "?"). The dawn pictures before the answer get a bank of mist (`v2/mist.py`, D146). **Shown to the owner as a moving draft** (`shorts/out/dhanas_raaz_draft_v1.mp4`, C3.62, C3.63): the opening is only a **sketch** in it (`blender/sketch_raaz.py`), because the GPU server was busy with another project on 2 January 2027. **The owner approved the hook** ("Hook is good", C3.64). Next: test stills of the opening on the GPU server (still busy with another project on 2 January 2027, 13:53 UTC), shown to the owner, then the full-size render (R 0–322, L 0–91); all other full-size pictures are in place (`model_v2`). The two Earth Studio flights of C3.59 stay valid (`v2/ges/`, 330 pictures); the owner's exports are awaited. |

**The two hooks**
1. *"Chandigarh ki ek jheel par… ye kya tair raha hai? Itna bada, ki space se bhi dikhta hai! Ek hint: iska raaz machhliyon se juda hai. Aur doosra raaz? Woh 15 buildings mein band hai… aur khulega sabse aakhir mein!"* A 3D flight at dawn: a shape in the mist, "UFO?" "Helipad?", up to the satellite view, down under the water (the hint: a rohu). **The second secret** (8.1–12.8 s): the camera follows the fish to a town of 14 + 1 small houses on the lake bed; their windows light up, two chains shoot across, a padlock with the number 15 snaps shut and the lights go out; behind the keyhole it glows, and a young rohu looks in. Then "Dhanas Lake … solar panel!" at 15.5 s. The fish is explained at 22.5–28 s; the lock hangs at the top right as the third open question and opens at 45.9 s, when building number 15 stands.
2. *"Par asli twist! Bijli bani yahaan… aur bill mein fayda mila kareeb chaar kilometre door! Beech mein koi alag taar bhi nahi. Kaise?"* The real map: a bolt on the lake, the bill hops 4 km to Sector 9, a cable is drawn and cut. Answered at 40–50 s.

**Follow and subscribe** (54.3–59.6 s, `blender/build_follow.py`): *"Machhliyon ne follow bhi kar liya, aur subscribe bhi… ab aapki baari!"* The camera dives to the misty lake, a sign bursts out of the water, a rohu slaps "+ FOLLOW" with its tail (the button turns over: "FOLLOWING ✓"), a second one slaps "SUBSCRIBE", a small one rings the bell; golden, red and blue fountains shoot up. Then the buttons turn back, two fish look at you, and an arrow points to the place where both apps have the real button. No logo or button of a platform is copied. Without this scene the story runs on without a gap.

**Different from the kit, on purpose** (the owner asked for more factual and more interesting hooks): the kit's first question ("Paani se ya dhoop se?") answered itself after 5 s; its second ("connection kya hai?") had no fact in it. New lines: the ones without a start second in `audio/script_pairs.txt`. **The line about the 200 fish is new since the approval of the hooks**, because the laboratory report of 2019 is stronger than "machhliyan mar rahi thi": *"Aur machhliyan? 2019 mein yahaan kareeb 200 machhliyan mar gayi thi. Wajah: oxygen ki kami."* The second secret and the last call are the owner's wishes of the same day. All other lines are the kit's. The kit's `.esp` files look 203 m beside the plant, so three new ones replace them.

**The pictures after the hooks**
| Reel | Picture | Scene file |
|---|---|---|
| 14.1–19.4 s | the flight over the panels; an electricity meter spins and stops on 500 | `build_hook.py` (P), `Meter` in `middle.tsx` |
| 19.4–22.5 s | light runs through the plant, three fountains rise: 25, 13 and 13 m | `build_fountain.py` (F) |
| 22.5–30.4 s | under water: 200 rohu gasp at the surface, the last bubble of oxygen bursts; then the drops of the fountains bring air | `build_oxygen.py` (O) |
| 37.9–39.5 s | the panels on the map, "Panel yahaan" | `02_Panel_Site_v2` |
| 39.5–50.0 s | a bill as high as a house, its credit line lights up; 14 small houses come out of the lake, then a golden one; the padlock opens ("KHULA!"); a small bill with a tick over each of the 15 | `build_credit.py` (B) |
| 50.0–54.3 s and 59.6–60 s | "UFO?": the plant takes off; "Helipad?": it lands with an H; the mist closes and is the first picture again | `build_end.py` (E) |

200 fish, 14 + 1 houses and 15 bills are true counts; the houses, their place (on the lake bed, on the water) and the bill are symbols (label "AI + 3D VISUAL · symbolic").

- `edit.ts`: every beat. `art.tsx`, `middle.tsx`, `Reel.tsx`, `Root.tsx`: the pictures. `blender/`: the 3D scenes and icons; `lake.py` is the one world all outdoor scenes are built from. `audio/`: voice, sounds, music (approved by the owner), mix. `POST_CAPTION.md`: the caption with its sources, for every post.
- `ges/README.md`: the owner's render steps. `ges/SHOT_MANIFEST.md`: change notes and numbers. `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: every camera value. `facts.md`: claims, sources, wording.
- `shots.ts`: the views. `places.ts`: outlines and points (OpenStreetMap). `check.ts`: the gates.

```bash
VIDEO=aroundtricity/11_dhanas_lake npx tsx scripts/map_shots.ts                   # the three .esp files (frozen once the owner has rendered them)
export VIDEO=aroundtricity/11_dhanas_lake PUBLIC_DIR=public/ges/dhanas_v1      # footage and 3D frames (gitignored); the full-size frames (model_v1) are the default, REMOTION_MODEL=draft_v2 = the draft's
npm run gates                                                                      # hard=0
bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 Preview lite 4                  # Preview = the whole reel, half size; Video = 1080 × 1920; VideoStory = without the follow scene; …Clean = without captions
python3 src/channels/aroundtricity/videos/11_dhanas_lake/audio/master_v2.py <out folder> full      # full (60 s) | story (54.7 s) | hook1 | hook2; third argument cues_v2_nomusic = without music
```

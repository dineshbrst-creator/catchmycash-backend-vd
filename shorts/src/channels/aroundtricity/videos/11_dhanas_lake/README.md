# Dhanas Lake: ye kya tair raha hai?

48 s Hinglish Reel for @aroundtricity (1080 × 1920, 30 fps, 1,440 frames) + 5 s follow card: a mystery thing on a lake turns out to be a solar plant, its secret has to do with fish, and its power was credited in bills about 4 km away.
The owner's kit is in `story/` (texts only; its pictures, sounds, 3D models and viewer statistics are not in this public repository) and `ges/kit/` (its three camera projects, never changed).

| | |
|---|---|
| **Now** | both new hooks as moving drafts (half size, stand-in maps): hook 1 = reel 0–11.5 s, hook 2 = 23.7–31.3 s. Three new Earth Studio files for the owner |
| **Next** | the owner's yes to the hooks and their three map renders; then the scenes marked `later` in `edit.ts` (fountains, oxygen, bills, 15 buildings, end), the full-size 3D render and the finals. Planned for the middle, because the laboratory report is stronger than the line now recorded: line 8 = "Aur machhliyan? 2019 mein yahaan kareeb 200 machhliyan mar gayi thi. Wajah: oxygen ki kami." (new voice for this line, everything after it moves by about 1 s). And the 3D water a little more yellow-green, like the owner's map pictures |

**The two hooks**
1. *"Chandigarh ki ek jheel par… ye kya tair raha hai? Itna bada, ki space se bhi dikhta hai! Ek hint: iska raaz machhliyon se juda hai."* A 3D flight at dawn: a shape in the mist, "UFO?" "Helipad?", up to the satellite view, down under the water (the hint: a rohu), then "Dhanas Lake … solar panel!" at 10.8 s. The fish is explained at 18–23 s.
2. *"Par asli twist! Bijli bani yahaan… aur bill mein fayda mila kareeb chaar kilometre door! Beech mein koi alag taar bhi nahi. Kaise?"* The real map: a bolt on the lake, the bill hops 4 km to Sector 9, a cable is drawn and cut. Answered at 31–43 s.

**Different from the kit, on purpose** (the owner asked for more factual and more interesting hooks): the kit's first question ("Paani se ya dhoop se?") answered itself after 5 s; its second ("connection kya hai?") had no fact in it. New lines: 1–3, 8–11, 18 of `audio/script_pairs.txt`. All other lines are the kit's. The kit's `.esp` files look 203 m beside the plant, so three new ones replace them.

- `edit.ts`: every beat. `art.tsx`, `Reel.tsx`, `Root.tsx`: the pictures. `blender/`: the 3D scenes and icons. `audio/`: voice, sounds, music proposal, mix.
- `ges/README.md`: the owner's render steps. `ges/SHOT_MANIFEST.md`: change notes and numbers. `ges/KEYFRAME_SHEET.md`, `ges/KEYFRAMES.csv`: every camera value. `facts.md`: claims, sources, wording.
- `shots.ts`: the views. `places.ts`: outlines and points (OpenStreetMap). `check.ts`: the gates.

```bash
VIDEO=aroundtricity/11_dhanas_lake npx tsx scripts/map_shots.ts                   # the three .esp files (frozen once the owner has rendered them)
export VIDEO=aroundtricity/11_dhanas_lake PUBLIC_DIR=public/ges/dhanas_v1 REMOTION_MODEL=draft_v1      # footage and 3D frames (gitignored)
npm run gates                                                                      # hard=0
bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 Hook1 lite 4                    # Hook1, Hook2 = the drafts; Preview = the whole reel, half size; Video = 1080 × 1920
python3 src/channels/aroundtricity/videos/11_dhanas_lake/audio/master_v1.py <out folder> hook1     # hook1 | hook2 | full; second argument cues_v1_nomusic = without music
```

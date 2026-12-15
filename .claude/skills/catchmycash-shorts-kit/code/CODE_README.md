# Reference code — a working mini studio (Three.js + @react-three/fiber + Remotion, TypeScript)
Tested: installs, type-checks, passes the checkers and renders the example video.

## Run it
1. Install Node.js (LTS) from nodejs.org.
2. Mac: double-click `render.command` (installs once, runs the checks, asks LIGHT: Lite / Full / Both, renders to `out/`).
   Any OS: `npm install` → `npm run gates` → `npm run still` (one frame, Lite) / `npm run still:full` → `npm run preview` / `npm run preview:full`.
   Windows: set the light with `set REMOTION_LOOK=full` before the npx command.
3. Edit live: `npm run studio`.
Fastest on your own computer; in a cloud sandbox use scripts/cloud_render.sh (below).

## Cloud sandbox render (no GPU)
`scripts/cloud_render.sh <video id> out/<name>.mp4 [Preview|Video] [lite|full] [processes]` renders frame ranges in parallel
PROCESSES (each --concurrency=1), joins them and reports single-frame glitches (should be 0). Plain `--concurrency>1` in one
headless Chromium garbles ~1 in 5 frames. A 56 s Preview takes ~8 min on 4 cores.

## Videos in this edition
| id | what |
|---|---|
| `_template` | empty starting point |
| `00_cast_sheet` | all 16 characters in front of the market -> `library/characters/cast_sheet.png` |
| `00_cast_himachal` | same cast in the Himachal channel style (Kullu topi) -> `library/previews/cast_himachal.jpg` |
| `01_example` | tiny 5 s test |
| `02_ritty_register` | full worked example: 56 s, 15 beats, 6 sets, every engine feature (script.txt, estimated timeline, staging, takes) |
| `03_rail_showcase` | rail kit demo: 10.5 s, steam train arrives at a countryside station (moving set piece, smoke, steam) |
No voice yet? `scripts/estimate_timeline.py script.txt timeline.ts` estimates word timings from a [shot]-marked script (~3.6 words/s).

## Make your own video
Copy `src/videos/_template` (or `02_ritty_register`) to `src/videos/03_my_story`, then edit:
timeline.ts (words + shots; generated from your voice with `src/engine/tools/timeline.py`), stage.ts (who stands where),
takes.ts (camera), set.tsx (which sets/props), look.ts (story mood). Then run render.command and pick it.

| path | what |
|---|---|
| src/engine/chars/charparts.ts | 16 edition characters (LOOKS, SHAPES), body parts, faces, 16 expressions |
| src/engine/chars/rig.tsx | character rig: poses, walk, grips (cart handle), carrying, gaze, mouth |
| src/engine/kits/grocery/store.tsx | market interior + shop front + shopping cart + extras |
| src/engine/kits/saloon/* | saloon + street/NCR fronts, workshop, steamship engine room + deck, the Cashier prop; saloonData.ts = checker solids |
| src/engine/kits/rail/* | steam locomotive, tender, coaches, smoke/steam, track, countryside station + scenery; railData.ts = checker solids |
| src/engine/kits/downtown/* | 1930s street block (28 shops), cars, parking meters, street clock |
| src/engine/library/registry.ts | every asset with id/type/category/status/origin/channels (single source of truth; `npm run catalog`) |
| src/engine/library/wardrobe.ts | channel clothing styles (plain, himachal topi); `applyStyle(id)` |
| src/engine/library/channels.ts | channels (plain/Chandigarh, himachal, global); each video's `channel.ts` calls `applyChannel(id)` |
| src/engine/objects/ | new standalone objects: `<group>/<subgroup>/<name>/` (e.g. vehicles/air/fighter-jet) |
| scripts/catalog.ts / sync_skill.sh / install_kit.sh | validate + write CATALOG.md / copy code into the skill / install the kit in another project |
| src/engine/look/draw.ts | procedural textures (brick, tiles, wallpaper, signs, labels, coins, clock…) |
| src/engine/look/look.ts, premium.ts, ink.ts | Premium light + colour (Lite): sun shadows over the whole frame, grade, sunsets, AO (off on faces), outlines |
| src/engine/chars_full/* | Full light: sun-following ball face shading, brush line weight, wedge brows, black glasses (swapped in when REMOTION_LOOK=full) |
| src/engine/render/Video.tsx | Render: lights, post chain (AO > bloom > ink > lens > tone > colour > grade > grain), captions |
| src/engine/core/* | clock (shots/words → frames), staging (paths, cars, seats, auto-gaze) |
| src/engine/camera/* | framing solver + continuous camera "takes" |
| src/engine/check/* | logic checker, framing checker, hard gates |
| src/engine/tools/* | timeline.py (voice words → timeline), sheet.py (contact sheets), align.py, sbs.py |

Light tiers: see `../references/08_PREMIUM_LIGHT.md`.

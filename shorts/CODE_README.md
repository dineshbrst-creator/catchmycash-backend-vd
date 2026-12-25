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

## Version 2: channels
Every real channel has `src/channels/<id>/` (profile.ts = MAIN kit + wardrobe, BRIEF.md, assets/, videos/). Everything in
`src/engine` is the GLOBAL library: available to every channel, never required. See `src/channels/README.md`.
- `npm run new-channel -- <id> --area plain|himachal|global --name "Name" --url <link>`
- `npm run new-video -- <channel id> <NN_name>` → `VIDEO=<channel id>/<NN_name> npm run gates` → `scripts/cloud_render.sh <channel id>/<NN_name> out/x.mp4`
- channels now: moneymetershow, aroundtricity, widecreators, fourthalphaprofile (each has `videos/00_cast` = main cast preview)
- VIDEO ids: `NN_name` = `src/videos/NN_name` (examples) · `<channel>/<NN_name>` = `src/channels/<channel>/videos/<NN_name>`

## Example videos (global)
| id | what |
|---|---|
| `_template` | empty starting point |
| `00_cast_sheet` | all 16 characters in front of the market -> `global/characters/cast_sheet.png` |
| `00_cast_himachal` | same cast in the Himachal channel style (Kullu topi) -> `global/previews/cast_himachal.jpg` |
| `01_example` | tiny 5 s test |
| `02_ritty_register` | full worked example: 56 s, 15 beats, 6 sets, every engine feature (script.txt, estimated timeline, staging, takes) |
| `03_rail_showcase` | rail kit demo: 10.5 s, steam train arrives at a countryside station (moving set piece, smoke, steam) |
| `aroundtricity/90_chandigarh_showcase` | Chandigarh kit demo (channel video, `src/channels/aroundtricity/videos/`): 12 s, sector market plaza, chai cart, arcade, chowk + amaltas avenue |
| `04_himachal_showcase` | Himachal kit demo (Himachal preset, Kullu topi cast): 12 s, hill bazaar, momo stall, river + footbridge, pagoda temple, snow peaks |
| `widecreators/90_fighter_jet_showcase` | fighter jet demo (channel video), v4: 13.4 s natural daylight (sky + hills in `backdrop.tsx`; grass, blur, haze and paint tuned in this folder only), pilot waves, canopy closes, afterburner light-up, one continuous take-off roll, low fly-by, banked climb with vapour trails; its small airbase set is `airfield.tsx` in the video folder |
No voice yet? `scripts/estimate_timeline.py script.txt timeline.ts` estimates word timings from a [shot]-marked script (~3.6 words/s).

## Make your own video
For a channel: `npm run new-video -- <channel> 01_my_story` (copies `_template` and fixes the paths). Otherwise copy
`src/videos/_template` (or `02_ritty_register`) to `src/videos/03_my_story`. Then edit:
timeline.ts (words + shots; generated from your voice with `src/engine/tools/timeline.py`), stage.ts (who stands where),
takes.ts (camera), set.tsx (which sets/props), look.ts (story mood). Then run render.command and pick it.

| path | what |
|---|---|
| src/engine/chars/charparts.ts | 16 edition characters (LOOKS, SHAPES), body parts, faces, 16 expressions |
| src/engine/chars/rig.tsx | character rig: poses, walk, grips (cart handle), carrying, gaze, mouth |
| src/engine/kits/grocery/store.tsx | market interior + shop front + shopping cart + extras |
| src/engine/kits/saloon/* | saloon + street/NCR fronts, workshop, steamship engine room + deck, the Cashier prop; saloonData.ts = checker solids |
| src/engine/kits/rail/* | steam locomotive, tender, coaches, smoke/steam, track, countryside station + scenery; railData.ts = checker solids |
| src/engine/kits/chandigarh/* | Chandigarh sector market (SCO row, arcade, shops), plaza, chai cart, road, chowk, amaltas/gulmohar/jacaranda trees, Shivalik sky; chandigarhData.ts = checker solids; README.md = layout + real-vs-model |
| src/engine/kits/himachal/* | Kullu-valley hill town: kath-kuni houses + guesthouses, shops, momo/apple stalls, prayer flags, river, footbridge, temple, deodars, 3D snow peaks (`himGround`); himachalData.ts = checker solids; README.md = layout + real-vs-model |
| src/engine/objects/vehicles/air/fighter-jet/* | `obj.fighter-jet` "Kestrel": original light fighter, v1.1 (folding gear, afterburner + ground light, vapour trails, opening canopy + pilot, missiles, ladder, lights); fighterJetData.ts = sizes, `jetWorld`, solids; README.md = props + real-vs-model |
| src/engine/kits/downtown/* | 1930s street block (28 shops), cars, parking meters, street clock |
| src/engine/library/registry.ts | every asset with id/type/category/status/origin/channels (single source of truth; `npm run catalog`) |
| src/engine/library/wardrobe.ts | channel clothing styles (plain, himachal topi); `applyStyle(id)` |
| src/engine/library/channels.ts | channel profile type + area presets (plain/Chandigarh, himachal, global); each video's `channel.ts` calls `applyChannel(id)` |
| src/engine/library/lineup.ts | stand any part of the cast in rows (channel cast previews) |
| src/channels/ | the real channels (profile, brief, channel-only assets, videos); index.ts lists them |
| scripts/new_channel.ts / new_video.ts / gates.ts / video_dir.ts | scaffold a channel / a channel video; run gates for any VIDEO id |
| src/engine/objects/ | new standalone objects: `<group>/<subgroup>/<name>/` (e.g. vehicles/air/fighter-jet) |
| scripts/stills.mjs / plan_pdf.mjs | many stills of one video from one bundle / a storyboard PDF from such stills and the video's `plan/storyboard.json` |
| scripts/catalog.ts / sync_skill.sh / install_kit.sh | validate + write CATALOG.md / copy code into the skill / install the kit in another project |
| src/engine/look/draw.ts | procedural textures (brick, tiles, wallpaper, signs, labels, coins, clock…) |
| src/engine/look/look.ts, premium.ts, ink.ts | Premium light + colour (Lite): sun shadows over the whole frame, grade, sunsets, AO (off on faces), outlines |
| src/engine/chars_full/* | Full light: sun-following ball face shading, brush line weight, wedge brows, black glasses (swapped in when REMOTION_LOOK=full) |
| src/engine/render/Video.tsx | Render: lights, post chain (AO > bloom > ink > lens > tone > colour > grade > grain), captions |
| src/engine/core/* | clock (shots/words → frames), staging (paths, cars, seats, auto-gaze) |
| src/engine/camera/* | framing solver + continuous camera "takes" |
| src/engine/check/* | logic checker, framing checker, hard gates |
| src/engine/tools/* | timeline.py (voice words → timeline), mix.py (voice + music bed + SFX cues → −14 LUFS mix, muxed onto the silent render), voice_clear.py (how far the voice stands above the rest at every word), music_beats.py (tempo, bars, key, loudness per beat), sheet.py (contact sheets), shotsheet.py (one frame per take), moments.py (detail / contrast / brightness at fixed moments, for version comparisons), align.py, sbs.py |

Light tiers: see `../references/08_PREMIUM_LIGHT.md`.

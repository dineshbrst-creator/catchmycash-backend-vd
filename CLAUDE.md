# CLAUDE.md: CatchMyCash animated shorts

## What this project is
Despite the repo name (`catchmycash-backend-vd`), this repository has **no backend**. It is the owner's **animated-shorts studio**:
- viral-style story shorts for YouTube Shorts, Instagram Reels and TikTok;
- flat 2D characters in a 3D toon world;
- built with **Three.js + @react-three/fiber + Remotion 4 + TypeScript**.

**The goal is one kit that runs per channel.**
- The owner has many area-specific channels:
  - plains (Chandigarh / Tricity): the cast as drawn;
  - mountains (Himachal): the cast wears the Kullu topi;
  - global: new objects such as a fighter jet.
- The kit is a growing, categorised library of the owner's own characters and objects.
- It must install into any Claude Code account, and assets may be sold later.

**Read `HANDOFF.md` first.** It has the full context, the decisions and why, what's open, and the next steps.
For **map videos**, read **`map-based-handover.md`** (repo root): the complete map-video context, pipeline and history.

## Keeping the history (every progress conversation)
`HANDOFF.md` is the project's **living history**. Before ending any conversation that made progress (and before the context
runs out on a long one), update it as part of the same commit:
1. **Part C (session log):** append a new entry with the template at the bottom of the file. Number entries C<session>.<n>.
   Include the owner's request, what was done, the numbers (gates, catalogue, renders, measurements), commits, and open
   questions. **Never edit or delete earlier entries**; correct them in a new entry.
2. **Part A (current state):** rewrite status, open items (A4), next steps (A5) and check results (A6) so they are true now.
   Decisions (A9) are append-only: add D22, D23…
3. **Part B (reference):** add new facts (assets, videos, measurements, errors and fixes). Mark replaced facts *(superseded)*;
   don't delete them.
4. Bump "Last updated" at the top of HANDOFF.md, then commit and push it with the work.

## Where things are
| Path | What |
|---|---|
| `.claude/skills/catchmycash-shorts-kit/` | **Skill v2 (channel based): use this one.** `SKILL.md`, `channels/` (per-channel pages + main-cast previews), `global/` (catalogue, asset standard, characters, environments, previews), `references/`, `code/` |
| `.claude/skills/catchmycash-shorts-kit-v1/` | Skill v1, a **frozen** copy (commit `10ca476`). Use it only when the owner asks for v1. **Never edit it.** |
| `map-based-handover.md` | **Map videos**: complete context, pipeline, both videos, decisions D49–D61, history C2.1–C2.12, next-video checklist |
| `shorts/` | The **working code project**: edit here (`CODE_README.md` explains it) |
| `shorts/src/engine/` | Engine + **GLOBAL library**: `chars/` + `chars_full/` (16 characters), `kits/` (market, downtown, saloon, rail, chandigarh, himachal), `objects/` (vehicles/air/fighter-jet), `library/` (registry, wardrobe, channels, lineup), `camera/`, `check/`, `look/`, `tools/`, `map/` (**map-video engine**: satellite camera, overlays, Google Earth Studio project; a video with a `KIND` file `map` uses it) |
| `shorts/src/channels/<id>/` | One folder per real channel: `profile.ts` (MAIN kit + wardrobe), `BRIEF.md`, `assets/` (channel-only), `videos/` |
| `shorts/src/videos/` | Global example videos: `_template`, `00_cast_sheet`, `00_cast_himachal`, `01_example`, `02_ritty_register` (Ritty cash register short, v1), `03_rail_showcase` (rail kit v2), `04_himachal_showcase` (Himachal kit, `himachal` preset) |

Channels: `moneymetershow`, `aroundtricity`, `widecreators`, `fourthalphaprofile`. Their briefs are **DRAFTS** guessed from the
names (Instagram is blocked in the cloud sandbox) until the owner confirms them.

## Rules (from the owner)
- **Owner's workflow rules:**
  - Short answers, one question at a time.
  - **Never delete a version.** New renders and versions get new names (`_v1`, `_v2`…), and each video folder has a `VERSION` file.
  - **Numbers instead of opinions** when comparing versions; before/after always from the same moment.
  - **The owner is the final judge.**
- **Language:** English (code, file names and voice-over scripts in English). Exception (D56): a **Hinglish** voice-over when the
  owner asks for it (Roman captions, mixed-script TTS via `src/engine/tools/hinglish.py`; example `aroundtricity/01_city_human_body`).
  In the spoken line, Hindi words **and Indian names** are in Devanagari (चंडीगढ़, not Chandigarh: D61; **Tricity →
  ट्राई-सिटी**, said "trai-si-tee": D71).
- **Channel first:** for any new video, ask which channel it is for, unless the owner already said. Then read
  `channels/<id>/README.md` in the skill.
  - Use the channel's MAIN kit first. Take GLOBAL assets only when the story needs them.
  - Make the video with `npm run new-video -- <channel> <NN_name>`.
- **Render in the cloud sandbox, always** (the owner's choice), and only with `shorts/scripts/cloud_render.sh`. **Never** run
  `remotion render --concurrency>1` in one process: it garbles about 1 frame in 5 without a GPU.
- **Quality bar:** "really stunning by design", accurate to real proportions (model real objects at real size × 0.68), and crisp.
- **Don't break other components.** If a shared engine file changes, re-run the gates for **every** video and compare the counts.
- **Before any render:** `VIDEO=<id> npm run gates` must show `hard=0`.
- **Before any commit that touches assets or channels:** `npm run catalog` must PASS, then `bash scripts/sync_skill.sh`.
- **New assets** follow `global/ASSET_STANDARD.md`:
  - register them in `src/engine/library/registry.ts` with an honest `origin` (`original` | `kit-derived`);
  - put global ones in `src/engine/objects/<group>/<subgroup>/<name>/` or `src/engine/kits/<name>/`, and channel-only ones in
    `src/channels/<id>/assets/`;
  - use original designs only: no third-party logos, brands, real liveries or downloaded models.
- **Edit `shorts/`, never the skill's `code/` snapshot.** `sync_skill.sh` copies it over but doesn't delete files, so remove
  renamed or deleted files from `code/` yourself.
- **Ask first** before outward or irreversible changes: repo visibility (it is **public**), the default branch, pull requests.
  Never commit secrets or personal details: the repo is public.

## Commands (run in `shorts/`)
```bash
npm install
VIDEO=02_ritty_register npm run gates        # example video ids are plain; channel videos are <channel>/<NN_name>
VIDEO=aroundtricity/00_cast npm run gates
npm run catalog                              # validate registry + channels, regenerate the skill's CATALOG / channel pages
npm run new-channel -- <id> --area plain|himachal|global --name "Name" --url <link>
npm run new-video -- <channel> 01_my_story
bash scripts/cloud_render.sh <video id> out/<name>_v1.mp4 Preview lite 4     # 0 glitch frames expected
python3 src/engine/tools/sheet.py out/<name>.mp4 out/<name>_review 0.5      # contact sheets + motion report
python3 src/engine/tools/shotsheet.py out/<name>.mp4 src/<…>/videos/<id> <sheet>.jpg   # one frame per take
python3 src/engine/tools/moments.py out/<name>.mp4 7.0 26.1               # same-moment numbers (v1 vs v2)
bash scripts/sync_skill.sh                   # refresh the skill's code/ snapshot
bash scripts/install_kit.sh <other-project> [--personal] [--with-v1]
```
Chromium for the sandbox is at `/opt/pw-browsers/chromium`; pass `--gl=swangle`. Remotion compositions are `Preview`
(540×960) and `Video` (1080×1920). `REMOTION_LOOK=full` switches to the Full light (the default is Lite).

## Facts that save time
- **Scale:**
  - characters are 1.4 m tall (face centre ~1.09 m, chin 0.82 m) and stand at **y = 0**;
  - bars and counters ≈ 0.72 m, tables ≈ 0.58 m, or faces get hidden;
  - 1 unit = 1 m, y is up, the camera side is +z.
- **Story files:**
  - each video has `timeline.ts`, `stage.ts`, `takes.ts`, `set.tsx`, `look.ts`, `solids.ts`, `ENGINE`, `VERSION` and
    `tsconfig.json`, plus `channel.ts` in every channel video and template copy;
  - the older examples (`00_cast_sheet`, `01`, `02`, `03`) were made before channels, have no `channel.ts`, and use the plain cast;
  - `SHOT_START` is in **frames**; `SHOT_REAL` is in **seconds**.
- **Camera:**
  - `K(at, subjects, size, az, el, fov, opts)`;
  - subjects can be a character id, `prop:name`, `pt:x,y,z,r` or `arms:who`;
  - the hard gates are LOGIC, FLOOR, CAMIN, CAMFACE, CROP, OCCL and FGBLOCK;
  - FGBLOCK misfires on far extras near the camera plane: move the extra or change the angle.
- **Wardrobe:**
  - `channel.ts` calls `applyChannel('<id>')`, and **both** `stage.ts` and `set.tsx` import `./channel` first (the gates read
    `stage.ts`);
  - one style per video;
  - a new hat must be drawn in both `chars/charparts.ts` and `chars_full/charparts.ts`, and needs `HAT_TOP` / `HAT_W` in
    `camera/camera.ts` (a missing entry once rendered black frames).
- **`tsc`** shows existing JSX/R3F typing errors in the engine. Ignore them: Remotion bundles without type-checking.
- **`shorts/out/`** is gitignored. Renders exist only in the container that made them.
- **Voice + sound:**
  - ElevenLabs is reached through the proxy: send header `xi-api-key: proxy-injected`. **Never write the key anywhere.**
  - `/v1/text-to-speech/<voice>/with-timestamps` gives the alignment for `words.json`, then run `timeline.py`.
  - `/v1/sound-generation` makes SFX; `/v1/music` makes the bed.
  - Renders are silent; `python3 src/engine/tools/mix.py <cues.json> <mix.wav> --mux <silent.mp4> <final.mp4>` adds the sound
    (−14 LUFS). Example: `widecreators/01_jet_landed_itself/audio/`.
  - `voice_clear.py <stem prefix> <words.json>` = how far the voice stands above music + effects at every word (floor 7 dB, D99); `music_beats.py <file> [bpm]` = tempo, bars, key and loudness per beat, to cut a score from the channel's own music (both need scipy).
  - The owner's key of 25 December 2026 has no permission for `/v1/music` (401); voice, speech-to-text and sound effects work.
  - If a peak would pass −1.5 dBTP, `mix.py`'s loudness step lets the level drift (up to 1.3 dB): `aroundtricity/06_morni_teesri_jheel/audio/master_v1.py` makes stems and a constant-level master (C3.22).
- **Map videos (C2.10):** `MAP.look = 'clean'` for the polished overlays; a new voice on existing Earth Studio footage uses
  `ges.clock` + `contentClock` (no new export); `src/engine/tools/tighten.py` shortens a natural-speed voice's pauses.
- **Map videos (C3.1):** explainer overlay kinds `ripple`, `gauge`, `section`, `stamp`, `note` and route `arc` / `flow` / `caps`
  (`engine/map/extras.tsx`, sounds in `scripts/map_cues.ts`). When the owner sends their **own** Earth Studio project with
  their KML burned in, complement it (no second outline) and blank the KML file references in the committed `.esp` (D62).
- **Map videos (C3.4):** overlay kind `calendar` (a 12-month wheel with two owners, eased hand waypoints, a flag that flips at
  each change of owner, timed by `engine/map/calendar.ts`; example `widecreators/03_pheasant_island`); icons `flagFR`, `flagES`, `crown`, `ring`, `swords`.
- **Map videos (C3.5):** icon `football`; stamp `plate: true` (a cream backing) on busy imagery; region `dimTo` (lift a hook's dim
  when the camera pulls out); for US viewers use US units
  and dates on screen (D66). Check overlays on the footage with `map_trace_sheet.py`: first-guess points can sit on roofs.
- **Map videos (C3.6):** icons `dam`, `pump`, `filter`, `house`, `tap`, `well`; an unlabelled route passes the gates while any
  part of its line is on screen (D67); a long flight over hills plans every key over the terrain (`aimG` in
  `aroundtricity/03_water_journey/map.ts`); a number the owner gives that no source confirms is rounded to what every source
  supports, and the owner is told (D68).
- **Map videos (C3.7):** screen kinds `journey` (a progress bar whose stops light up) and `follow` (a follow card a finger taps;
  the handle from the channel's `profile.ts`), icons `canal`, `bell`, `pointer` (D70). Once the owner has rendered our `.esp`,
  set `keysIn: 'footage'` and never run `map_esp.ts` again: a voice change moves only `ges.clock` (D69).
- **Map shots for an edited video (C3.10):** one short `.esp` per shot from the video's `shots.ts`:
  `VIDEO=<channel>/<video> npx tsx scripts/map_shots.ts` (D72; example `aroundtricity/04_flower_colour_code`). `.esp` key times
  are frame / duration (D73). Hills or a glide to a small subject: the optional `ground`, `lead`, `ramp`, `focus` of a shot (D86; example
  `aroundtricity/06_morni_teesri_jheel`). Match a camera sheet's **widths**, keep the default 20° lens (D85). A valley or avenue that runs diagonally: `head` turns the whole shot upright (D101; example `aroundtricity/08_leisure_valley`).
- **Edited reels (C3.11):** `KIND` = `edit`: the video folder has its own `Root.tsx`, `Reel.tsx` and `check.ts` (gates run it).
  Render with `PUBLIC_DIR=public/ges/<name>` so only that footage is bundled; `VideoClean` = no captions (D74). Several map
  shots: `map_track.ts <shot>.jsx track_<shot>.json`. Example `aroundtricity/04_flower_colour_code` (its `README.md`).
- **A number or word as a 3D object** must read at thumbnail size (D116: a waterfall in front of the 9 made "190" read "100"). With `PUBLIC_DIR` the render scripts link the footage into the bundle, no second copy on the disk (D119).
- **Many stills of one video, fast (C3.23):** `VIDEO=<id> PUBLIC_DIR=… node scripts/stills.mjs <composition> <out dir> <frame | name=frame> …` (one bundle, four open browsers: 28 full-size stills in 14 s). `scripts/plan_pdf.mjs` turns such frames and a video's
  `plan/storyboard.json` into the storyboard PDF for the owner (example: 07_chandigarh_aisa_hota).
- **The owner's Blender server (C3.10):** a GPU server reached through MCP; rules in HANDOFF B22.1. A long render goes there as one job, because
  the cloud container can restart between turns (D84); set `cycles.denoising_use_gpu = True` (C3.21: 4 s less per 1080×1920 frame, same picture). Its address and token never go into this public repo (the token is `BLENDER_MCP_TOKEN` in the environment).
- **Blender (C3.9):** not installed, but `pip install bpy` in a venv gives Blender 5.3.1, headless. No GPU: per 1080×1920
  frame Workbench ~1 s, Cycles (CPU, 16 samples) ~22 s, EEVEE ~55 s (needs `VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json`).
  Details and options in HANDOFF B22.
- **Many locations in one video:** put them in zones ≥ 6 km apart and mount only the current shot's zone (D43; example
  `widecreators/01_jet_landed_itself/world.tsx`).
- **Git:** session 1 work is on `claude/determined-fermi-sv7xkc` (also the GitHub default branch); session 2 work is on
  `claude/modest-maxwell-0rmhhy`; session 3 work is on `claude/eager-faraday-obnjq9`.

## Open items (details in HANDOFF.md)
1. The owner to confirm the 4 channel briefs (topic, language, audience).
2. Master prompt Step 9 for the Ritty short: waiting for ~20 reference frames.
3. Owner's verdict on the **first real short** `widecreators/01_jet_landed_itself` **v2** (v1 kept) ("The jet that landed itself": ElevenLabs
   voice, SFX, music; `PSYCH.md` beat sheet), and on the Chandigarh kit (`env.chandigarh` v1.0, demo `aroundtricity/90_chandigarh_showcase`), the Himachal
   kit (`env.himachal` v1.0, demo `04_himachal_showcase`) and the fighter jet (`obj.fighter-jet` v1.1, demo
   `widecreators/90_fighter_jet_showcase` v4).
7. **Map short** `widecreators/02_whittier_one_building` **v3** is rendered on the owner's Google Earth Studio footage (1080×1920; v2 stand-in kept). The owner approved it (C2.7). The footage (2 GB) is gitignored in `shorts/public/ges/`, so it exists only in the container that downloaded it; `ges/track.json` (Earth Studio's camera) is committed.
8. **Hinglish map short** `aroundtricity/01_city_human_body` **v4** ("Chandigarh, a city drawn as a human body") is rendered on the owner's
   Earth Studio footage (1080×1920). The owner approved v3 apart from the name; in v4 the voice says चंडीगढ़ in Hindi (only the first sentence
   re-voiced; v3, v2 and v1 kept). It waits for the owner's check of the name. The footage (3.1 GB) is gitignored in
   `shorts/public/ges/chandigarh_v1/`. Inland cities need `ground` in `map.ts` (D59: Chandigarh ~380 m).
9. **Map short on the owner's own Earth Studio project** `aroundtricity/02_morni_twin_lakes` **v3** ("Morni Hills: do lakes, ek pahadi
   aur ek mystery", Hinglish, 56.8 s, 1080×1920; v3 = the owner's Sukhna Lake hook; v2 and v1 kept) waits for the owner's verdict. The footage (3.1 GB) is gitignored in
   `shorts/public/ges/morni_v1/`; ground 660 m.
10. **thetopquest-style map short** `widecreators/03_pheasant_island` **v5** ("The island that changes country every six months",
   English, Brian, 50.6 s, **for US viewers**: an American football field, US dates, D66) is rendered on the owner's Earth Studio
   footage (1080×1920; v4 and v1–v3 stand-in kept) and waits for the owner's verdict. The footage (2.9 GB) is gitignored in
   `shorts/public/ges/pheasant_v1/`. Its last line "Right now, it's French" is true only until 31 Jan 2027
   (D65: re-voice that sentence after then).
11. **Hinglish map short, the owner's story** `aroundtricity/03_water_journey` **v3** ("Chandigarh ke nal ka paani kahan se
   aata hai?": Bhakra Dam → Bhakra Main Line → Kajauli → Sector 39 → your tap; Rudra, 54.7 s, 1080×1920) is rendered on the
   owner's Earth Studio footage with a journey bar and the owner's Tricity follow CTA (a follow card showing @aroundtricity).
   The owner approved v2 apart from "Tricity"; v3 says "trai-si-tee" (D71) and waits for the owner's check (v2 and v1 kept). The footage (2.8 GB) is gitignored in
   `shorts/public/ges/water_v1/`. The network line says "1,000 se bhi zyada" (the owner's 1,100 km was not found in a
   source, D68).
12. **Flower colour code** `aroundtricity/04_flower_colour_code` ("Chandigarh ka flower colour code", Hinglish, Rudra, 45 s, 1080×1920):
   the owner's Earth Studio renders + three CC BY flower photos + a Blender miniature market street (HANDOFF B24). **v1** (final and
   clean version) is rendered and waits for the owner's verdict (`REPORT.md`). `KIND` = `edit`; the footage and model frames (gitignored) are in `shorts/public/ges/flower_v1/`; the `.esp` files
   are frozen. Nothing is drawn on Sector 16's market road (confirmed later, C3.13: its central street). The photo credits in `POST_CAPTION.md` must go into the post.
13. **Chandigarh ke 8 ped** `aroundtricity/05_chandigarh_8_ped` (90 s, Hinglish, HANDOFF B26) **v3** ("Kya aapko pata hai?", then sector by sector with
   new facts, a follow card at the end; v2 and v1 are kept). The final and the clean version are rendered (1,286 model frames on the
   owner's GPU server) and wait for the owner's verdict (`REPORT.md`). **No credit text on the picture** except a small "Airbus" beside the Google Earth logo (D82, D83): one of the two captions in `POST_CAPTION.md` must go into every post. Footage, photos and
   model frames are gitignored in `shorts/public/ges/trees_v1/`.
14. **Morni Hills ki teesri jheel** `aroundtricity/06_morni_teesri_jheel` (Hinglish Reel about Sherla Taal, 56 s story + 5 s follow card, HANDOFF B27, B28): **v1** is rendered (final, clean, exact 56 s, project
   ZIP; 807 model frames on the owner's GPU server) and waits for the owner's verdict (`REPORT.md`). The `.esp` files are frozen. Footage, the kit's pictures and model frames are gitignored in
   `shorts/public/ges/sherla_v1/`; one of the two captions in `POST_CAPTION.md` must go into every post.
15. **Chandigarh aisa hota?** `aroundtricity/07_chandigarh_aisa_hota` (58 s Hinglish Reel + 5 s follow card, the first plan of 1950 against today's grid, HANDOFF B29): **v1** is rendered (final, exact 58 s, both clean, project ZIP; 1,534 model frames on
   the owner's GPU server, approved music) and waits for the owner's verdict (`REPORT.md`). The `.esp` files are frozen. Footage, photo and model frames are gitignored in `shorts/public/ges/aisa_v1/`; the caption in `POST_CAPTION.md` must go into every post.
   Labels ("3D illustration", "Kalpana", "Dramatisation") stay on the picture in every version; gold = plan B (curves), mint = plan A (grid), never swapped.
16. **Chandigarh ke gardens ka 8 km connection** `aroundtricity/08_leisure_valley` (58 s Hinglish Reel + 5 s follow card, the owner's Leisure Valley kit, HANDOFF B30, B31): **v1** is rendered (final, exact 58 s, both clean, project ZIP; 1,318 model frames on the owner's GPU server) and kept.
   **v2** (the owner's wish: the 3D valley less deep, `VALLEY_DEPTH` .42, D113) is rendered the same way and waits for the owner's verdict (`REPORT.md`). Open: yes or no to the music (all four videos exist with the proposal and as `_nomusic`). The `.esp` files are frozen. Footage, kit pictures and model frames are gitignored in `shorts/public/ges/valley_v2/` (v1's in `valley_v1/`); the caption in `POST_CAPTION.md` must go into every post. Labels and "Gehraai badha kar dikhayi" stay on the picture in every version.
   The hook must not name the answer (valley, 8 km). Never call the 8 km one continuous footpath, a canal or a river that always flows; the green belt starts in Sector 1, the N-Choe near Sector 3.
17. **Sukhna Lake, 190 baandh?** `aroundtricity/09_sukhna_190` (62 s Hinglish Reel + 5 s follow card, the owner's kit, HANDOFF B32–B38): **v1** is rendered (final, exact 62 s, both clean, project ZIP; 1,426 model frames on the owner's GPU server; drafts v1 to v3 kept) and is kept. Mud-wave opening that the number 190 stops, a real-looking 3D lake (35 % less deep than in the drafts: `DEEP` .65 in two scenes, D125), the lake's computed catchment with 190 marks, 3D pins on 13 real dams, four with published names, drawn from the tracked camera. **v2** = a clearer opening (`blender/build_hook_v3.py`, D126), rendered the same way (final, exact 62 s, both clean, project ZIP) and kept. **v3** = v2 with the voice repaired (a cut had torn "jaata / hai" apart, D127): only the clean 67 s file was asked for and delivered; the owner approved the music (C3.46), so it is the final file (`REPORT.md`). The captioned, 62 s and `_nomusic` files still have v2's sound: re-make one before it is posted. The `.esp` files are frozen. Footage, kit pictures and model frames are gitignored in `shorts/public/ges/sukhna_v1/`; the caption in `POST_CAPTION.md` must go into every post.
   190 = silt-retention dams, more than 200 = check dams, always apart; the pins (13 dam walls seen in the frames, `places.ts`) are never "some of the 190"; the 190 marks in the 3D area are a count and keep their label (D122); 34 % is storage capacity 1958 to 1988, not today's water. Labels ("3D illustration", "AI illustration", photo dates) stay on the picture in every version.
18. **Rose Garden se PCA Stadium tak?** `aroundtricity/10_rose_to_pca` (50 s Hinglish Reel + 5 s follow card, the owner's kit, HANDOFF B39, B40): **v1** is rendered (final, exact 50 s, both clean, all four also `_nomusic`, project ZIP; 784 model frames on the owner's GPU server) and waits for the owner's verdict and their yes or no to the music (`REPORT.md`). It has a 3D hook (a drop from a rose, "RUKO!", HINT: the stadium inside the drop, then a "?" that is answered only at the Ghaggar, D129). A changed 3D scene goes into a new folder (D130); count the frames after a server job, "finished" is no proof (D131). The `.esp` files are frozen; never change `ges/kit/`. Footage and model frames are gitignored in `shorts/public/ges/rosepca_v1/`; the caption in `POST_CAPTION.md` must go into every post.
   A `.esp` opens at the height its own scale gives, whatever a sheet says (D128). Always "Mohali, Phase 9" with the stadium's name; the channel passes **beside** it (64 m); 70 km is the whole channel; no channel line or junction pin on the real maps; no clean blue water (official papers call it a drain). Labels ("3D illustration") stay on the picture in every version. Never commit the kit's `00_START_HERE.md` or tracker (viewer statistics).
19. **Dhanas Lake: ye kya tair raha hai?** `aroundtricity/11_dhanas_lake` (Hinglish Reel, 60 s with its 3D follow scene, 54.7 s without, the owner's kit, HANDOFF B41–B43): both hooks are approved; the **whole reel** exists as a moving draft **v2** (half size, stand-in maps, all 3D scenes, sound; the owner approved the music, C3.55). New in v2, wished by the owner before the full render: a **second secret** after the fish hint (15 houses, a padlock that opens at 45.9 s, D138) and a **follow and subscribe scene in 3D** (D139). The full-size 3D render is complete (1,499 frames in `model_v1`, all compared with the approved draft: D142, C3.57). **v1** is rendered (60 s, captioned, approved music; C3.58). By the owner's decision (1 January 2027) it has **no Google Earth renders**: its maps are made from free Sentinel-2 pictures and our 3D model (`ges/standin_s2/`, D143). The 54.7 s, clean versions, cover, `REPORT.md` and project ZIP are made when the owner asks. **v2, the short one "Raaz" (35.2 s), is being made** (`v2/README.md`): the owner was not happy with v1's effect, refused the lightning hook (no regional touch, no suspense to the end) and gave the line of the new one (C3.61): a lake in Chandigarh you may never have heard of makes electricity, not from a dam, not from a power house. **One question until frame 828: no word and no picture before it may name or show the solar panels** (D145; gates in `v2/check.ts`). Ready: voice (`voice_raaz_b`), captions, the whole edit with stand-in maps, sound, gates, post caption, and the new 3D opening as a scene file (`blender/build_raaz.py`: a sign of light bulbs CHANDIGARH in three scripts, power cut, lightning out of the lake, a dam and a power house struck out, a golden "?"). The dawn pictures before the answer get a bank of mist (`v2/mist.py`, D146). **Shown to the owner as a moving draft** (`shorts/out/dhanas_raaz_draft_v1.mp4`, C3.62, C3.63): the opening is only a **sketch** in it (`blender/sketch_raaz.py`), because the GPU server was busy with another project on 2 January 2027. **The owner approved the hook** ("Hook is good", C3.64). Next: test stills of the opening on the GPU server (still busy with another project on 2 January 2027, 13:53 UTC), shown to the owner, then the full-size render (R 0–322, L 0–91); all other full-size pictures are in place (`model_v2`). The two Earth Studio flights of C3.59 stay valid (`v2/ges/`, 330 pictures); the owner's exports are awaited. All outdoor 3D scenes are built from one world, `blender/lake.py` (D134); the ending is built in the frames before 0, so the loop has no jump (D135); scenes behind the second secret keep their first file numbers (`LATER`, D140). Footage, stand-in maps and model frames are gitignored in `shorts/public/ges/dhanas_v1/`.
   500 kilowatt is the peak capacity; power and credits in the past tense; never "the fish were saved", "North India's largest", a saved sum or a pin on a building; the 14 + 1 buildings are confirmed in the government's presentation, about 200 fish died in August 2019 for lack of oxygen (`facts.md`, said in line 8, which is new since the approval of the hooks). 200 fish, 14 + 1 houses and 15 bills are true counts in the 3D scenes; houses and bill are symbols. Labels ("AI + 3D VISUAL", "· symbolic") stay on the picture in every version. A new `.esp` corrects Earth Studio's latitude scale (D132).
6. The owner should rotate the ElevenLabs key pasted in chat (stored only as the environment's network secret).
4. Previews for 7 assets.
5. Repo visibility and default branch decisions (owner's).

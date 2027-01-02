# Map-based videos: handover (complete context and history)

> - **Written:** 2026-12-17, at the close of session 2 (entry C2.12 in `HANDOFF.md`), branch `claude/modest-maxwell-0rmhhy`,
>   last work commit `0290735`.
> - **What this file is:** the whole story of the **map-based geography shorts** in one place: what they are, how they are
>   made, every decision and why, every version with its numbers, what is open, and how to start the next one. It is
>   self-contained: a new Claude Code session (or a person) can continue the map videos from this file alone.
> - **How it relates to `HANDOFF.md`:** `HANDOFF.md` stays the living history of the **whole** project (3D shorts, kits,
>   channels, and maps). Its map parts are B16–B18, D49–D61 and C2.1–C2.11; this file gathers and explains them. If the two
>   ever disagree, the newer entry wins; record the correction in both.
> - **Updated:** 2026-12-19, session 3 (entry C3.1, branch `claude/eager-faraday-obnjq9`): the third map video,
>   `aroundtricity/02_morni_twin_lakes` (§11A), new explainer overlay kinds (§7), decisions D62–D64.
>   Then C3.4: the fourth, `widecreators/03_pheasant_island` (§11B, stand-in v3 + `.esp`, waiting for the owner's Earth
>   Studio render), the `calendar` overlay kind (§7), D65. Then C3.5 (2026-12-20): the owner's footage → Pheasant v4 for US
>   viewers (§11B), D66. Then C3.6 (2026-12-21): the fifth, `aroundtricity/03_water_journey` (§11C, the owner's story; facts,
>   Rudra voice, our camera and the `.esp`; waiting for the owner's Earth Studio render), 6 icons and the unlabelled-route gate
>   rule (§7), D67–D68. Then C3.7 (2026-12-21): the owner's footage → water journey **v2** (§11C): the new kinds `journey` and
>   `follow` and `keysIn` (§7), a new Tricity follow CTA in the voice, D69–D70. Then C3.8: v3, "Tricity" said "trai-si-tee"
>   (ट्राई-सिटी, chosen by formant measurement), D71. Then C3.10–C3.19: two edited reels with short map shots (§11D, §11E), D72–D84.
>   Then C3.20 (2026-12-23): four camera projects for the Sherla Taal reel, `aroundtricity/06_morni_teesri_jheel` (§11F), D85–D88.
>   Then C3.21: the owner's renders → the whole reel as a timing draft (§11F), D89–D92. Then C3.22: v1 finished.
>   Then C3.23 (2026-12-25): "Chandigarh aisa hota?", `aroundtricity/07_chandigarh_aisa_hota` (§11G): two camera projects and a 3D world that takes over from the map, D93–D97. In C3.24 the owner's two renders arrived and drive the edit; the full 3D render started. In C3.25 Rudra's voice and all sounds came in; the owner approved the music (C3.26). In C3.27 v1 was finished and delivered, D100.
>   Then C3.28 (2026-12-26): the Leisure Valley reel, `aroundtricity/08_leisure_valley` (§11H): four camera projects with a turned camera, D101–D103. In C3.29 the owner's four renders were checked and put into the edit; voice, 3D scenes and sound run as a moving draft, D104–D107. C3.30: a new hook, one 3D shot that ends on map 01's own camera (draft v2), D108–D110.
>   Then C3.35 to C3.37 (2026-12-29): the Sukhna 190 reel, `aroundtricity/09_sukhna_190` (§11I): the owner's four supplied camera projects checked and corrected in copies (D114, D115), their renders checked, icons drawn from the tracked camera, a moving draft (D116–D119), then 3D pins on 13 real dams (C3.38, D120, D121), then the lake's catchment and three new 3D scenes (C3.39, D122–D124), then the 3D lake 35 % less deep and the owner's yes to the full-size 3D render (C3.40, D125), done in C3.41; **v1 finished** in C3.42.
>   Then C3.47 (2026-12-30): the Rose Garden to PCA Stadium reel, `aroundtricity/10_rose_to_pca` (§11J): five supplied camera projects checked, E01 corrected in a copy, D128.
>   Then C3.48 (2026-12-30): the reel itself on the owner's five map renders, 3D hook with a hint, drops as icons on the maps, draft v1 (§11J), D129, D130.
>   Then C3.49 (2026-12-31): v1 of that reel rendered (55 s, 50 s, both clean, with and without music), D131.
>   Then C3.50 (2026-12-31): the Dhanas Lake reel, `aroundtricity/11_dhanas_lake` (§11K): three new camera projects, both hooks as moving drafts, D132, D133. Then C3.52 (same day): both hooks approved, the whole reel as a moving draft. Then C3.53: draft v2 with a second secret and a 3D follow scene (60 s), D138–D140. Then C3.54 to C3.57: the full-size 3D render, 1,499 frames, complete and checked (D141, D142). Then C3.58: v1 on maps made from Sentinel-2 only, no Google Earth (D143).
> - **Keeping it current:** if map work continues, add a session entry in §16 (same template as `HANDOFF.md` Part C),
>   rewrite §2–§4 so they are true, and mirror the entry in `HANDOFF.md`.

---

## Contents
1. What the map videos are
2. Status at a glance
3. Open items and next steps
4. What is not in git (and how to get it back)
5. How a map video is made (the pipeline)
6. The owner's part: Google Earth Studio
7. The map engine (files and features)
8. Tools and commands
9. Services, accounts and costs
10. Video 1: Whittier, Alaska (`widecreators/02_whittier_one_building`)
11. Video 2: Chandigarh as a human body (`aroundtricity/01_city_human_body`)
11A. Video 3: Morni Hills twin lakes (`aroundtricity/02_morni_twin_lakes`)
11B. Video 4: Pheasant Island (`widecreators/03_pheasant_island`)
11C. Video 5: Chandigarh's drinking water journey (`aroundtricity/03_water_journey`)
11D. Video 6: Chandigarh ka flower colour code (`aroundtricity/04_flower_colour_code`)
11E. Video 7: Chandigarh ke 8 ped (`aroundtricity/05_chandigarh_8_ped`)
11F. Video 8: Morni Hills ki teesri jheel (`aroundtricity/06_morni_teesri_jheel`)
11G. Video 9: Chandigarh aisa hota? (`aroundtricity/07_chandigarh_aisa_hota`)
11H. Video 10: Chandigarh ke gardens ka 8 km connection (`aroundtricity/08_leisure_valley`)
11I. Video 11: Sukhna Lake, 190 baandh? (`aroundtricity/09_sukhna_190`)
11J. Video 12: Rose Garden se PCA Stadium tak? (`aroundtricity/10_rose_to_pca`)
11K. Video 13: Dhanas Lake, ye kya tair raha hai? (`aroundtricity/11_dhanas_lake`)
12. Decisions D49–D103
13. Errors met and their fixes
14. Numbers log
15. Research and topic shortlists
16. History: session log C2.1–C2.12, C3.1–C3.28
17. Rules that apply to map videos
18. Checklist for the next map video

---

## 1. What the map videos are

- **The format:** satellite-imagery geography shorts (YouTube Shorts, Instagram Reels, TikTok), inspired by the
  Instagram / YouTube channel `thetopquest`: one continuous satellite camera that dives from a wide view onto a place,
  glowing region outlines traced on real borders, pins and labels, word-by-word captions, big title slams, counters,
  icons, a voice-over and a music bed.
- **Our rule (D49):** the same *format* with **our own stories, scripts, voices and original graphics**. We never copy
  their videos one for one (copyright, reused-content rules, and the project's original-designs rule). No frames of
  theirs are stored in this public repo.
- **The route chosen by the owner (C2.3):**
  - **Google Earth Studio** (GES) for the imagery and camera: free, and online entertainment use is allowed with its
    on-screen attribution;
  - **ElevenLabs** for the voice, music and sound effects;
  - our **Remotion map engine** for overlays, captions and the final render.
- **The split of work:**
  - Claude: facts, script, voice, camera plan, the `.esp` project, overlays, render, mix.
  - The owner: about 10 minutes in Earth Studio (import, render, upload the zip).
- **Videos made so far:** three. Whittier (English, widecreators) is approved. Chandigarh (Hinglish, aroundtricity) is at v4,
  waiting for the owner's check of one word. Morni Hills twin lakes (Hinglish, aroundtricity, the owner's own Earth Studio
  camera) is at v3 (the owner's Sukhna Lake hook), waiting for the owner's verdict.

## 2. Status at a glance

| Video | Channel | Language | Current version | State |
|---|---|---|---|---|
| **"The town that lives in one building"** `widecreators/02_whittier_one_building` | widecreators (global) | English (voice "Brian") | **v3** on the owner's Earth Studio footage, 1080×1920, 1,804 frames (60.1 s), classic look | **Approved by the owner** (C2.7: "Yes" to "Does v3 hold you to the end?") |
| **"Chandigarh, a city drawn as a human body"** `aroundtricity/01_city_human_body` | aroundtricity (Chandigarh / Tricity) | Hinglish (voice "Rudra") | **v4**, 1080×1920, 1,896 frames (63.2 s), clean look | The owner said v3 is fine apart from how the voice said "Chandigarh". v4 says चंडीगढ़ ("Chun-dee-garh"). **Waiting for the owner's answer to "Does चंडीगढ़ sound right now?"** |
| **"Morni Hills: do lakes, ek pahadi aur ek mystery"** `aroundtricity/02_morni_twin_lakes` | aroundtricity | Hinglish (voice "Rudra") | **v3** on the **owner's own** Earth Studio project and footage (their KML burned in), 1080×1920, 1,705 frames (56.8 s), clean look + explainer overlays; v3 = the owner's Sukhna Lake hook (C3.2) | **Waiting for the owner's answer to "Does the new hook work for you?"** |
| **"The island that changes country every six months"** `widecreators/03_pheasant_island` | widecreators (global), **for US viewers** | English (voice "Brian") | **v5 on the owner's Earth Studio footage**, 1080×1920, 1,519 frames (50.6 s), clean look, a calendar wheel, an American football field (D66) | **Waiting for the owner's answer to "Does v5 hold you to the end?"** "Right now, it's French" holds until 31 Jan 2027 (D65) |
| **"Chandigarh ke nal ka paani kahan se aata hai?"** `aroundtricity/03_water_journey` | aroundtricity (assumed in C3.6; the owner's CTA "about our tricity" fits it) | Hinglish (voice "Rudra") | **v3** (C3.8): v2 with "Tricity" said "trai-si-tee"; 54.66 s, 0 glitch, −14.0 LUFS. **v2** (C3.7, approved apart from that word): on the owner's footage, a journey bar, a follow card with a tap, the owner's CTA in the voice, music + SFX; v1 (planned, never rendered) kept | **Waiting for the owner's check of the word** (*"Does Tricity sound right now?"*); the card's handle @aroundtricity |
| **"Morni Hills ki teesri jheel"** `aroundtricity/06_morni_teesri_jheel` (an edited reel, 56 s) | aroundtricity | Hinglish | **v1 finished** (C3.22): 61 s with the follow card, a clean version and the exact 56 s version (§11F) | **Waiting for the owner's verdict** |
| **"Chandigarh aisa hota?"** `aroundtricity/07_chandigarh_aisa_hota` (an edited reel, 58 s) | aroundtricity | Hinglish | **v1 rendered** (C3.27): final, exact 58 s, both clean, project ZIP (§11G) | **The owner's verdict** |
| **"Chandigarh ke gardens ka 8 km connection"** `aroundtricity/08_leisure_valley` (an edited reel, 58 s) | aroundtricity | Hinglish | **v2 rendered** (C3.34, a gentler 3D valley; v1 kept): final, exact 58 s, both clean, project ZIP (§11H) | The owner's verdict; yes or no to the music |
| **"Sukhna Lake, 190 baandh?"** `aroundtricity/09_sukhna_190` (an edited reel, 62 s) | aroundtricity | Hinglish | **v3** (C3.45): the voice repaired at 34–39 s, clean file delivered. **v2** (C3.44): a clearer 3D opening; the map shots did not change. **v1** is kept (C3.42). music approved (C3.46), v3 clean is the final file |
| **"Rose Garden se PCA Stadium tak?"** `aroundtricity/10_rose_to_pca` (an edited reel, 50 s + 5 s follow card) | aroundtricity | Hinglish | **v1** rendered (C3.49) on the owner's five map renders; waits for the owner's verdict and their yes or no to the music |
| **"Dhanas Lake: ye kya tair raha hai?"** `aroundtricity/11_dhanas_lake` (an edited reel, 60 s with its 3D follow scene) | aroundtricity | Hinglish | **v1** rendered (C3.58) on maps made from Sentinel-2 and our 3D model, no Google Earth renders (the owner's decision, D143); a 34 s **v2** with two tilted Earth Studio flights waits for the owner's exports (C3.59, D144) |

All versions are kept:
- Whittier v1, v2 (stand-in map) and v3;
- Chandigarh v1 (stand-in), v2, v3 and v4;
- Morni v1, v2 and v3;
- Pheasant Island v1, v2, v3 (stand-in), v4 and v5 (footage).

Each video folder has a `VERSION` file (Whittier `v3`, Chandigarh `v4`, Morni `v3`, Pheasant `v5`, water journey `v3`; older renders are kept in `out/`).

**Checks at close:**
- Map gates: Whittier hard 0 / warnings 1; Chandigarh hard 0 / warnings 1. In both, the warning is one `EST` coordinate.
  Morni hard 0 / warnings 0. Pheasant hard 0 / warnings 0. Water journey hard 0 / warnings 1 (4 `EST` points: symbols and ground guesses, checked on the footage). (In a container without a video's footage, its gates add one hard "Earth Studio frame
  missing": expected, see §4.)
- The 13 other videos of the repo are unchanged (75, 18, 22, 2, 8, 0 × 8); re-run after C3.4's, C3.5's and C3.6's engine changes.
- Catalogue: PASS (30 assets, 4 channels, 0 errors, 11 warnings).

## 3. Open items and next steps

**Waiting on the owner:**
1. **Chandigarh v4:** does चंडीगढ़ sound right now? A before/after clip (`out/chandigarh_name_v3_vs_v4.mp3`: v3, v4, v3,
   v4) was sent with the video.
   - If yes: v4 is final.
   - If not: ask what still sounds wrong, then try another of the 6 first-sentence takes (§11.6; the takes were scratch
     files, so make new ones the same way) or a few new takes. Splice it the same way and re-render (about 10 minutes of
     machine time).
2. **Next map topic and channel.** *(C3.4: the owner picked Pheasant Island from the C3.3 list; see 5.)* The shortlists are in §15. The recommended next one for aroundtricity is
   **"Chandigarh, Mohali, Panchkula & Tricity: what's the difference?"** (their best pattern, 10M views, and the channel's own
   name). One Earth Studio project covers all three cities.
3. **Rotate the ElevenLabs key.** It was pasted in chat on 12-15 and is stored only as the environment's network secret.
   Rotate it in ElevenLabs, then update the secret in the environment settings.
4. **Morni twin lakes v3** (C3.2, the owner's Sukhna Lake hook): "Does the new hook work for you?" (v2's question was "Does v2 hold you to the end?") The owner's plan had real lake photos at 11–19 s; none with a
   usable licence were found, so the Earth Studio close-up is used. If the owner sends their own photos, add them (a `photo`
   overlay item would be new engine work).

5. **Pheasant Island v5** (C3.5, on the owner's footage, for US viewers; v4 kept): "Does v5 hold you to the end?"
   *(done in C3.5: the steps below)* (C3.4): render `ges/pheasant_island_v1.esp` in Earth Studio (steps in the video's `ges/README.md`:
   1080×1920, 30 fps, attribution, 3D tracking data), upload the zip, share the link; and the verdict on the stand-in preview
   `pheasant_island_v3.mp4`. Then: frames → `public/ges/pheasant_v1/`, `map_track.ts`, re-trace the 4 `EST` points, check the
   outlines, `ges_motion.py`, gates, render, mix, v4. **Date:** "Right now, it's French" is true only until 31 Jan 2027; after
   that, re-voice the last sentence ("Right now, it's Spanish. On August first, it changes country again.") first (D65).
6. **Water journey v3** (C3.8): the owner approved v2 apart from "Tricity"; v3 says "trai-si-tee". Wait for *"Does Tricity
   sound right now?"* The follow card shows
   @aroundtricity (from the channel's `profile.ts`; one field in `map.ts` if the real handle differs). The network line says
   "1,000 kilometre se bhi zyada" (D68): a source for 1,100 km → re-voice that sentence. Never run `map_esp.ts` on it (D69).
   *(C3.6 version, done: render the `.esp`, share the zip, frames, track, re-trace, music + SFX, render, mix, v2.)*

7. **Sherla Taal** (C3.22, §11F): the owner's verdict on v1. The four `.esp` are rendered and frozen; changes become v2.
8. **Chandigarh aisa hota?** (C3.27, §11G): v1 is delivered; the owner's verdict.
9. **Leisure Valley** (C3.28, §11H): the owner tests `01_Rose.esp`, renders four projects, sends four ZIPs; then voice, 3D and edit.

**Possible follow-ups (only if the owner asks):**
- **Whittier: a real Buckner Building shot.** v3 holds frame 930 and pushes in instead. The fix:
  - correct `BUCKNER_V2` → `BUCKNER` in the keys;
  - write a segment-only `.esp`, and have the owner render those ~250 frames;
  - splice them in. The engine has no support for spliced footage segments yet.
- **Chandigarh: a real Open Hand close-up.** v2–v4 hold frame 718 and push in, because the planned dive went under the
  terrain.
  - The fix is a segment re-render with keys planned above the ground (~380 m).
  - Earth Studio's imagery here is flat, so very low shots stay soft.
- **Chandigarh: trace the Sector 22 walking path** (still `EST`) on the footage.
- **Later engine work:**
  - footage segment splicing;
  - promote the clean look to the default for new map videos (keep `classic` for Whittier);
  - a flat-map style switch (as in their videos).

## 4. What is not in git (and how to get it back)

The cloud container is temporary. When it is reclaimed, these are lost; everything else is committed.

| What | Where it was | Why not in git | How to restore |
|---|---|---|---|
| Earth Studio frames, Whittier | `shorts/public/ges/whittier_v2/` (1,805 JPEGs, ~2.1 GB zip) | Size, and the imagery licence (public repo) | The owner's Drive zip (link given in chat, not stored here because the repo is public). Unzip the frames into that folder. `ges/track.json` is committed. |
| Earth Studio frames, Chandigarh | `shorts/public/ges/chandigarh_v1/` (1,733 JPEGs, ~3.1 GB zip) | Same | The owner's Drive zip; unzip into that folder. `ges/track.json` and `ges/motion.json` are committed. |
| Earth Studio frames, Morni | `shorts/public/ges/morni_v1/` (1,741 JPEGs, ~3.1 GB zip; the owner's own project) | Same | The owner's Drive zip; unzip the `.jpeg` frames into that folder. `ges/track.json`, `ges/motion.json` and the owner's `.esp` (KML references blanked) are committed. |
| Earth Studio frames, Pheasant Island | `shorts/public/ges/pheasant_v1/` (1,520 JPEGs, ~2.9 GB zip) | Same | The owner's Drive zip (C3.5); unzip the `footage/*.jpeg` frames into that folder. `ges/track.json` and `ges/motion.json` are committed. |
| Earth Studio frames and model frames of the edited reels | `shorts/public/ges/flower_v1/`, `shorts/public/ges/trees_v1/`, `shorts/public/ges/sherla_v1/` | Same | The owner's Drive ZIPs; the tracks (`ges/track_*.json`) are committed. |
| Renders | `shorts/out/` (gitignored), e.g. `city_human_body_v4.mp4`, `whittier_one_building_v3.mp4`, review sheets, drafts | Size; renders are rebuilt from code | The owner already has the delivered finals. To rebuild: restore the frames, then `bash scripts/cloud_render.sh <id> out/<name>_vN_silent.mp4 Video lite 4`, `map_cues.ts`, `mix.py` (§8). The same code and frames give the same video. |
| Scratch files | `/tmp/claude-0/.../scratchpad/` (voice candidates, stills, measurements) | Temporary | The chosen takes are committed in each video's `audio/` folder. |

The download needs `drive.google.com` and `drive.usercontent.google.com` in the environment's allowed hosts. They are
already allowed (§9).

## 5. How a map video is made (the pipeline)

The steps below are the ones used for both videos. The skill reference
`.claude/skills/catchmycash-shorts-kit/references/09_MAP_VIDEOS.md` has the same steps, kept short.

1. **Channel and topic.** Ask which channel (channel-first rule), then pick a topic from §15 or a new one. Make the folder
   with `npm run new-video -- <channel> <NN_name>`, add a `KIND` file containing `map`, and remove the 3D story files the map
   engine does not use.
2. **Facts:** write `facts.md`, one row per claim with its sources.
   - Coordinates for each place; mark guesses `EST`.
   - Drop weakly sourced claims and say a range when sources differ (e.g. "1,500 se zyada" when sources say 1,600).
3. **Script.**
   - **English:** `script.txt` with `[beat]` markers.
   - **Hinglish (D56, D61):** `script_pairs.txt`, one block per beat with three lines: `[beat]`, the Roman caption line, and
     the spoken line. In the spoken line, Hindi words **and Indian names** are in Devanagari and English words are in Latin.
     The two lines match token for token, and `_` joins several spoken words into one caption token (`1951` ↔
     `nineteen_fifty-one`).
     Then run `python3 src/engine/tools/hinglish.py build script_pairs.txt <video dir>`, which writes `script.txt` and
     `audio/tts_text.txt`.
   - A `PSYCH.md` beat sheet records why each beat holds attention (D40).
4. **Voice** (ElevenLabs, §9):
   - Use `/v1/text-to-speech/<voice>/with-timestamps` to get the character alignment.
   - Choose the voice by **measurement**, not taste (D60): sample takes of the first beats, then compare pitch range,
     clarity (HNR), brightness and sibilance, and run a speech-to-text check.
   - Take it at a natural speed (1.1–1.15). Then `src/engine/tools/tighten.py` caps the pauses and runs a light voice chain
     to −16 LUFS.
   - Hinglish: `hinglish.py words` turns the alignment into `words.json` with Roman words and spoken times.
5. **Timeline:** `python3 src/engine/tools/timeline.py script.txt audio/words.json audio/voice.wav timeline.ts` writes
   `WORDS`, `CAPS`, `SHOT_REAL` and `END_REAL`.
6. **Places:** real outlines from **OpenStreetMap** (Nominatim polygons, 3 s between requests, simplified to ~4 m) go into
   the video's `places.ts` (D57). Credit "© OpenStreetMap contributors". Water and coastlines get a pin + icon until they
   can be traced on the footage.
7. **Story file `map.ts`:**
   - **Camera keys:** `aim(t, [lon, lat], range_m, heading, tilt)`. Plan with **fovV 20** (Earth Studio's lens at 1080×1920):
     the ground view is ≈ 0.3527 × altitude high and ≈ 0.1984 × altitude wide.
   - **City heading:** a grid city may turn every shot to its own heading (Chandigarh 56°, D58).
   - **Overlay times** come from spoken words: `w('word')` (D53). A new voice take then re-times every graphic and sound.
   - **Overlay kinds:** `region`, `route` (+ `movers`), `pin`, `label`, `icon`, `chips`, `title`, `year`, `counter`,
     `people`, `tag`, `sign`, `night` (§7).
   - **Inland places:** set `ground` (D59).
   - **Look:** choose `look: 'clean'` (D60) and a music `bed`.
8. **Gates:** `VIDEO=<id> npm run gates` runs `src/engine/map/check.ts`. It must show `hard=0` before any render.
   - Hard failures: key order, an overlay's anchor off screen while it shows (including sign and chip widths), and missing
     Earth Studio frames.
   - When the camera leaves an overlay, end the overlay first, or give a big region a `labelAt` inside the frame.
9. **Stand-in preview** (D52): before the footage exists, `cloud_render.sh` renders everything on a STAND-IN map (Natural
   Earth 1:10m, plus OSM streets and areas for a city). The owner judges timing, voice and graphics on it.
10. **Earth Studio project:** `VIDEO=<id> npx tsx scripts/map_esp.ts` writes `ges/<title>.esp`, with keys every 2 frames that follow our
    easing exactly (D51). Send it with `ges/README.md` (the owner's steps, §6).
11. **With the footage:**
    1. Put the frames in `public/ges/<dir>/` and set `MAP.ges`.
    2. `VIDEO=<id> npx tsx scripts/map_track.ts <export>.jsx` writes `ges/track.json`, Earth Studio's own camera per frame (D54).
    3. Re-trace every `EST` on the frames:
       - `python3 src/engine/tools/map_trace_sheet.py <id> out.jpg <frame> --grid --all` draws the overlays on a frame;
       - `VIDEO=<id> npx tsx scripts/map_trace.ts <frame> x,y` turns a pixel into [lon, lat].
    4. Fit the ground height inland (D59).
    5. Fix any missed place with a `retime` segment (D55).
12. **A new voice on old footage** (D60), without a new export:
    - `ges.clock` holds anchor pairs [new word time, old word time];
    - `contentClock(anchors, motion)` puts the stretch on slow frames; fast flies play at 1× with whole frames;
    - `ges.motion` comes from `src/engine/tools/ges_motion.py`.
13. **Render:** `bash scripts/cloud_render.sh <id> out/<name>_vN_silent.mp4 Video lite 4` (4 processes, concurrency 1 each).
    It must report **0 glitch frames**.
14. **Sound:**
    - `VIDEO=<id> npx tsx scripts/map_cues.ts` places the SFX from the overlay and camera timings and writes
      `audio/cues.json`. Keep a copy as `cues_vN.json`.
    - Then `python3 src/engine/tools/mix.py audio/cues.json out/<name>_vN_mix.wav --mux <silent.mp4> out/<name>_vN.mp4`
      mixes the voice, the ducked bed and the SFX, at −14 LUFS and −1.5 dBTP.
15. **Review with numbers:**
    - `sheet.py` gives contact sheets and a motion report (CUT / POP / FREEZE);
    - `moments.py` gives same-moment detail, contrast and brightness between versions;
    - for a small fix, a frame-by-frame difference against the previous version.
    - Fix the weak moments *before* the owner sees the video, as a new version (D46).
16. **Deliver:** send the 1080×1920 mp4 (and a 540×960 review copy if useful), ask **one** question, and update `HANDOFF.md`
    and this file. Run `npm run catalog` and `bash scripts/sync_skill.sh`, then commit and push.

**Credit line for every post's description:** "Imagery: Google Earth (Earth Studio); map data © OpenStreetMap
contributors". Earth Studio also burns its attribution into every frame; keep it visible.

## 6. The owner's part: Google Earth Studio

About 10 minutes on a computer, the same for every video. The exact steps for each video are in its `ges/README.md`.

1. Open Chrome, go to **earth.google.com/studio**, and sign in with any Google account.
2. Download the video's `.esp` from GitHub (open the file, then **Download raw file**), or use the copy sent in chat.
3. **Import** it (on the start screen, or File → Import). Press play once and check that the path matches the description
   in the README.
4. **Render** with:
   - Dimensions: Custom, **1080 × 1920**;
   - Frame rate: **30**;
   - **Attribution on, bottom left**;
   - Advanced → **3D tracking data** ticked.
5. **Start.** Earth Studio downloads a **zip**: the JPEG frames plus an After Effects `.jsx`, which holds the camera.
6. Upload the zip to Google Drive, set it to "Anyone with the link", and paste the link in the chat.

Why the tracking data matters: our overlays then use Earth Studio's exact camera for every frame (D54). Earth Studio's
globe is a sphere of radius 6,371,010 m, and its lens is 20.0° vertical at 1080×1920.

## 7. The map engine (files and features)

All map code lives in `shorts/src/engine/map/`. A video is a map video when its folder has a `KIND` file containing `map`.
In that case `remotion.config.ts` registers the map Root, and `scripts/gates.ts` runs `map/check.ts` (D50). Composition ids
stay `Video` (1080×1920) and `Preview` (540×960).

| File | Lines | What it does |
|---|---|---|
| `geo.ts` | 254 | WGS84 and Earth Studio sphere camera; look-space key interpolation; projection with a near plane; `trackPose` (Earth Studio camera per frame); `unproject`; `viewAt` / `viewProjector`; `retime`; `Ground` / `groundAt`; footage clock `clockAt` (monotone cubic) and `contentClock` |
| `spec.ts` | 80 | The `MapSpec` type (below) |
| `MapVideo.tsx` | 242 | The composition: footage frame (with push-in, dissolve and blend), overlays, captions; classic look |
| `clean.tsx` | 205 | The clean look (D60): glow double-line borders with a tracing spark, inner-glow fills, pill labels with a coloured dot, gradient badge icons with a ripple, outlined titles, karaoke captions (spoken word gold, +5 %), scrims |
| `ui.ts` | 20 | Shared helpers: `W, H, FPS`, `clamp`, `smooth`, `life`, `pop`, `beat`, path helpers |
| `icons.tsx` | 79 | 35 original icons: person, police, mail, cart, washer, cityhall, school, film, bowling, jail, car, train, clock, snow, anchor, tower, lock, heart, lungs, brain, hand, court, tree, flower, moon; C3.1: lake1, lake2 (numbered lake badges), mountain, question, boat, drop, eye, chat, doc, arrowdown; C3.4: flagFR, flagES (in their own colours), crown, ring, swords; C3.5: football; C3.6: dam, pump, filter, house, tap, well; C3.7: canal, bell, pointer (50 in all) |
| `extras.tsx` | 261 | C3.1 explainer kinds (D63): ripple rings on the ground, water-level gauges (glass tubes, leader lines, "=" badge), the underground cross-section card (soil / rock layers, cracks, flowing drops, labels, "?"), a rubber stamp, a note card; arc routes and flowing dots. C3.4: the 12-month `calendar` wheel. C3.7: the `journey` bar and the `follow` card |
| `calendar.ts` | 41 | C3.4: the calendar's clock, pure (no React): `handAt` (eased waypoints), `ownerPos` / `ownerA` (a moving hand reads the half it is in; a resting one the half it came from, or before its first move the half it goes into), `ownerSwaps` (frame times the owner changes), `flipAt` (the hub flag shrinks into a change and grows back, 0.22 s each way). Shared by `extras.tsx` and `map_cues.ts` |
| `standin.tsx` | 92 | The stand-in map (Natural Earth land + optional OSM streets and areas), clipped at the near plane |
| `check.ts` | 47 | Map gates: key order, overlays on screen (ripples too; C3.6: an unlabelled route passes while any part of its line is on screen, D67), Earth Studio frames that are actually shown exist (checked last) |
| `esp.ts` | 54 | Writes the Google Earth Studio project (keys every 2 frames) |
| `Root.tsx` | 11 | Registers `Video` and `Preview` for map videos |

**`MapSpec` (what a video's `map.ts` exports):**
- `fovV` (20 for Earth Studio), `keys` (the camera), `items` (overlays), `title` (Earth Studio project name).
- `ges`:
  - `{dir, prefix, digits, ext}`: the Earth Studio frames;
  - `track`: Earth Studio's camera;
  - `retime`: footage segments, each `{from, to, frames, settle, zoom ≤ 1.3, focus, dst, fade}`, in footage time;
  - `clock`: [video t, footage t] pairs;
  - `motion`: per-frame change.
- `ground`: terrain height in metres, a constant or `(lon, lat) => h`; default 0 (sea level).
- `look`: `'classic'` (default) | `'clean'`.
- `bed`: `{file, gain}`, the music bed for `map_cues.ts`.
- `standin`: `{box, lines, areas}`.

**Overlay items** (each has `from` / `to` in seconds):
- `region` (ring, colour, label, `labelAt`, `dim`, `opacity`, `pulse` = heartbeats per second);
- `route` (path, colour, width, dash, label, `movers` with icons);
- `pin`, `label`;
- `title` (stacked coloured lines, `strikeAt` for a strike-through), `year`;
- `counter` (a → b, prefix, suffix), `chips` (icons with labels), `people` (n with hi highlighted), `tag`, `sign`;
- `night`;
- `icon` (name, size, `pulse`, `color`).
- C3.1 (`extras.tsx`): `ripple` {at, r metres, n, period, color}; `gauge` {bars [{label, tone, at}], level 0–1, eqAt, eqText,
  x, y, h}; `section` {left, right, title, soilAt, rockAt, crackAt, flowAt, askAt, labels, y}; `stamp` {text, tone, rot, y, plate (C3.5: a cream backing for busy imagery)}; `region` also takes `dimTo` (C3.5: the dim
  fades out from that time);
  `note` {icon, text, sub, tone, y, arrow}; `route` also takes `arc` (metres up, negative = under the ground), `flow` (glowing
  dots), `flowSpeed`, `caps` (end ticks).
- C3.4 (`extras.tsx`): `calendar` {a, b (owners: label, sub, tone, icon), split [start of a, start of b] in months (0 = 1 Jan;
  default [1, 7]), paint [time a's half paints, time b's half paints], dur, hand [[time, position]…], now {pos, at, text}, y, r,
  pills}: a 12-month wheel; the hand paints each owner's half, the hub flag flips (shrinks and grows back) when the owner
  changes (`calendar.ts`).
- C3.7 (`extras.tsx`, screen space, D70): `journey` {stops [{icon, label, tone, at}], y (1428), w (840), done}: a glass bar with
  badges that light up at `at` (the current one bigger with a ripple), a cyan fill and a bobbing drop, all gold at `done`;
  `follow` {handle, text, sub, icon, tone, button, done, tapAt, y (420)}: a follow card whose button a finger taps at `tapAt`
  (→ "FOLLOWING ✓", a gold ring, the bell rings). `MapSpec.keysIn: 'footage'` = the keys are in footage time (D69; used by
  `map_cues.ts` and the key-end check). Sounds: a drip at each stop, a chime at `done` and at the tap, a drip on a drop mover.
- Colours: red, white, gold, blue, green, purple, orange, cyan (C3.1).

**Scripts in `shorts/scripts/`:**
- `map_esp.ts` writes the `.esp`;
- `map_track.ts` turns Earth Studio's `.jsx` into `track.json`;
- `map_trace.ts` converts a pixel to [lon, lat] and back, on the ground;
- `map_cues.ts` places the SFX cues:
  - classic set: whoosh, pop, slam, tick, wind, car, train, gate, heartbeat;
  - soft set with the clean look: soft hit, soft pop, soft whoosh, shimmer;
  - the same file is never stacked within 0.12 s;
  - C3.1 rules: ripple → drip; gauge → fill + soft hit on the "=" line; section → pop, rumble, a looping trickle; stamp →
    stamp; note → pop; boat mover → paddle; eye mover → whoosh (old videos' cues are byte-identical).
  - C3.4 rules: calendar → pop, clockwork (`sfx_clock`) while the hand turns, a pop at each change of owner (`calendar.ts`, the same
    times as the picture); crown mover and ring icon →
    `sfx_chime` (old videos' cues unchanged).

## 8. Tools and commands

Run these in `shorts/`, with `VIDEO=<channel>/<NN_name>` where a command needs it.

```bash
VIDEO=aroundtricity/01_city_human_body npm run gates                       # hard=0 before any render
VIDEO=<id> npx tsx scripts/map_esp.ts                                      # write ges/<title>.esp
VIDEO=<id> npx tsx scripts/map_track.ts <export>.jsx                       # Earth Studio camera → ges/track.json
VIDEO=<id> npx tsx scripts/map_trace.ts <frame> x,y                        # pixel → [lon, lat] (on the ground); @lon,lat → pixel
python3 src/engine/tools/map_trace_sheet.py <id> out.jpg <frame> --grid --all   # overlays drawn on a footage frame
python3 src/engine/tools/ges_motion.py public/ges/<dir> <prefix> <digits> <ext> <video>/ges/motion.json   # per-frame change
python3 src/engine/tools/hinglish.py build script_pairs.txt <video dir>     # → script.txt + audio/tts_text.txt
python3 src/engine/tools/hinglish.py words script_pairs.txt <alignment.json> <words.json>
python3 src/engine/tools/tighten.py <voice.mp3|flac> <raw words.json> script.txt audio/voice.wav audio/words.json 0.75
python3 src/engine/tools/timeline.py script.txt audio/words.json audio/voice.wav timeline.ts
bash scripts/cloud_render.sh aroundtricity/01_city_human_body out/city_human_body_v4_silent.mp4 Video lite 4
VIDEO=<id> npx tsx scripts/map_cues.ts                                     # → audio/cues.json
python3 src/engine/tools/mix.py <video>/audio/cues.json out/<name>_mix.wav --mux out/<name>_silent.mp4 out/<name>.mp4
python3 src/engine/tools/sheet.py out/<name>.mp4 out/<name>_review 0.5      # contact sheets + motion report
python3 src/engine/tools/moments.py out/<name>.mp4 7.0 26.1                # same-moment numbers
npm run catalog && bash scripts/sync_skill.sh                              # before a commit
```

**Notes:**
- **Fast stills** for checking a frame without a full render: bundle with `--public-dir` pointing at a folder that holds
  only a symlink `ges/<dir>` to the real frames. That makes a 46 MB bundle in ~20 s instead of copying 3–5 GB.
- **`cloud_render.sh`** renders in 4 processes with concurrency 1 each, then joins and checks for glitch frames. Never use
  `--concurrency>1` in one process: without a GPU it garbles about 1 frame in 5.
- **Render times (Video 1080×1920, 4 processes):** Whittier 1,804 frames ~3 min; Chandigarh 1,896 frames ~6–6.5 min (the
  clean look and frame blending cost more).

## 9. Services, accounts and costs

**Google Earth Studio:**
- $0.
- Online entertainment or education video needs no permission, but the on-screen attribution is mandatory.
- Promotional use needs Google's approval.
- It runs in the owner's browser, not in the cloud sandbox.

**ElevenLabs** (Starter plan, 40,000 characters a month):

| Use | Endpoint | Notes |
|---|---|---|
| Voice | `/v1/text-to-speech/<voice_id>/with-timestamps` | `eleven_multilingual_v2`; output `mp3_44100_128` only (192 is refused on this plan); at most **3 requests at once** (429 otherwise) |
| Speech-to-text check | `/v1/speech-to-text` | `model_id scribe_v1`, `language_code hin` for Hinglish. It normalises names, so it cannot judge an accent. |
| Music | `/v1/music` | A `composition_plan` with one section per beat works well |
| SFX | `/v1/sound-generation` | Peak-normalise to −1 dBFS after download |

- **Auth:** the key is a network secret on the environment. Send the header `xi-api-key: proxy-injected` and the proxy fills
  it in. **Never write the key anywhere.**
- **Usage:**
  - 13,568 characters before Whittier;
  - 15,712 before C2.8 → 18,086 after;
  - 20,438 after C2.10 → **20,603 / 40,000** after C2.11.
- A map video costs about 1.5–3k characters with retakes. Music and SFX are counted separately.
- **Voices used:**
  - **Brian** (English, Whittier; speed 1.2);
  - **Viraj** `FmBhnvP58BK0vz65OOj7` (Hinglish, Chandigarh v1–v2; speed 1.2);
  - **Rudra** `vIdhHAZdn1bGjKe1dFw8` (Hinglish, Chandigarh v3–v4: speed 1.15, stability 0.4, similarity 0.8, style 0.35,
    speaker boost).
- **Also measured** for Chandigarh: Gaurav `3LeCGabFP6aWC1JfuN45`, Raqib `0UZ29F1kNDvmelKG8QCM`, Suraj
  `vn4e1QbAEOawHqqSIJvz`, Ranga `d0grukerEzs069eKIauC` (§11.5).

**Other imagery routes (priced in C2.2, not used):**
- **Mapbox:** 50,000 free web map loads a month, then ~$5 per 1,000. Its July 2026 terms allow video only to promote your
  own app; other video needs purchased video rights.
- **Google Map Tiles API:** 2D tiles free up to 100,000 a month, then $0.60 per 1,000; Photorealistic 3D free up to 1,000, then
  $6 per 1,000. Whether its terms allow use in video is unconfirmed.

**Cloud environment** (`catchmycash-backend-vd`, personal):
- network limited, with package registries allowed;
- allowed hosts: `www.youtube.com` and `i.ytimg.com` (research, C2.1), `drive.google.com` and `drive.usercontent.google.com`
  (footage downloads, C2.6), `nominatim.openstreetmap.org` and `overpass-api.de` (places, C2.8);
- network secret: the ElevenLabs key for `api.elevenlabs.io`;
- the setup script runs `npm install` in `shorts/`.
- Instagram is not reachable from the sandbox. YouTube video pages ask for sign-in, so only thumbnails could be read.
- **Overpass** connections drop from the sandbox, so use Nominatim with 3 s gaps.

**npm packages added for maps:**
- `@fontsource/poppins` (OFL; captions and titles);
- `world-atlas` (Natural Earth, public domain; stand-in map);
- `topojson-client`.

## 10. Video 1: Whittier, Alaska (`widecreators/02_whittier_one_building`)

**Folder:** `shorts/src/channels/widecreators/videos/02_whittier_one_building/`. It holds `KIND`, `VERSION` (v3),
`facts.md`, `script.txt`, `PSYCH.md`, `timeline.ts`, `map.ts` (134 lines), `audio/` (voice, 8 SFX, `music_v1.mp3`,
`cues_v2.json`, `cues_v3.json`) and `ges/` (`whittier_one_building_v1.esp`, `_v2.esp`, `track.json`, `README.md`).

### 10.1 Story
- **Facts** (13 claims, sourced):
  - 272 people at the 2020 census, 80–90 % of them in **Begich Towers** (60.77225, −148.6861);
  - 14 floors, 196 units, a school tunnel;
  - a WWII secret ice-free port; the Buckner Building, "a city under one roof" (theater, bowling alley, jail); the Army
    left in 1960;
  - a 13,300 ft (2.5 mi) one-lane rail and road tunnel, the longest highway tunnel in North America, alternating every
    30 min and closed at night.
- **Script:** 211 words in 12 beats.
- **Voice:** ElevenLabs Brian, speed 1.2, 1,214 characters. 59.5 s spoken (3.54 words/s); `voice.wav` 60.13 s.
- **Sound:** 8 SFX (whoosh, pop, slam, tick, wind, car, train, gate) and `music_v1.mp3` (62 s, plucked strings and marimba,
  curious → playful). Bed −10 dB, ducked.
- **Camera:** 31 look-at keys, from all of Alaska (2,600 km) down to the tower (453 m minimum altitude). Tilted shots look
  south from over the water, with the mountains behind the tower.
- **Overlays (35):**
  - the tower in red (3×), the town in blue, the Buckner Building in purple;
  - a 270 counter, a 196 counter, an 8-of-10 people grid;
  - inside chips (police, post office, store, laundromat, city office);
  - a school tunnel with a walker; 8 titles; the 1960 year;
  - the tunnel route with a car and a train; tags; a night tint; the CLOSED sign;
  - a loop ending on the same tower.

### 10.2 Versions
| Version | What | Numbers |
|---|---|---|
| v1 (C2.5) | Stand-in map, Preview 540×960 | 0 glitch frames after a near-plane fix (29 before); −14.0 LUFS. Review found 8 weak points (D46) |
| v2 (C2.5) | Stand-in, fixes: route labels with movers drawn, titles auto-fit (≤ 990 px), the train icon redrawn side-on, chips 150 → 190 px, the CLOSED sign kept in frame, the ALASKA label collision, a pin + anchor instead of a hand-drawn canal polygon, the empty moments filled | 1,804 frames, 0 glitch, 1 min 34 s, −14.0 LUFS, peak −1.2 dBFS; motion 0 CUT, 3 POP, 1 FREEZE (flat stand-in) |
| **v3** (C2.6) | On the owner's Earth Studio footage, `Video` 1080×1920 | 1,804 frames, 0 glitch, 3 min 8 s, 126 MB; −14.0 LUFS, peak −1.5 dBFS; 51 SFX cues; motion 3 POP (chips), 0 CUT, 0 FREEZE; gates 0 / 1. **Approved (C2.7)** |

### 10.3 What the footage taught (C2.6)
- **Earth Studio's camera** comes from its After Effects `.jsx` (no `tracking.json` in this Earth Studio version), as
  1,805 rows [x, y, z, rx, ry, rz]:
  - positions are on a **sphere of radius 6,371,010 m** (WGS84 projection put the overlays 20 km off);
  - rotations are in After Effects order Rx·Ry·Rz, matching our keyed camera to 0.14°;
  - the lens is **20.0° vertical** (zoom 5,444.43 px for 1,920 px), not the 35° first assumed.
- **The 35° → 20° lens change:** 6 anchors fell off screen, and the tunnel (4.05 km) became wider than the frame. The anchors
  were re-placed, and the town ring became a label.
- **The imagery at Whittier is flat:** no 3D buildings, the facades are baked into the photo. Places were traced at ground
  level:
  - the tower outline (10 points, frame 90);
  - the school [−148.68629, 60.77164] (frame 690);
  - the Buckner Building [−148.6751, 60.7746] (frame 930) with an 11-point outline;
  - the tunnel portal [−148.7335, 60.7771] (frame 1440);
  - the road sign [−148.7112, 60.7762] (frame 1650);
  - the harbour pin [−148.64, 60.786].
- **Buckner:** the v2 keys dived 200 m off. v3 holds frame 930 from 31.2 s, pushes in 1.0 → 1.3×, and dissolves back over
  37.9–38.25 s (`retime`, D55).
- **Region fill** went 0.58 → 0.3 over real imagery.
- **Same moments v2 → v3** (detail at 540×960): 3.0 s 4.3 → 16.1 · 10.0 s 4.5 → 14.6 · 31.0 s 2.5 → 7.1 · 37.5 s 2.5 → 16.3 ·
  43.5 s 4.7 → 17.3 · 57.5 s 2.3 → 8.0.
- **Imagery credits** in the zip: "Landsat / Copernicus, Data SIO, NOAA, U.S. Navy, NGA, GEBCO, IBCAO, Airbus, Maxar
  Technologies, CNES / Airbus".
- **Classic look unchanged after C2.10:** v3 stills re-rendered on the new engine (frames 90, 700, 1300) differ from the v3
  video by at most 4.4–5.7/255 per 24 px block (compression noise).

## 11. Video 2: Chandigarh as a human body (`aroundtricity/01_city_human_body`)

**Folder:** `shorts/src/channels/aroundtricity/videos/01_city_human_body/`. It holds `KIND`, `VERSION` (v4), `facts.md`,
`script_pairs.txt`, `script.txt`, `PSYCH.md`, `timeline.ts`, `places.ts` (OSM, 29 KB), `map.ts` (209 lines), `audio/`
(38 files) and `ges/` (`chandigarh_city_human_body_v1.esp`, `track.json`, `motion.json`, `README.md`).

### 11.1 Story
- **Chosen by the owner** (C2.8) from the Chandigarh shortlist: "A city drawn as a human body", with the map at the same
  high level and a Hinglish voice.
- **Facts:**
  - Le Corbusier, 1951;
  - **head** = the Capitol Complex (both Vidhan Sabhas, the Secretariat, the High Court); UNESCO World Heritage 2016;
  - the **Open Hand**, 26 m, turns with the wind;
  - **heart** = Sector 17 (main market, offices, plaza);
  - **lungs** = the parks (Leisure Valley, Rose Garden: 30 acres, "1500 se zyada" rose varieties; sources say 1,600);
  - **veins** = the 7 road levels V1–V7.
  - Not used (weakly sourced): "viscera = industrial area", "intellect", Leisure Valley's length.
- **Script:** 9 beats (hook, who, head, unesco, hand, heart, lungs, veins, loop), 167 tokens.
- **Places (OSM):**
  - sectors 1–63 (no 13, 45, 54), the Capitol buildings, Leisure Valley, Rose Garden, Shanti Kunj, Sukhna Lake, Rock
    Garden, the UT boundary;
  - the Open Hand is OSM node 1431104888.
  - City frame: origin Sector 17 (30.7401, 76.7826), up = bearing 56°.
- **Body outline:** an original Catmull-Rom figure: head circle r 700 m on the Capitol, scale 1.12, lean 8.4°, Sector 17 in
  the chest, feet on the southern sectors.
- **Camera (fovV 20, heading 56°):**
  1. Sector 17 at 5.2 km → the whole body at 46 km (a 9.8 km figure fills ~1,150 px).
  2. The Capitol at 5.8 km, tilt 32.
  3. The Open Hand at 750 m, tilt 52, with a 60° orbit.
  4. Sector 17 → parks at 10 km → Rose Garden at 1.9 km.
  5. The grid at 45 km → Sector 22 at 4.7 km → Sector 17 (loop).
  - `.esp`: 1,732 frames, 867 keys.
- **Overlays (106 items):**
  - body route; head, heart and lungs regions (the heart pulses at 1.25 beats/s);
  - building regions with labels; Open Hand pin + 26 m counter;
  - chips (market, offices, plaza); 30 acre and 1,500 counters;
  - 58 sector outlines as blue veins + 5 red arteries;
  - Sector 22 with a car on the fast road and a walker on the inner path (`EST`).
  - Hinglish titles: YEH CITY (struck), EK INSAAN, SIR, DIMAAG, DIL, PHEPHDE, NASEIN, DIL MEIN.

### 11.2 v1, the stand-in (C2.8)
- **Voice:** Viraj, eleven_multilingual_v2, speed 1.2.
  - First take: "andar sirf paidal raaste" (only footpaths inside a sector), which is wrong.
  - Re-voiced v2 take: "andar dheemi galiyan aur paidal raaste". Speech-to-text found every word right.
- **Sound:** new heartbeat and wind SFX; `music_v1.mp3` (tabla / dholak, sitar motif); 71 cues (20 heartbeats).
- **Engine additions:** region `pulse`, icon `pulse` / `color`, 7 icons, `MapSpec.standin`, heartbeat + per-run wind cues,
  `hinglish.py`.
- **Render:** Preview 540×960, 1,732 frames, 0 glitch; −14.3 LUFS. 57 hard gates on the first pass were fixed by ending
  overlays before the camera leaves.

### 11.3 v2 on the Earth Studio footage (C2.9)
- **Footage:** 1,733 JPEGs (zip 3,292,780,945 bytes); imagery Airbus; Earth Studio imported our `.esp` as written.
- **Ground ~380 m** (D59): fitted on roundabouts: 375 m at the Sector 16/17 corner (frame 900) and 388 m on the Capitol road
  (frame 510). Model `376 + 0.005 × y` (y = metres up the city frame). Tilted overlays moved up to ~240 px.
- **The Open Hand dive went under the terrain** (keys planned at sea level): frames 794–860 are black and 738–793 are
  treetop blur. Fixed with `retime`:
  - [23.85 → 28.25 s: hold frame 718, push 1 → 1.12 on the Open Hand];
  - [28.25 → 29.9 s: frames 882 → 897].
  - The push-in stays ≤ 1.12 so the Google Earth logo remains in frame.
- **Render:** 1080×1920, 1,732 frames, 0 glitch, ~4 min, 206 MB; −14.3 LUFS. Motion: 2 CUT, 1 POP.
- **Same moments v1 → v2:** detail ×2.5 to ×12.8.

### 11.4 v3: the owner's request "background sound and voice… caption and icon and visuals border… more pleasant" (C2.10)
- **Voice:** Rudra at speed 1.15 (§11.5).
  - The full take is 65.4 s; `tighten.py` shortened 14 pauses → 62.5 s.
  - Voice chain: high-pass 70 Hz, −2 dB at 260 Hz, de-ess, then −16 LUFS.
  - `timeline.ts`: END 63.20 s, 167 words, 66 captions.
- **Footage clock:**
  - 26 word anchors map the new take onto the footage, which was planned for the Viraj take;
  - `contentClock` + `ges/motion.json` (median change 1.6/255 per frame; 355 frames over 12);
  - speed 0.56–2.2; 0 blended or repeated fast frames;
  - retime 2 now starts at frame 891, because 882–890 read as a jump.
- **Music:** `music_v2.mp3`, made from a composition plan with 7 sections on the beats (intro, discovery, monument, heart,
  lungs, veins, outro).
  - Instruments: santoor, bansuri, tabla, strings, soft piano; no vocals.
  - 64.1 s, −12.2 LUFS. Bed −10 dB.
- **Soft sound set:** `sfx_hit_soft`, `sfx_pop_soft`, `sfx_whoosh_soft`, `sfx_shimmer`.
  - 70 cues: pop 24, heartbeat 17 (regions in focus only), hit 12 (big titles and years), whoosh 8, wind 3, tick 3,
    shimmer 1, car 1, pop 1.
- **Clean look:**
  - captions 60 → 74 px, the spoken word in gold;
  - pill labels and badge icons;
  - region fill 0.30 → 0.17 with an inner glow, a 6.5 px line with a 2.2 px white core, and a spark;
  - scrims at the top and behind the captions.
- **Mix:** −14.0 LUFS. Voice above the background while speaking: median **15.4 → 20.5 dB**, 10th percentile −2.9 → 4.4 dB.
- **Render:** 1,896 frames, 0 glitch, 6.5 min. Motion: 1 CUT (the planned cut to Sector 17 at 30.37 s) + 15 POPs of 1–2 %
  (caption words).
- **Drafts kept:** `_v3_draft1` (the 882–890 jump) and `_v3_draft2` (ghosted blends in a fast zoom).
- **Voice samples** were sent (old Viraj, Rudra, Gaurav, Raqib).

### 11.5 Voice measurements (first two beats, 290 characters)
| Take | s | Pitch sd (st) | Range (st) | HNR dB | Brightness Hz | Sibilance % |
|---|---|---|---|---|---|---|
| Viraj v2 (old, 1.2) | 9.98 | 4.43 | 9.40 | 8.5 | 3,108 | 14.1 |
| **Rudra, 1.1 (chosen voice)** | 12.29 | **5.28** | **13.91** | **11.6** | **2,328** | **8.6** |
| Rudra 1.2 | 10.36 | 3.74 | 9.94 | 11.0 | 2,382 | 8.9 |
| Rudra, v3 model | 13.14 | 4.18 | 10.68 | 11.2 | 2,953 | 6.5 |
| Gaurav 1.1 | 12.14 | 3.85 | 9.92 | 10.7 | 2,831 | 9.5 |
| Raqib, v3 model | 13.07 | 4.14 | 9.92 | 10.7 | 3,129 | 9.9 |
| Suraj 1.1 | 12.03 | 2.55 | 6.65 | 12.5 | 3,428 | 15.8 |
| Ranga 1.1 | 15.24 | 4.96 | 12.79 | 10.7 | 2,412 | 12.2 |

- **Higher is better** for pitch sd and range (more expressive) and for HNR (clearer).
- **Lower is better** for brightness (warmer, less harsh) and for sibilance.
- Speed 1.2 flattened Rudra (5.3 → 3.7 semitones), hence 1.15 plus `tighten.py`.

### 11.6 v4: "Chandigarh" said in Hindi (C2.11)
- **The owner:** "rest everything is fine". The voice said "Chandigarh" the English way; it should be चंडीगढ़
  (/tʃəɳɖiːɡəɽʱ/, "Chun-dee-garh").
- **Cause:** the spoken line had the Roman word (`ये Chandigarh है।`). It now reads `ये चंडीगढ़ है।` (D61); the captions keep
  "Chandigarh".
- **Fix:** 6 takes of the first beat with the same settings, then the closest to v3 chosen and spliced into the pause before
  "Aur" (`voice_rudra_v4.flac`).

  | Take | Pitch on "ye" / the name (Hz) | Sentence ends (s) | Level (dB) |
  |---|---|---|---|
  | v3 (Roman) | 130 / 106 | 1.138 | −14.8 |
  | **a5 (chosen)** | **130 / 108** | **1.115** | −14.5 |
  | a2 | 118 / 117 | 1.022 | −13.8 |
  | a1, a3, a4, a6 | 110–183 / 87–144 | 0.906–0.929 | −15.2 to −14.1 |

- **Result:**
  - 165 of 167 word times are unchanged; only "Chandigarh" and "hai." moved (≤ 0.1 s);
  - the rest of the voice equals v3's: gain −0.05 dB, and the difference is 48 dB below the voice;
  - 1 sound cue moved 0.01 s.
- **Render:** 1,896 frames, 0 glitch, ~6 min; −14.0 LUFS, −1.5 dBTP.
  - From frame 40 on, v4 matches v3 (mean difference ≤ 0.5/255, which is encoding).
  - Frames 0–39 differ only in the caption highlight.
  - Motion report: the same as v3.
- **Kept:** the chosen take of the first beat (`voice_rudra_v4_s1.mp3`, `alignment_rudra_v4_s1.json`). v3's `voice.wav` /
  `words.json` are in git `0c0a80a`.
- Speech-to-text writes चंडीगढ़ for both v3 and v4, so it cannot judge the accent: **the owner's ear is the test.**

### 11.7 Audio folder (what each file is)
- **Voice:**
  - `voice_viraj_v1.mp3` / `_v2.mp3`, `voice_rudra_v3.mp3`: raw takes;
  - `voice_rudra_v4.flac`: the spliced raw take;
  - `voice_rudra_v4_s1.mp3`: the new first beat;
  - `voice.wav`: the processed voice used in the mix.
- **Alignment and words:**
  - `alignment_*.json`: ElevenLabs character timings;
  - `words_*.json`: word times per take; `words.json` is the current one, after tightening;
  - `stt_*.json`: speech-to-text checks.
- **Music:** `music_v1.mp3` (v1–v2); `music_v2.mp3` + `music_v2_plan.json` (v3–v4).
- **SFX:**
  - classic: whoosh, pop, slam, tick, wind, car, heartbeat;
  - soft: hit, pop, whoosh, shimmer;
  - `sfx_list.json` holds the prompts.
- **Text and cues:** `tts_text.txt` (what the voice reads); `cues.json` (current) and `cues_v1…v4.json`.

## 11A. Video 3: Morni Hills twin lakes (`aroundtricity/02_morni_twin_lakes`)

Full details: `HANDOFF.md` B19. In short:
- **New in the process:** the owner made the Earth Studio project **themselves** (`.esp`, 58 s) with their own KML (lake
  outlines, labels, the hill marker, city markers), rendered it, and sent the zip plus a basic 8-beat script. So there was
  no stand-in and no `.esp` from us. We decoded their `.esp` for the camera beats, fitted the ground on the burned-in
  outlines (660 m, median 0.4–0.6 px), voiced the script and laid it on their camera with the footage clock (13 word
  anchors), and drew overlays that **add** to the burned-in KML (D62).
- **Story** ("Curiosity Gap + Local Recognition", the owner's formula): two lakes on either side of one hill with, by Haryana
  Tourism's account, the same water level → where (45 km from Chandigarh, Panchkula's Morni Hills) → Bada Tikkar Taal (boating)
  → the other side, Chhota Tikkar Taal, ~300 m away → the level → one possibility (seepage through soil and rock cracks) →
  not confirmed, the mystery stays → look at the hill next time; have you seen both? comment (D64).
- **Explainer graphics (D63):** numbered lake badges 1 / 2, a drive with a car, a boat, an eye hopping the hill on an arc, a
  ruler with end caps, water-level gauges with an "=" line, a glowing channel under the hill, a cross-section card, a stamp,
  a comment card.
- **Versions:** v1 (review: the dive showed only a title while Bada passed the corner) → **v2** (a target ripple as the lake
  swings in; the first title from frame 0). Both 1,705 frames, 0 glitch, −14.0 LUFS. The committed `.esp` copy has the KML
  file references blanked (public repo).
- **Not used:** real lake photographs (the owner's plan for 11–19 s): none with a usable licence.
- **v3 (C3.2), the owner's hook:** "Sukhna Lake toh sab jaante hain. Par Panchkula ki pahadiyon mein do lakes hain, jinka raaz
  abhi tak nahi khula." (Tricity's best-known lake as the anchor). Only the first sentence re-voiced (4 takes; take 2: speech
  6.02 s, so "Chandigarh" stays at 6.907 s and nothing after moves), its graphics redone (SUKHNA LAKE → PANCHKULA KI PAHADIYON
  MEIN → DO LAKES with the glows drawing in → RAAZ / NAHI KHULA with a lock on the hill). Frames from 20 s are pixel-identical
  to v2. Other hooks offered for a later test: "Morni toh aap gaye honge…", "Is weekend Morni ja rahe ho?", "Chandigarh se
  sirf 45 km door…", "Tricity waalo, guess karo…".

## 11B. Video 4: Pheasant Island (`widecreators/03_pheasant_island`)

Full details: `HANDOFF.md` B20. In short:
- **Topic:** #1 of the C3.3 shortlist (land nobody owns + borders, their two strongest patterns). The owner: "Make Pheasant
  Island". English, voice Brian at speed 1.15 (3.43 words/s, Whittier 3.54), tightened, 50.6 s.
- **Story:** a tiny island changes country every six months → in the Bidasoa, on the France–Spain border → Spanish Feb–Jul,
  French Aug–Jan → nobody lives there, closed, the size of a football field (OSM 6,451 m² vs a pitch 7,140 m²) → why? → 1659,
  a 24-year war, neutral ground in the middle of the river → 24 meetings, the Treaty of the Pyrenees → the kings and a royal
  wedding a year later → today: both countries, two naval commanders take turns → "Right now, it's French. On February first,
  it changes country again." (loop; true until 31 Jan 2027, D65).
- **Graphics:** a new **calendar wheel** (12 months, the hand paints Spain gold and France blue, the hub flag flips at each
  boundary), France / Spain tints either side of a dashed border, a football pitch at true scale beside the island, boats and
  crowns crossing to the island, counters 0 → 24, a treaty card, the two naval commands on a coast shot (San Sebastián ~18 km, Bayonne ~29 km from the island, straight line to the city centres).
- **Process:** our own `.esp` again (as Whittier and Chandigarh), stand-in first (D52). v1 → v2 fixed the calendar's hub flag
  (it shrank to a dot while the hand rested on a boundary), a clipped river label and the island's glow in the pull-out; v2's
  review found the flag now jumped between a dot and full size when the hand started or stopped (3 one-frame jumps), so v3
  times the flip on the change of owner (`calendar.ts`): one smooth shrink-and-grow per change, full size at rest.
- **v4 on the footage (C3.5):** the owner's zip (1,520 frames) with "visuals very stunning… voice real and crisp same as the
  old English video… for USA viewers". Earth Studio's camera (`track.json`), no clock (our own `.esp`); the island outline sits
  on the imagery at sea level; the boats' and crowns' paths re-traced on the water (the guesses were on roofs); San Sebastián
  and Bayonne confirmed. For US viewers (D66): an **American football field** at true scale (turf, yard lines, gold / blue end
  zones, a football on the 50, "≈ 1.2 football fields") and US dates. The red stamp got a cream plate (red roofs), the tints
  0.34. The voice is the same Brian as Whittier: 3.38 vs 3.51 words/s, brighter (1,832 vs 1,567 Hz), so it was kept. v4's
  review: the pull-out (5–6.4 s) ran ~40 % darker than the footage (the hook's dim) → the region field `dimTo` → **v5**.

## 11C. Video 5: Chandigarh's drinking water journey (`aroundtricity/03_water_journey`)

Full details: `HANDOFF.md` B21. In short:
- **The owner's story (C3.6):** Bhakra Dam → Bhakra Main Line → Kajauli Waterworks (pumped through underground pipelines) →
  Sector 39 water treatment plant → your tap; tube wells too. Their hook "Kya Chandigarh ke gharon mein Sukhna Lake ka paani
  aata hai? Asli jawab kuch aur hi hai!" and end line on the pipe network, then a question and a follow. They asked first for
  the Earth Studio file only. Channel not named → aroundtricity.
- **Facts:** 12 claims with sources (`facts.md`). Kajauli ~27 km (MoHUA), Sector 39 treats it (CPCB), Bhakra 226 m, canal
  Nangal → Kajauli 86 km on OSM. The owner's "1,100 km" network: not found (1,202 km AMRUT, > 1,300 km Tribune 1999) → the line
  says "1,000 kilometre se bhi zyada" (D68).
- **Voice:** Rudra, Hinglish (Devanagari names and numbers), one take, every word right in speech-to-text, tightened to 52.9 s.
- **Camera (ours, D51):** one continuous flight, every key over the terrain (`aimG`, D59): Sukhna → 331 km up → Bhakra Dam
  from downstream → back over Nangal and south along the canal → a 140 km view of Kajauli and Chandigarh → Kajauli close →
  into Sector 39 → a home in Sector 40 → the whole city → the whole route → Sukhna (loop). Headings never cross north.
- **Graphics (clean look, 128 items):** a struck-out myth title on Sukhna, the dam in gold with a 226 m counter and "≈ 3 Qutub
  Minar", the Sutlej and the canal flowing, a 27 km ruler, a pump, an underground pipeline arc, a three-step treatment strip,
  pipes spreading through the sectors to a house and a tap, a 1,000 km counter over every sector's pipes, the whole route in
  gold with "100 KM SE ZYADA", comment and follow cards. New icons `dam`, `pump`, `filter`, `house`, `tap`, `well`.
- **Process:** facts → script → voice → camera → gates (first pass hard 62 → 0) → 16 stand-in stills → layout fixes → `.esp`.
  No render yet: music, SFX and the render come with the footage.
- **v2 on the owner's footage (C3.7, `HANDOFF.md` B21.7):** the owner asked for "visuals and icons creative above the map so
  users will watch till the end" and a CTA "to follow for interesting facts and updates about our tricity".
  - Footage 1,588 frames → `track.json` + `motion.json`; the keys kept as rendered (`keysIn: 'footage'`, D69); the clock
    absorbs the 1.16 s the new CTA added.
  - Traced on the frames: the Sutlej (frame 375) and the real Sector 39 water works (frame 812, west of OSM's sector outline).
  - The last sentence re-voiced (Rudra, 4 takes, take 1 by pitch and length): "Comment mein batao, aur apne Tricity ke
    interesting facts aur updates ke liye, follow karo!"
  - New on screen (139 items): the rise shows the whole way for a second ("≈ 80 km door"); a **journey bar** under the captions
    whose 5 stops light up with a drip; a drop along the pipeline; the real works pinned; "Andaza lagao: kitne km?" during a
    camera swing; the bar again, all lit, gold on "100"; a **follow card** (@aroundtricity, FOLLOW KARO, a finger taps it on
    "follow", FOLLOWING ✓, the bell rings). Both cards leave 0.35 s before the end (the loop frame is Sukhna, clean).
  - Music: 9 sections, one per beat. 72 cues. 1,622 frames, 0 glitch, −14.0 LUFS, 18 POPs.
- **v3 (C3.8, `HANDOFF.md` B21.8):** "everything is good just make small change": "Tricity" as *trai-si-tee* (try + city).
  The Roman "Tricity" had been read "tri-si-TEE" (a 65 ms "i", F1 ~280 Hz, pitch rising to the end). 3 spellings × 2 takes;
  speech-to-text writes "Tricity" for all, so the vowel was measured: every new take says "trai" (115–155 ms, F1 ~500 → 220 Hz,
  F2 ~1,200 → 2,000 Hz, 5–9 dB over "si"). Chosen ट्राई-सिटी take b2 (155 ms, the liveliest delivery). The voice grew to
  54.66 s, so the music bed is a 1.1 % slower copy (`music_v1_slow.mp3`). 1,640 frames, 0 glitch, −14.0 LUFS.

## 11D. Video 6: Chandigarh ka flower colour code (`aroundtricity/04_flower_colour_code`)

A 45 s Reel cut together from four Earth Studio shots, three real flower photos and a Blender miniature market street
(C3.10 camera files, C3.11 the edit; full detail in `HANDOFF.md` B23 and B24). `KIND` = `edit` (D74).

- **Shots:** 01 Sector 16 (120 frames), 02 Sector 27 (120, the same move), 03 the 27/28 dividing road, Chandi Path (150, starts on 02's
  last view), 04 the three sectors (180, starts on 03's last view, upper middle free). All north up, straight down, exact
  still holds of 12 / 12 / 45 / 30 frames. Made with `shots.ts` + `scripts/map_shots.ts`; the owner has rendered them, so they are frozen.
- **Tracking for several shots:** `VIDEO=<id> npx tsx scripts/map_track.ts <shot>.jsx track_<shot>.json`, then in the edit
  `projector(trackPose(track, i), {w: 1080, h: 1920, fovV: track.fovV})(lon, lat, GROUND)`. Worst error 4.3 px.
- **Map to model:** the tracked sector outline opens like a window (`clip-path`) into a model whose road lies at the same angle, then
  the picture cuts to the model before the window reaches the Google Earth logo.
- **Credits on screen:** the Google Earth logo is never covered or scaled; "Imagery: Google Earth, Airbus • Map lines © OpenStreetMap" is repeated above the captions.
- v1 rendered (C3.14): 1080 × 1920 final and clean version. Waiting for: the owner's verdict. For a later version: Sector 16's market road is its central street (C3.13); v1 draws nothing on it.

## 11E. Video 7: Chandigarh ke 8 ped (`aroundtricity/05_chandigarh_8_ped`)

An 86 s quiz Reel (the owner's kit) with nine short map shots (C3.12, full detail in `HANDOFF.md` B25). `shots.ts` + `map_shots.ts` made five
new projects (05 Bargad 29-D, 06 Aam 35-A, 07 Jan Marg, 08 Udyan Path, 09 Peepal) and three recommended versions of the old shots
(`01_Sector16_close`, `02_Sector27_close`, `04_Chandigarh_8stops`); the old 03 render is reused. Shot 09 and the city shot are now `_v2`: they
show both Sector 9 parks that fit the guide's description (C3.13).

- **Look helper:** `look(place, width in metres, up)` puts the place a little above the middle, so captions and the logo stay clear.
- **Check before Earth Studio:** warp frames of earlier renders into the planned camera (4 corner points per frame) and draw the map data on top.
- **Gates:** the video's `check.ts` reads each `.esp` back and compares its structure with an imported one.
- **The edit (C3.15, `HANDOFF.md` B26):** the renders arrived complete and track within 6.7 px. `edit.ts` lists the excerpt of every shot; each ends in the still
  part. Planted signs, a dotted hop from 35-D to 35-A, road lines on Chandi Path, Jan Marg and Udyan Path, and eight pins on the last map; the tint fades
  out above the Google Earth logo. Signs without a pole mark an unclear place (D79). Timing draft shown; the full model render waits for approval.
- **v2 (C3.16):** the owner's new story, "Kya aapko pata hai?", then sector by sector. The same renders with other excerpts (`SEGS` in `edit.ts`), plus the flower reel's city shot for
  the plan (sector outlines, 16 yellow and 27 pink: the two colours our sources name). The Blender scenes are re-timed by a table (D80).
- **v3 (C3.17):** a follow card at the end (90 s) and no credit text on the picture (D82): the Google Earth logo stays with a small "Airbus" beside it (D83), all other credits are in the post caption. **C3.19:** rendered in full (1,286 model frames on the owner's server, final and clean version) and delivered; `REPORT.md`.

## 11F. Video 8: Morni Hills ki teesri jheel (`aroundtricity/06_morni_teesri_jheel`)

A 56 s Hinglish Reel about Sherla Taal, from the owner's kit, plus a 5 s follow card (C3.20–C3.22; full detail in `HANDOFF.md` B27, B28; checks in the video's `REPORT.md`). Four short map shots are 630 of the 1,680 story frames.

| Project | Frames | In the reel | View |
|---|---|---|---|
| `01_Tikkar_push` | 180 | 0–6 s | 6.6 km wide → the Tikkar pair, 1.2 km; still from 162 |
| `02_Find_the_third` | 150 | 10–15 s | still to 35 → the wide view; still from 132 |
| `03_Sherla_reveal` | 150 | 15–20 s | the wide view → Sherla, 300 m; still from 104 (the name comes at 105) |
| `04_Three_lakes` | 150 | 51–56 s | Sherla → the wide view; still from 120; ends on 01's first frame |

- **Location:** five checks (`facts.md`): OpenStreetMap's own pond, the field point inside it, the owner's earlier render, the road beside it, and dated satellite photos (D88).
- **Heights:** each shot has its own ground (D86): Tikkar 660, the wide view 850, Sherla 1,085 m.
- **Lens:** the kit's sheet was drawn for 35° horizontal; the widths are matched with the default 20° lens (D85).
- **Sharpness:** 300 m on 1,080 pixels may be soft; `03_Sherla_reveal_500m` and `04_Three_lakes_500m` replace 03 and 04 together (D87).
- **Rendered by the owner (C3.21):** the import works; no gaps; all four match cuts and the loop are pixel-equal; Sherla is sharp enough at 300 m, so the spares are not used. Google's picture shows a **full,
  jade-green pond** with raised banks (C3.20 had wrongly said to expect a low, pale one).
- **On the map (C3.21):** rings, names, the gold ring and the real shoreline are drawn with `trackPose` + `projector` and the shot's own ground height; the 10 m height lines are drawn the same way, and the
  660 m line leaves the map and becomes the ridge of the first photo. A "?" counter stays on the screen, never on the ground. The logo strip stays sharp through every dissolve.
- **New shot options** (`engine/map/shots.ts`): `lead`, `ramp`, `focus`, `ground`. With `focus` the subject glides evenly to its place while the camera zooms and never slides back.

## 11G. Video 9: Chandigarh aisa hota? (`aroundtricity/07_chandigarh_aisa_hota`)

A 58 s Hinglish Reel from the owner's kit (C3.23; full detail in `HANDOFF.md` B29; the plan in the video's `PLAN.md`): what would Chandigarh look like if the first plan of 1950 had been built? Two short map shots, the rest is our own 3D.

| Project | Frames | In the reel | Camera |
|---|---|---|---|
| `01_Straight` | 90 | 0–1.7 s (44 frames alone, 9 more under an opening ring) and the last 12 frames | Matka Chowk, 1,700 → 1,000 m wide; still from 79 |
| `02_Grid` | 150 | 39.4–44.4 s | Matka Chowk, 1,650 → 5,450 m wide; still from 134 |

- **Ground 376 m**, lens 20°, north up, straight down, so the drawn lines and the 3D model fit without any warping.
- **From map to 3D (D93):** `blender/make_city.py` builds the streets round the chowk from OpenStreetMap in metres; the hook's Blender camera is `shotCam` of `01_Straight` until reel frame 47. A gold ring opens from the chowk (frames 43–52).
- **On the map:** only real things: both avenues in gold, the real sector outlines in mint (`ges/lines.json`, OpenStreetMap). The curves of 1950 are never drawn on the satellite picture.
- **Stand-in maps:** `shorts/public/ges/aisa_v0/` (gitignored) is cut from the owner's earlier Earth Studio frames; the edit marks it "PREVIEW: stand-in map". *(Superseded by the real renders, C3.24.)*
- **The renders (C3.24):** 91 + 151 frames, no gap or jump, imagery Airbus, in `shorts/public/ges/aisa_v1/` (gitignored). `scripts/map_track.ts` wrote `ges/track_*.json`; `ges/tracks.ts` hands them to the edit. The tracked camera is at most 4.7 px
  from the plan on the avenues, so the 3D city, built for the planned camera, still opens on the same spot; a gate stops at 8 px.
- **v1 (C3.27):** all 204 map frames of the edit (0–51, 1182–1331) and the loop are checked in the finished files: the Google Earth logo differs at most 1.2 of 255 from the renders, the small "Airbus" stands beside it.

## 11H. Video 10: Chandigarh ke gardens ka 8 km connection (`aroundtricity/08_leisure_valley`)

A 58 s Hinglish Reel from the owner's kit (C3.28; full detail in `HANDOFF.md` B30, places and claims in the video's `facts.md`): three familiar gardens are parts of one 8 km green valley. Four map shots, 480 of 1,740 frames, wait for the owner's renders.

| Project | Frames | In the reel | Camera |
|---|---|---|---|
| `01_Rose` | 90 | 8–11 s | Rose Garden, 560 → 1,290 m wide; still from 78 |
| `02_Shanti` | 90 | 11–14 s | Shanti Kunj, 435 → 1,110 m; still from 78 |
| `03_Fragrance` | 90 | 14–17 s | Garden of Fragrance, 490 → 1,270 m; still from 78 |
| `04_Valley` | 210 | 17–24 s | from 03's last view to the whole valley, 8,850 m; still from 89 |

- **Heading 55°** in every frame (D101): the valley and the avenues stand upright on the phone, north points to the upper left. Straight down, 20° lens, ground 371 / 370 / 356 m.
- **Matching moves:** 01–03 start already moving and end still, so three hard cuts feel like one gesture; 04 opens on 03's last camera.
- **For the owner:** a framing picture and a moving guide drawn from their earlier frames (D103).
- **Step 2 (C3.29, full detail in `HANDOFF.md` B31):** on the still maps the mapped outline of each garden is drawn and a turning 3D stand (rose, footbridge, white flowers; transparent ground, D105) lands on it, then flies to the title row. In 04 the camera rises, the green strip lights up from Sector 1 to Sector 53, six markers follow, a ruler counts to 8 km;
  a frame closes round the land and the map dissolves into a 3D model that was built round 04's own camera point.
- **The renders (C3.29):** one ZIP with all four shots (91 / 91 / 91 / 211 frames), tracking per shot in `ges/track_<shot>.json`; the tracked camera explains every frame to 0.08 px, the seam 03 → 04 is 0.51 of 255 apart.
- **The hook (C3.30, full detail in `HANDOFF.md` B31):** one 3D shot of 240 frames; its camera ends on the camera of map 01 (the Rose Garden point, 560 m wide, 20° lens, heading 55°), stands three frames and dissolves over six (D109). The road, the roundabout and the garden's paths of the model lie on those of the satellite picture.
- **State:** v1 (C3.32) and v2 with a shallower valley (C3.34) are rendered; v2 waits for the owner's verdict and their yes or no to the music.

## 11I. Video 11: Sukhna Lake, 190 baandh? (`aroundtricity/09_sukhna_190`)

A 62 s Hinglish Reel from the owner's kit (C3.35; full detail in `HANDOFF.md` B32, claims in the video's `facts.md`): where are the 190 silt-retention dams that protect the lake? The kit brings four finished camera projects, 750 of 1,860 frames.

- **Checked, not rebuilt:** the kit's `.esp` are in `ges/kit/`; `ges/make_v2.ts` writes corrected copies in which only the heights change (D114). Straight down, north up, 20° lens.
- **E1** 2–8 s, the whole lake (3,739 m wide) to lake and forest (8,450 m) · **E2** 8–13 s, on to the western pair (1,851 m) · **E3** 40–46 s, eastern pair (4,320 → 1,460 m) · **E4** 54–62 s, everything (9,326 m) back to E1's first picture.
- **The four study points** are survey examples, never "four of the 190". Satellite pictures show water 55–97 m from each; a ring needs water that is visible in the owner's own frame.
- **Guides** drawn from a Sentinel-2 picture, because no earlier render shows this forest (D115).
- **E1 opens fine** in the owner's Earth Studio (C3.36); the `_v2` files are frozen.
- **The four renders are here** (C3.37): 181 / 151 / 181 / 241 frames, tracked camera at most 1.5 px from the plan, joins pixel-equal, credits readable. The KML was left out, so every icon is drawn in the edit (D117): swan boat and shoreline on Sukhna, a magnifying glass, a pair of eyes, ten drops on nine real water places. The reel is a draft (HANDOFF B33).
- **Real dams instead of drops** (C3.38, D120): a satellite frame at 1.4 to 2.6 m a pixel shows the walls of small dams: the water ends in a straight edge at the downhill end. 13 walls on 19 water places, four with published names. Method: crop every water place from the sharpest frame, draw the direction in which the terrain falls, read the wall's end points, check the published position with its rounding.
- **The lake's catchment on the maps** (C3.39, D122): computed from public terrain tiles (`blender/area_data.py`), checked against the published 42.07 sq km, drawn from the lake outwards (`Area` in `art.tsx`). On E4's first picture (9.3 km wide) almost the whole area is seen. The 3D opening ends in E1's tracked camera (`blender/e1_cam.ts`, D124); E1 is cut in 82 frames later than in the kit and keeps its own times (`zero` in `edit.ts`).
- **State:** v1, v2 and v3 are rendered; the clean 67 s file of v3 is the final one (C3.46).

## 11J. Video 12: Rose Garden se PCA Stadium tak? (`aroundtricity/10_rose_to_pca`)

A 50 s Hinglish Reel from the owner's kit (C3.47; full detail in `HANDOFF.md` B39, claims in the video's `facts.md`): one raindrop's possible path down the N-Choe, from the Rose Garden past Mohali's cricket ground to the Ghaggar. The kit brings five finished camera projects, 750 of 1,500 frames.

- **E01** 6.5–11.5 s, the whole Rose Garden (1,250 → 800 m wide, corrected copy) · **E02** 16.5–21.5 s, Sector 36 to 53 · **E03** 21.5–26.5 s, the oval (1,480 → 555 m) · **E04** 31.5–37.5 s, out to 42.5 km · **E05** 37.5–41.5 s, the Ghaggar near Sarala Khurd. Straight down, north up, 20° lens.
- **Checked by the picture, not by the sheet** (D128): a `.esp` opens at the height its own scale gives. The kit's files declare a scale from 0 but were computed from −500 m, so all five open 500 m high; only E01 needed a new framing.
- **Names on the maps in the edit:** no channel line and no junction pin (the owner's rule); the blue Hockey Stadium beside the PCA ground and the straight canal in E05 must not be mistaken for the ground and the river.
- **The reel (C3.48, `HANDOFF.md` B40):** the owner's 750 frames, icons placed with Earth Studio's tracked camera. The icons are 3D drops: a "?" drop falls onto the Rose Garden and turns into a rose, drops 36 and 53 land on their sectors, a ring runs round the oval while everybody guesses, the "?" travels along the channel and turns into the river at the Ghaggar. A row of five drops at the top right shows what has been reached.
- **E03 → 3D without a visible change of place:** `build_pca.py` starts with E03's last camera over streets, houses, trees and the channel drawn from OpenStreetMap, then tilts up into the evening.
- **v1 (C3.49):** 784 full-size 3D frames, final files, `REPORT.md`. The Google Earth logo is measured on every map frame of the exported file.
- **Next:** the owner's verdict, and yes or no to the music.

## 11K. Video 13: Dhanas Lake, ye kya tair raha hai? (`aroundtricity/11_dhanas_lake`)
- **v2 "Raaz" (C3.61):** the same two flights as in C3.59, used by the new story: on both a golden "?" covers the plant, because it is the answer (D145); `01` at 10.7–15.1 s (pictures 0–129), `02` at 20.6–24.8 s (pictures 8–132) with a kilometre counter and Sector 9 as an area. `v2/tracks.ts` holds the planned cameras; replace them with `scripts/map_track.ts` when the exports are here.
- **v2 (C3.59):** two tilted flights, `01_Lake_Dive` and `02_Lake_to_Sector9`, in `v2/ges/` (made by `v2/build_esp.ts`), for the 34 s version.
- **State (C3.58):** **v1** (60 s, captioned) is rendered. The owner wants no Google Earth renders, so the maps are drawn with the cameras of the three `.esp` files from Sentinel-2 pictures (`ges/standin_s2/`: `get.py`, `mos.py`, `maps.py`) with the 3D lake and trees in the close views (D143). The whole story: HANDOFF B41, B42 and B43, `README.md`, `facts.md`.
- **The kit's files are replaced, not corrected:** 500 m higher than its sheet and 203 m beside the plant (its point is the official survey point of the lake, not the plant). The plant's own outline is on OpenStreetMap: 30.767463 N, 76.758912 E.
- **`01_Raft_to_Space` (66 frames)** starts at full speed at the width (320 m) and in the direction of the last 3D picture, so the real picture takes over in flight; the same frames backwards are the dive to the lake.
- **`03_Four_Km` (240 frames)** has heading 304°: the way from the lake to Sector 9 runs straight down the phone. In a turned map use the tracked camera for every point (`ges/tracks.ts`), never north-up arithmetic.
- **Latitude scale (D132):** `es()` in `shots.ts`. Without it the plant sits 3.8 m off, 22 px in the close-up.
- **Stand-in maps** are made from Sentinel-2 (credit: "contains modified Copernicus Sentinel data") and the 3D model; the draft says "TEST MAP" on each.
- **Which pictures the edit uses:** `01` 2–48 at 3.9–5.4 s and backwards 42–3 at 12.8–14.1 s; `03` 0–225 at 30.4–37.9 s; `02` 2–48 at 37.9–39.5 s (times of draft v2). The rest of each file is reserve. When the real frames are here, look at every label again: the stand-ins are soft, real roofs and water are not.


## 12. Decisions D49–D115

The full wording, with the reasons, is in `HANDOFF.md` A9.

| # | Decision | Why |
|---|---|---|
| D49 | Same format as `thetopquest`, our own stories and original graphics; never one-for-one copies | Copyright, reused-content rules, the original-designs rule |
| D50 | Map videos get their own engine (`src/engine/map/`), selected by a `KIND` file `map` | The 3D engine (characters, takes, framing gates) does not fit a satellite camera |
| D51 | One camera model drives the overlays, the stand-in and the Earth Studio project (keys every 2 frames) | Overlays land where Earth Studio puts the ground |
| D52 | Before the footage, render on a STAND-IN map for the owner to judge timing and graphics | The owner sees the whole video before spending time in Earth Studio |
| D53 | Overlay times come from spoken words (`w('word')`); SFX cues are placed automatically (`map_cues.ts`) | A new voice re-times graphics and sound together |
| D54 | With footage, use Earth Studio's own camera per frame (`track.json`) | Its interpolation, sphere globe (6,371,010 m) and 20° lens differ from our assumptions |
| D55 | A place the footage misses is fixed by a `retime` (hold, push-in ≤ 1.3, dissolve) before asking for a re-render | A re-render costs the owner time and a multi-GB upload |
| D56 | Hinglish voice-overs when the owner asks: mixed-script TTS, Roman captions, paired in `script_pairs.txt` | Measured: mixed script is said more correctly than Roman Hinglish |
| D57 | City places from OpenStreetMap (Nominatim), credited (ODbL) | Real outlines instead of guesses |
| D58 | A grid city's shots may turn to the city's heading (Chandigarh 56°); metaphor outlines are original drawings | The body only reads with the head up |
| D59 | Inland videos set `MapSpec.ground`, fitted on roundabouts; plan keys above the terrain | Sea-level overlays sat ~240 px low; sea-level keys dived under the ground |
| D60 | The clean look and soft sound set (opt-in); footage clock for a new voice; voices chosen by measurement at natural speed + `tighten.py` | The owner asked for a more pleasant video; Whittier must not change; no new export needed |
| D61 | Indian names in Devanagari in the Hinglish spoken line; a one-word fix re-voices only that sentence and splices it | The Roman name was read the English way; the rest of an approved take must not change |
| D62 | The owner may make the Earth Studio project and burn their KML in; we decode it, fit the ground, map the voice with the footage clock, and complement (never redraw) what is burned in; the committed `.esp` has its KML references blanked | C3.1: the owner's own camera and KML; doubled outlines would clutter; public repo |
| D63 | Explainer graphics as reusable map-engine kinds (`ripple`, `gauge`, `section`, `stamp`, `note`, route `arc` / `flow` / `caps`), each with a sound rule | "Very creative icons and visuals"; reusable; old videos stay identical |
| D64 | An unconfirmed claim is attributed, a theory is subjunctive, then a "not confirmed" beat and an open question | The owner's "a mystery, not a discovery"; the open question drives comments |
| D65 | A line true only for a time may close a video; `facts.md` records when it stops being true and the one-sentence fix, and the owner is told at delivery | C3.4: "Right now, it's French" (until 31 Jan 2027) is the strongest loop line |
| D66 | For US viewers: comparisons in their units (an American football field) and US dates on screen | C3.5: "english voice video for usa viewers" |
| D67 | The gate checks an unlabelled route by its whole line (any part on screen passes); labelled routes keep the anchor rule | C3.6: a canal the camera travels along has no point that stays in frame |
| D68 | A number the owner gives that no source confirms is rounded to what every source supports, recorded in `facts.md`, and the owner is told | C3.6: the 1,100 km network → "1,000 se bhi zyada" (1,202 and 1,300+ in the sources) |
| D69 | Once the owner has rendered our `.esp`, its keys are frozen in `map.ts` (`keysIn: 'footage'`); a voice change moves only `ges.clock`; `map_esp.ts` is not run again | C3.7: the new CTA made the voice 1.16 s longer; new keys would have moved every overlay off the footage |
| D70 | A journey story gets a progress bar (`journey`), and a follow CTA is shown as a tap on a follow card (`follow`, the handle from `profile.ts`); both leave 0.35 s before the end | C3.7: "creative… so users will watch till the end" + the follow CTA; completion urge, and the action made visible |
| D71 | "Tricity" is spoken ट्राई-सिटी ("trai-si-tee"), the caption keeps "Tricity"; a pronunciation fix is chosen by measuring the vowel (formants, length, loudness) over several spellings and takes | C3.8: the owner's correction; speech-to-text cannot hear the difference, the formants can |
| D72 | A video cut in an editor gets one short `.esp` per shot (`shots.ts`, `map_shots.ts`): one move, an exact hold, a key on every frame, joined views; an existing `.esp` is never changed without `FORCE=1` | C3.10: four separate projects, rendered by the owner |
| D73 | `.esp` key times are frame / duration, not frame / (duration − 1) | C3.10: measured on a rendered camera, 0.02 % altitude error against up to 14 % in the fastest dive |
| D74 | A reel cut from photos, map footage and model renders is `KIND` = `edit`, with its own `Root.tsx` and `check.ts` | Neither engine fits an edited documentary |
| D75 | Photo = species, model = illustration, map = place; each is labelled on screen | An old planting idea must not look like archive footage |
| D76 | Scripted trees, one shared street, no downloaded models | Original designs; the trees alone tell the streets apart |
| D77 | Check every place on map data and on our own earlier frames before the `.esp`; ambiguous places stay wide with all candidates in frame | Settles most places without Earth Studio |
| D78 | Blender for a video runs on the owner's GPU server from scripts in the video folder; full-size test stills and a timing draft come before the full render | The owner's rule; timing problems show before hours of GPU time |
| D79 | A sign stands on a pole only where the place is confirmed; an unclear place gets a sign without a pole | The kit's rules about unverified positions |
| D80 | A new story re-uses finished Blender scenes through a time table | A new voice moved every cut |
| D81 | A source that contradicts itself: the lower number with a plus; an old count carries its year; a plan is told in the past tense | The tree guide gives 250 and 150 years for one tree |
| D82 | No credit text on the picture; credits stand in the post caption, the Google Earth logo stays | The owner: "google earth is already there" |
| D83 | One exception to D82: a small "Airbus" beside the logo on every map frame | The owner: "Add small Airbus" |
| D84 | A long GPU render is one server job | The cloud container restarts between turns |
| D85 | A camera sheet for another lens is matched by its frame widths, with the default 20° lens in every project | The default lens is proven in the owner's account |
| D86 | In hills every shot carries its own ground height | Sherla lies about 420 m higher than the Tikkar lakes |
| D87 | Unknown sharpness: a spare pair that ends farther out, and one frame to look at | The owner decides on the first look |
| D88 | A small lake is checked on dated satellite photos too | Is there water today, and does the year of the story fit? |
| D89 | A follow card on top of a fixed length comes after the story; both lengths are delivered | The brief: 1,680 frames, plus "the please Follow us CTA at the end" |
| D90 | A name that must stay hidden is guarded by the gates in voice, captions and picture | "Keep Sherla's name out… until 18.5 s" |
| D91 | Reel captions: two lines of 30 letters at most, box ends at x 931 | Clear of the buttons at the right edge |
| D92 | Nearly no ElevenLabs credits left: the score is re-cut from the channel's own scores, effects are made in code | 705 of 40,000 left |
| D93 | The hook goes from Google Earth into our own 3D model through the same camera | The owner wants 3D in the hook; a real place that changes is stronger than a cut |
| D94 | Gold = the curves, mint = the grid, coral = the business centre, in the whole reel | "very clear and crystel" |
| D95 | AI pictures in a kit are look references; the shots are our own 3D | One look, real camera moves, full sharpness |
| D96 | A production plan shows frames of the real edit on stand-in maps | The owner sees the result, not a sketch |
| D97 | On a busy shared GPU all builds and stills wait as one job | A new wait after every scene costs hours |
| D98 | Only audio the owner provides or approves: two cue lists, with and without a music proposal | Only the owner's yes makes the music version final |
| D99 | Every spoken word at least 7 dB above music + effects (`voice_clear.py`) | A mix can measure well as a whole and still hide single words |
| D100 | A 3D object that moves close to other models gets a measured gap check in every frame; fast moments are looked at frame by frame in the draft | C3.27: the hand fan went through the city model for 21 frames |
| D101 | A diagonal valley or avenue gets a turned camera (`head` in `shots.ts`); all shots of one row share the heading | C3.28: Leisure Valley runs at 55°; the owner's render at a planned 56° measures 56.1° |
| D102 | Compare a kit's scouting points with the mapped outline and aim at its middle; list every change as "your sheet / here / why" | C3.28: the kit's Rose Garden point was 108 m off |
| D103 | With camera projects the owner also gets a moving guide drawn from earlier renders, marked "Guide only" | C3.28: only motion shows speed, start and seam before a render is spent |
| D104 | A kit picture that contradicts the spoken line is replaced by our own scene; every difference from the kit's timeline is listed in the code and told | C3.29 |
| D105 | Symbols on a map are small 3D objects with a transparent ground, one turning loop used everywhere | C3.29 |
| D106 | Exaggerated depth is said on the picture for as long as it is visible | C3.29 |
| D107 | A score cut from our own pieces gets a tempo whose beat is a whole number of frames (90 bpm = 20) | C3.29 |
| D108 | A hook = one concrete picture + a question on the screen from the first frame; the answer is held back, a gate looks for its words | C3.30 |
| D109 | A 3D scene that hands over to a map ends with the map's own camera, stands three frames, dissolves over six | C3.30 |
| D110 | Bloom and light rays are put on finished 3D frames by a script, not rendered | C3.30 |
| D111 | The owner's other projects on the shared GPU server go first: ours starts after 15 free minutes in a row | C3.31 |
| D112 | A test with half and full samples decides the quality of a long render on the shared GPU | C3.32: 48 and 96 samples could not be told apart at three times the size |
| D113 | An exaggerated depth is measured against real terrain data first; one number sets it | C3.33: real 3 m, v1 135 m, v2 64 m in scale |
| D114 | A supplied camera project is checked by the width it shows with the default lens; wrong heights are corrected in a copy, one straight line per project | C3.35: 3.2 times too tight |
| D115 | Places the earlier footage doesn't show: framing picture and guide from a public Sentinel-2 picture, with its credit | C3.35 |

## 13. Errors met and their fixes

| Where | Error | Fix |
|---|---|---|
| Whittier v1 | 29 glitch frames: big polygons behind the camera flipped | Clip at the near plane (`standin.tsx`) |
| Whittier v1 | Route labels never drawn when a route had movers | Code fix |
| Whittier v1 | "UNTIL MORNING" overflowed | Titles auto-fit (longest line ≤ 990 px) |
| Whittier v3 | Overlays 20 km off when projected with WGS84 | Earth Studio's globe is a sphere (6,371,010 m): `trackPose` + sphere model |
| Whittier v3 | 6 anchors off screen on the real footage | The lens is 20°, not 35°: anchors re-placed |
| Whittier v3 | The Buckner close-up showed the rail yard | The key used a guess 200 m off: `retime` on frame 930 |
| Whittier v3 | `sync_skill.sh` copied the 2 GB footage into the skill | The script excludes `public/ges`; `.gitignore` lists the skill path |
| Chandigarh v1 | Overpass connections dropped; Nominatim HTTP 629 | Nominatim with 3 s gaps |
| Chandigarh v1 | Closed OSM rings simplified to 2 points | Split the ring at its farthest point, simplify both halves |
| Chandigarh v1 | 57 hard gates: overlays left the frame while the camera moved | End overlays before the camera leaves; widen the Capitol shot; labels inside |
| Chandigarh v1 | Script error "andar sirf paidal raaste" | Re-voiced; word-timed overlays followed automatically |
| Chandigarh v1 | Eleven Music HTTP 429 `system_busy` | Retry after 20 s |
| Chandigarh v2 | Tilted overlays ~240 px below the buildings | `MapSpec.ground` (~380 m) |
| Chandigarh v2 | Open Hand dive under the terrain: 67 black frames | `retime` on frames 718 and 882–897 |
| Chandigarh v2 | A 1.3× push-in pushed the Google Earth logo out | Push-in ≤ 1.12 with the focus near the top |
| Chandigarh v3 | ElevenLabs 403 `output_format_not_allowed` (mp3_44100_192) | Use mp3_44100_128 |
| Chandigarh v3 | ElevenLabs 429 `concurrent_limit_exceeded` | At most 3 requests at once |
| Chandigarh v3 | Gates said frame 1733 was missing | `check.ts` checks the frames actually shown |
| Chandigarh v3 | Caption words ran together ("Corbusierne") | 15 px margin per word; the spoken word grows 5 % |
| Chandigarh v3 | A presence boost or compressor made the voice harsher (sibilance up, HNR down) | Chain is high-pass, de-mud and de-ess only |
| Chandigarh v3 | A jump 0.3 s after the cut to Sector 17 (frames 882–890) | Retime 2 starts at frame 891 |
| Chandigarh v3 | Blended frames in a fast zoom alternated sharp and ghosted | `contentClock` + `ges.motion`: fast frames 1×, never blended |
| Chandigarh v3 | A vein route's anchor off screen at 52.44 s with the new clock | The veins end 0.2 s earlier |
| Any map video | Still bundles copied the 3–5 GB `public/` | `--public-dir` with a symlink |
| Chandigarh v3 → v4 | The voice said "Chandigarh" the English way | Devanagari चंडीगढ़; re-voice and splice the first sentence |
| Skill sync | `.flac` and `__pycache__` copied into the skill snapshot | `sync_skill.sh` excludes them (C2.11) |
| Morni 02 | The owner's `.esp` did not decode (different nesting) | A recursive finder for the camera attributes |
| Morni 02 | Default `tighten.py` caps would cut pauses the owner's camera needs | Caps raised (1 pause shortened) |
| Morni 02 | Labels and badges sat on the caption line; a gold "B" on Chhota read as "Bada"; the stamp ran off both edges | Moved off the line; badges numbered 1 / 2; the stamp's font sized to its text |
| Morni 02 | Two anchors off screen (a label in the pull-back, the dive ripple at the corner) | Later starts (gates) |
| Any map video | Bundle: `@fontsource/poppins/700.css` not found after the branch merge | `npm install` |
| Any map video | Placeholder-footage stills: 404 for symlinked frame files | Hard links (`cp -al`) |
| Pheasant 03 | Wikipedia blocked (proxy 403; web-fetch ENOTFOUND) | Web-search summaries of the sources; no network change |
| Pheasant 03 | Gates hard 12 at first (labels, border lines, flags, the two cities off screen) | Cameras moved / raised, border lines shortened, the coast shot turned 45° at 280 km |
| Pheasant 03 | The bay ring collapsed to 2 points when simplified | Simplify each half separately |
| Pheasant 03 v1 | The calendar's hub flag shrank to a dot when the hand rested on a boundary; a clipped label; the island's glow lost in the pull-out | Owner from the side the hand came from, shrink only while moving; later label start; longer hook glow (v2) |
| Pheasant 03 footage | Boat / crown start points on roofs; the red stamp unreadable on red roofs; tints too faint | Water paths traced on frame 330; stamp `plate`; tints 0.34 |
| Pheasant 03 v4 | The pull-out ran ~40 % darker than the footage: the hook's dim stayed on after the island became tiny | Region `dimTo` (v5) |
| Pheasant 03 v2 | The hub flag jumped (dot ↔ full size in one frame) when the hand started or stopped: 3 new POPs at 8.30, 9.40, 11.53 s | `calendar.ts`: the owner is read inside the half being painted; the flag shrinks into each change of owner and grows back (v3) |
| Water 03 | No OSM name for the Bhakra Main Line or either water works; Overpass dropped | The canal from the "Nangal Hydel Channel" relation; both works `EST` |
| Water 03 | Gates hard 62 at first: the hook lake off screen, fast low flights, the canal and pipeline failing the anchor rule | Wider hook, rise / move / descend keys, a 420 km journey view, the unlabelled-route rule (D67) |
| Water 03 | The Bhakra Dam pin label sat behind the 100 km counter | A separate label under the pin |
| Water 03 footage | The guessed Sutlej lay off the river; the real Sector 39 water works lie outside OSM's sector outline | Traced on frames 375 and 812; a pin at the real works while on screen, the symbols at the sector's middle |
| Water 03 footage | The plant's chip labels touched the captions on the real camera; the "Sector 39" label sat between the captions and the bar | Chips dy 150 → 40, filter icon −205, the label moved north |
| Sherla 06 | The kit's in-between view of 02 would have pushed the Tikkar lakes about 30 px too far left and back | The way between the views is straighter; the widths are kept, and the gates check that no lake slides back |
| Aisa hota 07 | A drawn line and the 3D scene must sit exactly on the satellite picture | The model is built in metres round the same chowk and seen through `shotCam` of map 01 (`blender/camera01.json`); both avenues agree within the width of the line |

## 14. Numbers log

| When | What | Numbers |
|---|---|---|
| 12-16 | Their 3 Reels (measured) | 720×1280, 30 fps, 70.7 / 85.7 / 108.7 s; −14.3 LUFS, LRA 2.0–2.5; hard cuts 0 / 13 / 4; zoom by ~1.0 s, title by ~2.0 s |
| 12-16 | Their 48 latest Shorts | median ~78k views; 4 over 1M (10M "what's the difference", 2.8M record bridge, 2.7M and 1.4M wealth) |
| 12-16 | Whittier voice | Brian 1.2: 211 words, 59.5 s (3.54 words/s); 1,214 characters |
| 12-16 | Whittier v2 render | 1,804 frames Preview, 0 glitch, 1 min 34 s, 9.0 MB; −14.0 LUFS |
| 12-16 | Whittier footage | 1,805 JPEGs, zip 2,118,582,940 bytes; lens 20.0°; globe 6,371,010 m; rotation match 0.14° |
| 12-16 | Whittier v3 render | 1,804 frames Video, 0 glitch, 3 min 8 s, 126 MB; −14.0 LUFS, −1.5 dBFS; 3 POP; gates 0 / 1 |
| 12-16 | Chandigarh voice v1 / v2 | 57.35 s (165 words) / 56.98 s (167 words); speech-to-text 0 wrong |
| 12-16 | Chandigarh v1 render | 1,732 frames Preview, 0 glitch, ~3 min; −14.3 LUFS |
| 12-16 | Chandigarh footage | 1,733 JPEGs, zip 3,292,780,945 bytes; lens 20.0°; ground 375 / 388 m; black frames 794–860 |
| 12-16 | Chandigarh v2 render | 1,732 frames Video, 0 glitch, ~4 min, 206 MB; −14.3 LUFS; 2 CUT, 1 POP |
| 12-17 | Chandigarh v3 voice | Rudra 1.15 vs Viraj 1.2 (full takes): pitch sd 4.29 vs 4.43 st; brightness 2,524 vs 3,108 Hz; HNR 10.1 vs 8.5 dB; 2.67 vs 2.93 words/s |
| 12-17 | Chandigarh v3 mix | voice-to-background median 15.4 → 20.5 dB; 10th percentile −2.9 → 4.4 dB; −14.0 LUFS |
| 12-17 | Chandigarh v3 render | 1,896 frames Video, 0 glitch, 6.5 min; 1 CUT + 15 POPs |
| 12-17 | Chandigarh v4 | 165 / 167 word times unchanged; the rest of the voice 48 dB below difference; 1,896 frames, 0 glitch, ~6 min; −14.0 LUFS |
| 12-17 | ElevenLabs characters | 13,568 → … → 20,603 of 40,000 |
| 12-19 | Morni footage (owner's) | 1,741 JPEGs, ~3.1 GB zip, lens 20.000°, imagery Airbus; ground 660 m (median 0.4–0.6 px) |
| 12-19 | Morni lakes | Bada 14.0 ha (496 × 448 m), Chhota 5.7 ha (351 × 355 m); shores 291 m apart |
| 12-19 | Morni voice | Rudra take b 56.24 s (pitch sd 3.94 st, range 10.25 st; take a 57.49 s, 3.80, 9.82); 154 words; 56.82 s with the tail |
| 12-19 | Morni v1 / v2 | 1,705 frames Video each, 0 glitch, ~6 min; −14.0 LUFS, −1.5 dBFS; cues 54 / 56; gates 0 / 0 |
| 12-19 | Engine check (C3.1) | Chandigarh 01 stills old vs new engine: max 2/255; old cues byte-identical; 3D counts unchanged |
| 12-19 | ElevenLabs characters | 24,473 of 40,000 |
| 12-19 | Morni v3 (new hook) | take 2 of 4: pitch sd 4.18 st, range 11.23 st, speech 6.02 s; 1,705 frames, 0 glitch, −14.0 LUFS; ElevenLabs 24,637 of 40,000 |
| 12-19 | Pheasant facts | island 6,451 m², 218 m (OSM); pitch 7,140 m²; Spain 1 Feb–31 Jul; treaty 7 Nov 1659, 24 conferences, war 1635–1659 |
| 12-19 | Pheasant voice | Brian 1.15: 49.9 s tightened, 3.43 words/s, pitch sd 3.74 st, STT 171 / 171; 1.2: 44.5 s, 3.84 words/s; 962 characters |
| 12-19 | Pheasant music | 52.48 s, −15.9 LUFS, 9 sections |
| 12-19 | Pheasant gates / `.esp` | 0 / 1 (53 items, 24 keys; first pass hard 12); `.esp` 1,519 frames, 760 keys, 996 m–4,000 km |
| 12-20 | Pheasant footage | 1,520 JPEGs, zip 2,881,906,921 bytes, lens 20.000°; motion median 2.2; sea level |
| 12-20 | Pheasant voice vs Whittier | 3.38 vs 3.51 words/s; pitch sd 3.77 vs 4.01 st; centroid 1,832 vs 1,567 Hz; 4–10 kHz 0.63 vs 0.31 % |
| 12-20 | Pheasant v4 / v5 (footage) | 1,519 frames each, 0 glitch, −14.0 LUFS, −1.5 dBFS; 50 cues; v4 12 POPs, pull-out 53 vs footage 94 brightness at 5.5 s; v5 1,519 frames, 0 glitch; −14.0 LUFS, −1.5 dBFS; 11 POPs, 0 CUT; brightness at 5.5 s 77 (v4 53, footage 94); only 4.2–6.4 s differ from v4 |
| 12-19 | Pheasant v1 / v2 / v3 (stand-in) | 1,519 frames each, 0 glitch, ~8.5 min, −14.0 LUFS, −1.5 dBFS; cues 52 / 52 / 51; POPs 14 / 17 / 14 |
| 12-19 | ElevenLabs characters | 26,117 of 40,000 |
| 12-21 | Water journey distances (OSM) | canal Nangal → Ropar 60.4 km → Kajauli 25.8 km (86.1 km); Kajauli village → Sector 39 27.3 km; route ≥ 120 km |
| 12-21 | Water journey voice | Rudra 1.15: 55.07 s → 52.16 s tightened (11 pauses) + 0.75 s = 52.91 s; 163 tokens; STT all right |
| 12-21 | Water journey gates / `.esp` | 0 / 1 (128 items, 26 keys; first pass hard 62); `.esp` 1,587 frames, 794 keys, 1,187 m–331 km |
| 12-21 | ElevenLabs characters | 27,823 of 40,000 |
| 12-21 | Water journey CTA takes | take 1 4.46 s, 133 Hz, sd 4.17 st (chosen); takes 2–4 4.75–4.83 s, sd 3.52–3.75 st; old CTA 124 Hz, 4.50 st; spliced voice 54.058 s, region −15.3 LUFS |
| 12-21 | Water journey "Tricity" | v2 "tri" 65 ms; v3 "trai" 155 ms, F1 502 → 243 Hz, F2 1,171 → 2,122 Hz, 7.4 dB over "si"; v3 54.66 s, 1,640 frames, 0 glitch, −14.0 LUFS; ElevenLabs 28,854 / 40,000 |
| 12-21 | Water journey v2 | gates 0 / 1, 139 items; 1,622 frames, 0 glitch; −14.0 LUFS, −1.5 dBFS; 72 cues; 18 POPs; 212 MB; ElevenLabs 28,639 / 40,000 |
| 12-23 | Sherla camera files | gates 0 / 0; fastest ground motion 13.1 / 24.8 / 36.9 / 36.6 px a frame; 15 of 15 planted faults caught; Tikkar–Sherla 4,106 m |
| 12-23 | Sherla reel, v1 | 1,830 frames, 61.0 s, 107 MB, 0 glitch frames; −14.0 LUFS, −1.5 dBFS, voice offset 0.0 ms; Google Earth logo on 636 map frames, at most 1.2 of 255; gates 0 / 0 |
| 12-23 | Sherla reel, timing draft | 1,830 frames, 0 glitch, 61.0 s; −14.0 LUFS; gates 0 / 1 (draft-size model frames); four match cuts 0.00 difference |
| 12-25 | Chandigarh aisa hota, camera files and plan | 240 frames in two projects, gates 0 / 0; edit gates 0 hard; stand-in maps 204 frames; storyboard PDF: 10 pages, 29 frames of the edit |
| 12-25 | Chandigarh aisa hota, v1 | `…_v1.mp4` 1,890 frames, 63.0 s, 124 MB; `…_58s.mp4` 1,740 frames, 58.0 s, 120 MB; two clean ones; 0 glitch frames; −14.0 LUFS, −1.7 dBFS; voice offset 0.0 ms; Google Earth logo at most 1.2 of 255 different; loop 0.7 of 255; clean = the same picture (at most 1.0 of 255) |
| 12-26 | Leisure Valley, camera files | 480 frames in four projects, gates 0 / 0; fastest ground motion 10.9 / 12.3 / 12.5 / 31.1 px a frame; Rajendra Park to the Sector 53 edge 8.17 km; Earth Studio heading planned 56°, measured 56.1° |

## 15. Research and topic shortlists

The full notes are in `research/MAP_VIDEOS.md`: what they make, the legal limits, the build proposal, the viral patterns
and the shortlists.

**Their visual grammar (measured):**
- one continuous satellite camera; the hook zooms in by ~1 s and slams a stacked 3-colour title by ~2 s;
- traced regions at 60–70 % fill with a glow and a dimmed outside;
- 1–3-word white captions at ~70 % height;
- price chips, counters, 3D years, flat icons, map-style switches.
- The tool chain (Earth Studio + After Effects) is inferred, not confirmed.

**What goes viral for them:** "A, B & C: what's the difference?" (10M), record structures (2.8M), wealth from above (2.7M),
"why are there two / why is X weird?" (326k). Person stories, attraction lists and malls do worst.

**Chandigarh / Tricity shortlist (aroundtricity):**
1. **Chandigarh, Mohali, Panchkula & Tricity: what's the difference?** (recommended next)
2. The airport on an Air Force base (sources disagree on where the runway is)
3. Why there was no Sector 13 for 50 years (Manimajra, 2020) ✓
4. The city named after a temple in another state (Chandi Mandir) ✓
5. Why does Chandigarh belong to no state, yet is the capital of two?
6. ~~A city drawn as a human body~~ (made)
7. The grid you can see from space
8. Sukhna Lake did not exist before 1958
9. The Capitol Complex, UNESCO 2016
10. Planned for 5 lakh, home to 10 lakh+: the spill into Mohali, Panchkula, Zirakpur

**USA shortlist (widecreators):** Washington × 3 · Las Vegas vs the Strip · Kansas City × 2 · LA vs LA County vs Hollywood ·
Indian Creek Island · the Overseas Highway · Chesapeake Bay Bridge-Tunnel · Delaware's Twelve-Mile Circle · the Kentucky
Bend · Big & Little Diomede · ~~Whittier~~ (made) · the Oklahoma Panhandle.

**India / global shortlist:** Delhi vs New Delhi vs NCR · Chenab Bridge · Atal Tunnel (Himachal) · the Cooch Behar enclaves ·
Puducherry in 3 states · the Chicken's Neck · Madhapar · Himachal Section 118 (Himachal).

**Refresh (C3.3, 2026-12-19): all 143 of their Shorts ranked by views** (`research/MAP_VIDEOS.md` §9).
- The most reliable patterns, by median: borders 178k, record 147k, land nobody owns 147k (best 4.1M, "The Land That Nobody
  Owns"). "What's the difference?" has a median of only 35k: one 10M hit.
- They have since made Diomede (556k), Bir Tawil (4.1M) and Point Roberts, so those are off our lists.

**New shortlist (C3.3, §10):** 1. **Pheasant Island**, the island that changes country every 6 months (recommended) ·
2. Marie Byrd Land, the biggest land no country claims · 3. Baarle, the border through front doors · 4. Hong Kong–Zhuhai–Macau,
the bridge that dives under the sea · 5. UK vs Great Britain vs England · 6. Atal Setu · 7. Tricity PIN codes (aroundtricity,
Hinglish) · 8–10 from the lists above.

Facts marked ✱ in `research/MAP_VIDEOS.md` must be checked before scripting.

## 16. History: session log C2.1–C2.12

Session 2: 2026-12-16 → 2026-12-17, branch `claude/modest-maxwell-0rmhhy`. The full entries are in `HANDOFF.md` Part C.

| Entry | Owner's request (short) | What was done | Commit |
|---|---|---|---|
| C2.1 | Deep research: map videos like `thetopquest`, same quality | Allowed YouTube hosts (owner-approved); measured 3 uploaded Reels; `research/MAP_VIDEOS.md`; D49 | `d1f02bb` |
| C2.2 | "How much it costs" | Priced Earth Studio ($0), Mapbox, Google tiles; recommended Earth Studio | `cb31b3e` |
| C2.3 | Viral topics + steps | Their 48 Shorts' views; 10-topic shortlist; the Earth Studio workflow. **Owner chose Earth Studio + ElevenLabs** | `94ecf07` |
| C2.4 | "Find the topic for USA" | 12-topic USA shortlist | `c065bbd` |
| C2.5 | "Create for this: Whittier, Alaska" | The map engine (D50–D53), the Whittier video v1 → v2 on the stand-in, `.esp` + README | `3326b2b` |
| C2.6 | Drive link to the Whittier footage | Drive hosts allowed (owner-approved); tracked camera (D54), traced places, Buckner retime (D55); **v3** 1080×1920 | `93ee28e` |
| C2.7 | "Yes" (Whittier v3 approved) + Chandigarh topics | 10-topic Chandigarh shortlist | `79ef466` |
| C2.8 | "A city drawn as a human body", Hinglish, share the `.esp` | OSM hosts allowed (owner-approved); OSM places (D57), body outline (D58), `hinglish.py` (D56), stand-in v1, `.esp` | `598b0f6` |
| C2.9 | Drive link to the Chandigarh footage | Ground height (D59), Open Hand retime; **v2** 1080×1920 | `7a11282` |
| C2.10 | Better background sound, voice, captions, icons, borders | Rudra voice, `tighten.py`, footage clock + `contentClock`, clean look, music v2, soft SFX (D60); **v3** | `0c0a80a` |
| C2.11 | "Rest everything is fine": say Chandigarh as चंडीगढ़ | Devanagari name, first sentence re-voiced and spliced (D61); **v4** | `0290735` |
| C2.12 | "Create the map-based-handover.md… complete context and history… before we close this project" | This file; pointers in `HANDOFF.md` and `CLAUDE.md` | this entry's commit |

Session 3: 2026-12-19, branch `claude/eager-faraday-obnjq9` (fast-forwarded from `claude/modest-maxwell-0rmhhy`).

| Entry | Owner's request (short) | What was done | Commit |
|---|---|---|---|
| C3.1 | Their own `.esp`, KML, footage zip and script: "create the video for the aroundcity channel… hinglish… very creative icons and visuals" | `aroundtricity/02_morni_twin_lakes`: facts, Hinglish voice, music, 6 SFX, 59 overlays on their camera, explainer kinds (D62–D64); **v2** 1080×1920 | `3735024` |
| C3.2 | Hook ideas for Tricity viewers → "update the hook to this: Sukhna Lake toh sab jaante hain…" | 5 hook options; the chosen one re-voiced (one sentence) and its graphics redone; **v3** | `da69975` |
| C3.3 | "Create the video similar to thetopquest… deep research and share some topics… voice crisp" | All 143 of their Shorts ranked; medians by pattern; 10 new topics with checked facts (`research/MAP_VIDEOS.md` §9–10); waiting for the topic pick | `2ea04ff` |
| C3.4 | "Make Pheasant Island" | `widecreators/03_pheasant_island`: facts, Brian voice, music, 2 SFX, 53 overlays, the `calendar` kind (+ `calendar.ts`), `.esp`; **v3** stand-in preview; waiting for the owner's Earth Studio render (D65) | `99f5b63` |
| C3.5 | Drive link to the Pheasant footage: "visuals very stunning… voice real and crisp… for usa viewers" | Footage, track, water paths traced, an American football field + US dates (D66), stamp plate, region `dimTo`; **v5** 1080×1920 (v4 kept) | `d0b9558` |
| C3.6 | "Chandigarh's Drinking Water Journey": the story, the hook and end line; "for now share the google earth studio file" | `aroundtricity/03_water_journey`: facts (1,100 → 1,000+ km, D68), Rudra voice, 26 keys over the terrain, 128 overlays, 6 icons, unlabelled-route gate (D67), `.esp` + README; waiting for the owner's render | this entry's commit |
| C3.7 | Drive link to the water footage: "visuals and icons creative above the map so users will watch… till the end… add the CTA to follow for interesting facts and updates about our tricity" | Footage → track, motion, clock (keys frozen, D69); Sutlej and the real water works traced; the CTA re-voiced; `journey` bar + `follow` card (D70), 3 icons; music + SFX; v2 rendered, 0 glitch, −14.0 LUFS | this entry's commit |
| C3.8 | "everything is good just make small change… pronounce the Tricity… trai-si-tee… try + city" | 6 takes in 3 spellings, the vowel measured (formants, length, loudness), ट्राई-सिटी take b2; spliced; the bed 1.1 % slower; v3 rendered, 0 glitch, −14.0 LUFS; D71 | this entry's commit |
| C3.9 | "Do you have the blender access in your environment" | Blender works headless here but has no GPU (`HANDOFF.md` B22) | `3419366` |
| C3.10 | "Create the Google Earth Studio projects for a 45-second… Chandigarh ka flower colour code… Build the actual camera files and handoff now" | `aroundtricity/04_flower_colour_code`: 4 `.esp` files, keyframe sheet, manifest, steps (§11D); D72, D73 | this entry's commit |
| C3.11 | "Create and render the finished 45-second vertical documentary… photographs… Blender animations… Google Earth Studio footage… very attractive and creative" | `aroundtricity/04_flower_colour_code`: footage tracked (≤ 4.3 px), a Blender market street, three CC BY photos, Rudra voice, original music; 1,350 frames, 0 glitch in the draft; the full-size render is running (§11D) | `b9bd963`, `df21e63` |
| C3.12 | A kit ZIP for the 86 s reel "Chandigarh ke 8 ped": "Build the proposed Google Earth Studio projects and camera handoff now" | `aroundtricity/05_chandigarh_8_ped`: 5 new `.esp` + 3 recommended, location report, manifest, steps (§11E) | this commit |
| C3.13 | (same request) | The tree guide and detailed map data read; `09_Peepal_9C_v2`, `04_Chandigarh_8stops_v2` | this commit |
| C3.14 | (the C3.11 request) | Flower reel v1 final and clean: 1080 × 1920, 1,350 frames, 0 glitch frames, −13.9 LUFS, voice offset 0.0 ms; 98.8 MB final, 99.6 MB clean | this commit |
| C3.15 | "Build and render the finished vertical Hinglish Reel…" (the rendered map frames) | `aroundtricity/05_chandigarh_8_ped`: nine shots tracked, the whole 86 s edit, eight Blender scenes on the owner's server, timing draft and test stills (§11E); D78, D79 | this commit |
| C3.16 | "Make this video with starting like did you know about chandigarh… sectors… by their tree and it's flowers… one by one… added new information… in hinglish" | `aroundtricity/05_chandigarh_8_ped` v2: new script, voice, edit and sound; timing draft (§11E); D80, D81 | `79f3967` |
| C3.17 | "please add the follow CTS at the end once remove the copyright credit text from the video" | `aroundtricity/05_chandigarh_8_ped` v3: follow card, credits only in the caption; the full 3D render runs (§11E); D82 | `fa2f266` |
| C3.18 | "Add small Airbus" | A small "Airbus" beside the Google Earth logo on every map frame; D83 | `3e0de01` |
| C3.19 | "check the 3D render progress" | `aroundtricity/05_chandigarh_8_ped` v3 final and clean version delivered; D84 | this commit |
| C3.20 | "Build the Google Earth Studio camera projects for my 56-second… Reel 'Morni Hills ki teesri jheel'" (+ a kit ZIP) | `aroundtricity/06_morni_teesri_jheel`: four `.esp` (630 frames), two spares, keyframe sheet, manifest, location report, steps (§11F); D85–D88 | `db0faf0` |
| C3.21 | "here is the rendered image-sequence ZIp file… Create and render the finished 56-second educational Instagram Reel… add the please Follow us CTA at the end" | `aroundtricity/06_morni_teesri_jheel`: the whole reel as a timing draft, voice, score, sound, five 3D scenes, edit gates (§11F); D89–D92 | `4dea0ad` |
| C3.22 | "Start full render" | the same reel, v1: final, clean and exact 56 s version, project ZIP, a sound master at one constant level | this commit |
| C3.23 | "please start with this new video and make sure this video should have 3d scene very creative and eye catchy in the hook and in overall video… share with me files and plan" (+ a kit ZIP) | `aroundtricity/07_chandigarh_aisa_hota`: two `.esp`, eight 3D scenes as test stills, the edit on stand-in maps, plan and storyboard (§11G); D93–D97 | `dd3b7ec`, `a2216d1`, `c6f403f`, this commit |
| C3.24 | "Start full render", then the ZIP with both map renders | Renders checked and tracked, lines on the real roads, silent moving draft sent, the full 3D render of 1,534 frames started | `557b58d`, this commit |
| C3.25 | "and also added the elevanlabkey" | Rudra's voice on the picture's beats, captions from the real words, 23 sounds made in code, a music proposal from the channel's own scores, two drafts with sound sent; new tools `voice_clear.py`, `music_beats.py`; D98, D99 | `2747f40`, this commit |
| C3.26 | "Use the music" | The music of the draft goes into the finals; the finishing chain was tried on the draft | this commit |
| C3.27 | "check the 3D render progress" | `aroundtricity/07_chandigarh_aisa_hota` v1: the final, the exact 58 s version, both clean, project ZIP; the hand fan fixed and measured; D100 | `da12126`, this commit |
| C3.28 | "go through with complete kit and start with : 01_Before_Earth_Studio.txt" | `aroundtricity/08_leisure_valley`: four `.esp` (480 frames) with gates, steps, framing picture and moving guide; `head` in `shots.ts`; D101–D103 | this commit |
| C3.29 | the four map renders of `08_leisure_valley` | checked, tracked and in the edit; voice, five 3D scenes, sound, music proposal and gates as a moving draft; D104–D107 | this commit |
| C3.30 | "hooks seems not that much have curiosity so can you think about the hook" | a new 8 s hook for `08_leisure_valley` (one 3D shot, new line and sounds), draft v2; D108–D110 | `b28bc5a` |
| C3.31 | "Start full render", then "please wait until the another project is rendering" | the hook is accepted; finals prepared; the render waits for the free GPU server; D111 | `8f01120` |
| C3.32 | "I think GPU is free now" | `aroundtricity/08_leisure_valley` v1: the final, the exact 58 s version, both clean, project ZIP; 1,318 full-size 3D frames; each video with and without the music proposal; D112 | `e860455`, `6947b34`, `a2e4d97` |
| C3.33 | "make the ghaati not that much deep" | `aroundtricity/08_leisure_valley` v2 draft: the 3D valley at 47 % of its depth, before/after sheet and moving draft; D113 | `1306b53` |
| C3.34 | "Start full render" | `aroundtricity/08_leisure_valley` v2: 726 new 3D frames, eight videos, report, project ZIP; only the valley scenes differ from v1 | `9a25bfe` |
| C3.35 | "here is the new video production kit please start with : 00_START_HERE.md" | `aroundtricity/09_sukhna_190`: four supplied `.esp` checked, heights corrected in `_v2` copies (750 frames), gates, steps, framing picture and guide from satellite pictures; D114, D115 | `135f089` |
| C3.36 | "E1 opens fine" | the import test passed; the `_v2` files are frozen | `5da76bf` |
| C3.37 | the four renders, "I didn't add the KML by mistake so please add the icon at your end" | renders checked, icons from the tracked camera, voice, 3D scenes, edit and sound as a moving draft; D116–D119 | this commit |
| C3.38 | "can we show the dam locations in the map that would make it more informative video ?" | 13 dam walls found in the owner's frames, 3D pins, four published names, draft v2; D120, D121 | this commit |
| C3.39 | "make this bit similar to real sukna lake … in this area there are around 190 dams … from the sukna actual location … hook can bit improved" | draft v3: mud-wave opening over the real land, real-looking lake, the lake's catchment on maps E2 and E4 and in 3D with 190 marks; D122–D124 | this commit |
| C3.40 | "reduce this water depth around 35% and once you done, start the full render" | the 3D lake at .65 of its depth in both scenes, before/after picture, sample test, full-size 3D render approved; D125 | `d2d2c21` |
| C3.41 | "check the 3D render progress" | 1,426 frames done and checked, masters, watch copy; 14 lake frames corrected | `3a05924` |
| C3.42 | (the GPU became free) | 14 lake frames, eight final files, checks, report, package: **v1** | this entry's commit |
| C3.43 | "can you just bit improve bit more and make more clear starting hook animation" | a new opening scene (flood of mud, SUKHNA, 190, BAANDH?), moving draft, before/after; D126 | this entry's commit |
| C3.44 | "Start full render" (the new opening) | 169 frames at full size, only the changed parts of the film rendered again, eight v2 files checked and delivered | this entry's commit |
| C3.45 | "voice is little breaking here … share me only the clean version" | the cut in the voice moved to the breath, new mix, clean v3; D127 | this entry's commit |
| C3.46 | "Keep the music" | Sukhna 190: music approved, the clean v3 is final; documents only | this entry's commit |
| C3.47 | "here is the new topic please start with : Start with 01_BEFORE_EARTH.txt" | `aroundtricity/10_rose_to_pca`: five supplied `.esp` checked (750 frames), E01 corrected in a copy, checklist, guides, D128 | this entry's commit |
| C3.48 | "here is the esp exported files link … hook needs a attractive and stunning animation … there was a hint" | `aroundtricity/10_rose_to_pca`: the reel on the five renders, 3D hook with a hint, drop icons, sound, draft v1, D129, D130 | this entry's commit |
| C3.49 | "Start full render"; "check the 3D render progress" | `aroundtricity/10_rose_to_pca` v1: final files, cover, report, project ZIP, D131 | this entry's commit |
| C3.50 | the Dhanas Lake kit: "both hooks more factful and interesting", "very stunning and realistic" opening | `aroundtricity/11_dhanas_lake`: three `.esp` files, both hooks as moving drafts, D132, D133 | this entry's commit |
| C3.51 | (five sites allowed) | the Dhanas Lake claims read in the original, `facts.md` | this entry's commit |
| C3.52 | "Approve both hooks" | `aroundtricity/11_dhanas_lake`: the whole reel as a moving draft, new line 8, D134–D137 | this entry's commit |
| C3.53 | the follow and subscribe call "in a very creative way", "another secret" after the fish hint | `aroundtricity/11_dhanas_lake`: draft v2 (60 s), D138–D140 | this entry's commit |

**Template for a new entry here** (mirror it in `HANDOFF.md` Part C):
```markdown
### CN.M · YYYY-MM-DD · "<owner's request>"
- **Done:** …
- **Result / numbers:** gates, render frames + glitch count, loudness, measurements
- **Commits:** `<hash>` <title>
- **Decisions:** D<n> (if any)
- **Asked the owner / open:** …
```

## 17. Rules that apply to map videos

These come from `CLAUDE.md` and the owner.
- **Owner's workflow:**
  - short answers, one question at a time;
  - **never delete a version** (new names `_v1`, `_v2`…, and a `VERSION` file);
  - **numbers instead of opinions**, with before/after from the same moment;
  - **the owner is the final judge.**
- **Channel first:** ask which channel unless the owner said. Use `npm run new-video`.
- **Rendering:**
  - render in the cloud sandbox, only with `scripts/cloud_render.sh`, never with `--concurrency>1` in one process;
  - `npm run gates` must show `hard=0` before any render.
- **Shared engine files:** if one changes, re-run the gates of **every** video and compare the counts (13 other videos: 75,
  18, 22, 2, 8, 0 × 8).
- **Before a commit** that touches assets or channels: `npm run catalog` must PASS, then `bash scripts/sync_skill.sh`.
  Edit `shorts/`, never the skill's `code/` snapshot.
- **Public repo:**
  - never commit secrets or personal details (no Drive links, no keys, no emails);
  - never commit Earth Studio frames or other channels' frames;
  - keep Google's on-screen attribution and credit OSM.
- **Language:** English for code, files and docs. Hinglish voice when the owner asks, with Hindi words and Indian names in
  Devanagari (D56, D61).
- **Ask first** before outward or irreversible changes (repo visibility, default branch, pull requests) and before
  environment changes (network hosts).
- **Git:** each session commits and pushes only on its own branch (session 2: `claude/modest-maxwell-0rmhhy`; session 3:
  `claude/eager-faraday-obnjq9`). Session 1 work is on `claude/determined-fermi-sv7xkc` (the GitHub default branch).

## 18. Checklist for the next map video

1. Ask the channel; pick the topic (§15); `npm run new-video -- <channel> <NN_name>`; `KIND` = `map`.
2. `facts.md` with sources and coordinates (`EST` for guesses); `PSYCH.md` beats.
3. Script (`script.txt`, or `script_pairs.txt` for Hinglish with Devanagari names) → voice candidates measured → full
   take at 1.1–1.15 → `tighten.py` → `timeline.py`.
4. Places from OSM (`places.ts`); `map.ts` with fovV 20, word-timed overlays, `look: 'clean'`, a bed, and `ground` if inland.
   Plan camera keys **above the terrain**.
5. Gates `hard=0` → stand-in render → review sheets → fix weak moments → send the stand-in preview + `.esp` +
   `ges/README.md` to the owner.
6. Footage arrives → frames in `public/ges/<dir>/` → `map_track.ts` → trace `EST`s → fit the ground → `retime` misses →
   `ges_motion.py` → gates → render `Video` → `map_cues.ts` → `mix.py` → `sheet.py` / `moments.py`.
7. Deliver, ask one question, update `HANDOFF.md` and this file, `npm run catalog`, `sync_skill.sh`, commit, push.

# HANDOFF: CatchMyCash animated shorts kit

Last updated: 2026-12-15. The latest commit is `3f698bd` on branch `claude/determined-fermi-sv7xkc`, which is also the GitHub
default branch. Read this file first, then `CLAUDE.md`, then the skill (`.claude/skills/catchmycash-shorts-kit/SKILL.md`).

---

## 1. Project goal

The repository `dineshbrst-creator/catchmycash-backend-vd` holds **no backend code**, despite its name. It is the home of the
**CatchMyCash animated-shorts studio**: a Claude Code skill plus a working code project. The owner wants three things:

1. **Viral-style animated story shorts** for YouTube Shorts, Instagram Reels and TikTok. They use flat 2D characters in a 3D
   toon world, built with Three.js, @react-three/fiber and Remotion, and are written, checked and rendered by Claude.
2. **One kit that runs per channel.** The owner has many area-specific channels:
   - plains (Chandigarh / Tricity): the cast as currently drawn;
   - mountains (Himachal): the cast wears the Himachali (Kullu) topi;
   - global channels: the same kind of characters, plus new objects such as a fighter jet.

   Each region will get its own environment: a Chandigarh set and a Himachal set, both still to be built.
3. **A growing, categorised library** of the owner's own characters and objects:
   - It must install into any Claude Code account.
   - It should eventually hold "tons of objects".
   - The owner may later **sell** assets from it.

The first video is the story of James Ritty's cash register (`02_ritty_register`). It was made with the owner's pasted
"VERSION 6 — MASTER PROMPT v2 (premium light)" workflow (section 8).

---

## 2. Status at a glance

| Area | State |
|---|---|
| Skill v1 (complete main skill, before channels) | **Done and frozen** in `.claude/skills/catchmycash-shorts-kit-v1/` |
| Skill v2 (channel based) | **Done**: `.claude/skills/catchmycash-shorts-kit/` |
| 4 channels (moneymetershow, aroundtricity, widecreators, fourthalphaprofile) | **Folders done; briefs are DRAFTS** (Instagram can't be read from the sandbox) |
| Ritty cash register short | **v1 rendered**; v2…v6 wait for the owner's reference frames (master prompt Step 9) |
| Rail kit (steam train + station) | **v2 done** (real 4-4-0 proportions) |
| Himachal wardrobe (Kullu topi) | **Done** |
| Asset registry, catalogue, install and scaffold scripts | **Done** |
| Chandigarh set, Himachal set, fighter jet | **Planned** (registered, not built) |
| Voice-over / music | **None yet**: captions use estimated word timings |

---

## 3. Repository map

```
/                                     repo root
├── HANDOFF.md                        this file
├── CLAUDE.md                         project rules + quick facts for every Claude session
├── .gitignore                        node_modules/ out/ .env .env.* .DS_Store
├── .claude/skills/
│   ├── catchmycash-shorts-kit/       SKILL v2 (channel based): the one to use
│   │   ├── SKILL.md, VERSION
│   │   ├── channels/INDEX.md         all channels (generated)
│   │   ├── channels/<id>/README.md   one channel: brief, MAIN kit, global extras, videos (generated)
│   │   ├── channels/<id>/main/cast.jpg  main-cast preview in the channel's wardrobe
│   │   ├── global/                   GLOBAL library: CATALOG.md (generated), CHANNELS.md, ASSET_STANDARD.md, README.md,
│   │   │                             characters/ (cards + cast_sheet.png), environments/ENVIRONMENTS.md, previews/
│   │   ├── references/01..08_*.md    workflow, story formula, camera grammar, shapes, agent team, checks, light
│   │   └── code/                     SNAPSHOT of shorts/ (made by scripts/sync_skill.sh; never edit by hand)
│   └── catchmycash-shorts-kit-v1/    SKILL v1, FROZEN copy of the skill at commit 10ca476 (never edit)
└── shorts/                           the WORKING project (edit here)
    ├── CODE_README.md                how the code works, commands, file table
    ├── package.json                  scripts: gates, catalog, new-channel, new-video, still, preview, studio…
    ├── remotion.config.ts            @story alias -> the VIDEO folder; REMOTION_LOOK=full swaps chars/ for chars_full/
    ├── render.command                Mac double-click render (lists example + channel videos)
    ├── scripts/                      cloud_render.sh, catalog.ts, gates.ts, video_dir.ts, new_channel.ts, new_video.ts,
    │                                 sync_skill.sh, install_kit.sh, estimate_timeline.py
    ├── src/engine/                   GLOBAL library + engine
    │   ├── chars/, chars_full/       16 characters (LOOKS, SHAPES, hats incl. topi), rig, faces (lite / full look)
    │   ├── camera/                   camera solver (HAT_TOP / HAT_W per hat), takes API
    │   ├── check/                    gates: LOGIC, FLOOR, CAMIN, CAMFACE, CROP, OCCL, FGBLOCK
    │   ├── kits/                     grocery (market), downtown (street, cars), saloon (saloon, NCR front, workshop,
    │   │                             steamship, engine room, Cashier prop), rail (train + station)
    │   ├── objects/                  new standalone objects: <group>/<subgroup>/<name>/ (empty so far)
    │   ├── library/                  registry.ts (every asset), wardrobe.ts (styles), channels.ts (profile type +
    │   │                             presets), lineup.ts (cast line-ups)
    │   ├── look/                     light, sky, procedural textures (draw.ts)
    │   └── tools/                    sheet.py (contact sheets + motion report), timeline.py (voice -> timeline)
    ├── src/channels/                 one folder per REAL channel (v2)
    │   ├── index.ts                  list of channel profiles (new_channel.ts edits it)
    │   ├── _new/                     template for a new channel
    │   └── <id>/                     profile.ts (MAIN kit + wardrobe), BRIEF.md, assets/, videos/00_cast/
    ├── src/videos/                   example / showcase videos (global):
    │                                 _template, 00_cast_sheet, 00_cast_himachal, 01_example, 02_ritty_register, 03_rail_showcase
    ├── v1_contact_sheet.jpg, rail_showcase_sheet.jpg, rail_showcase_sheet_v2.jpg, rail_before_after_v1_v2.jpg
    └── out/                          renders (gitignored, NOT pushed: see section 10)
```

---

## 4. What's done, in order

| # | When | Commit | What |
|---|---|---|---|
| 1 | 12-14 | — | "check my catchmycash project": the repo was empty (created that day, public). Owner told to keep secrets out of a public repo. |
| 2 | 12-14 | `f0875ff` | Installed the uploaded `animated-shorts-kit.zip` as a **project** skill (read it first: no network calls, no hidden instructions). Added `.gitignore`. The first push failed with 403; it worked after the owner reconnected GitHub. |
| 3 | 12-14 | `ceae1f3` | **Ritty short v1** built with the master prompt (story, fact-check, script, plan). Copied the kit code to `shorts/`, video `02_ritty_register`. Added the saloon kit: saloon, street front, NCR front, workshop, steamship deck + engine room, and the **Incorruptible Cashier** prop. |
| 4 | 12-14 | `d59f081` | **`scripts/cloud_render.sh`**: glitch-free rendering in the sandbox (section 7, decision D3). v1 re-rendered: 1,695 frames, **0 glitches**, about 8 min on 4 cores. |
| 5 | 12-14 | `e4c4b13` | **Edition 1**: the owner's own restyled version. 16 characters with new ids, colours, accessories and head shapes. Market and town signs and ads rewritten. Skill renamed `catchmycash-shorts-kit`. Added the `00_cast_sheet` video and "make your own" docs. |
| 6 | 12-14 | `5ff7168` | **Rail kit v1**: 4-4-0 steam loco + tender (lettered CATCHMYCASH) + coaches, "Maple Creek" countryside station, smoke and steam; demo `03_rail_showcase` (10.5 s, 315 frames, 0 glitches). |
| 7 | 12-14 | `1cfef3c` | **Rail kit v2**: rebuilt to real 1870s 4-4-0 proportions (section 6), thin wheel fenders instead of giant half-discs, smokebox door, cab windows, pipes, arch-bar trucks, rails with head/web/foot, textures at 2×. The demo switched to day light. v1 kept in git history and in `out/`. |
| 8 | 12-15 | `10ca476` | **Asset library + channels (first form)**: Kullu topi hat, `wardrobe.ts` (plain, himachal), `channels.ts` (plain, himachal, global), `registry.ts`, `catalog.ts`, `sync_skill.sh`, `install_kit.sh`, `00_cast_himachal`, and library docs (README, CHANNELS, ASSET_STANDARD, CATALOG, previews). |
| 9 | 12-15 | `3f698bd` | **Skill v1 frozen + skill v2 (channel based)**: per-channel folders for 4 channels, each with a `00_cast` preview video. Skill `channels/` pages and `library/` renamed to `global/`. Also `new-channel` / `new-video`, `VIDEO=<channel>/<video>`, the lineup helper, channel checks in the catalogue, and `install_kit.sh --with-v1`. |

### Latest check results (all at `3f698bd`)

| Video (`VIDEO=`) | Hard failures | Warnings |
|---|---|---|
| `moneymetershow/00_cast`, `aroundtricity/00_cast`, `widecreators/00_cast`, `fourthalphaprofile/00_cast` | 0 | 0 |
| `00_cast_sheet`, `00_cast_himachal`, `01_example` | 0 | 0 |
| `02_ritty_register` | 0 | 75 (80 before the edition; mostly background faces slightly cut at the frame edge) |
| `03_rail_showcase` | 0 | 18 |

`npm run catalog`: **PASS**: 30 assets, 4 channels, 0 errors, 13 warnings:
- 7 assets have no preview yet: market, downtown, saloon, workshop, steamship, cash-register, car.
- 2 main assets are still planned: `env.chandigarh` for aroundtricity, `obj.fighter-jet` for widecreators.
- 4 channel briefs are drafts.

A fresh install with `install_kit.sh --with-v1` was tested: a new Himachal-area test channel and its first video passed the
gates and rendered with topis.

### Rendered and measured

**Ritty v1** (`out/02_ritty_register_lite_preview_v1.mp4`, 56.5 s):
- Motion report: 18 cuts, 23 pops, 0 freezes.
- Known v1 issues:
  - The hook wide shot is too far, so the pocketed coin isn't readable.
  - "The bar was full" looks half empty.
  - Ritty and Patterson are too small in "money matched" and NCR, and the calendar flip isn't visible.
  - Timings are estimated (no voice).
  - Location changes are hard cuts, not dissolves.
  - The town still looks 1930s.
  - The dial's bottom numbers are crowded.

**Rail v2** (`out/03_rail_showcase_lite_preview_v2.mp4`): 315 frames, 0 glitches, 5 motion notes (1 small steam pop). The
train is about 41 m long with 3 coaches, so the last coach runs past the end of the platform, as at a real small station.

---

## 5. In progress / waiting on the owner

1. **Channel briefs (asked, no answer yet).** The last question to the owner was: *"What is each channel about, in one line
   each (topic, language, audience)?"* Instagram is blocked from the cloud sandbox (`getaddrinfo ENOTFOUND www.instagram.com`),
   so topics are guesses from the names:
   - **moneymetershow**: money / personal-finance stories (guess). Main cast: gent, tycoon, owner, worker, miss, lady. Sets:
     market, downtown. Objects: cash-register, car.
   - **aroundtricity**: local stories from Chandigarh, Mohali and Panchkula (guess; "Tricity" is the usual name for the three
     cities). Area preset: plain. Main cast: owner, lady, worker, granny, dandy, miss, officer, tyke. Sets: chandigarh
     (planned), downtown, market. Objects: car.
   - **widecreators**: topic unknown. Placeholder main kit: dandy, miss, gent, tinker, shopgal, tyke; sets downtown, workshop,
     rail-station; objects steam-train, car, fighter-jet (planned).
   - **fourthalphaprofile**: topic unknown. Default main kit: owner, lady, worker, granny, dandy, miss; sets downtown, market;
     object car.

   When the owner answers:
   1. Update `shorts/src/channels/<id>/profile.ts` and `BRIEF.md`, and set `status: 'confirmed'`.
   2. Run `npm run catalog`.
   3. Re-render `main/cast.jpg` if the main cast changed.
   4. Run `bash scripts/sync_skill.sh`, then commit.
2. **Master prompt Step 9 (open since v1).** The owner was asked for ~20 frames (or 3–5 videos) of the channel the Ritty short
   should look like. None sent yet.
3. **Repo visibility (asked, no answer).** The repo is **public**, so the paid starter kit's engine and all assets are visible
   to anyone. If assets will be sold, the repo should be private. Making it private is the owner's decision (GitHub settings).
   Don't do it unasked.
4. **Default branch (offered, no answer).** GitHub made `claude/determined-fermi-sv7xkc` the default branch because it was the
   first push. Creating a `main` branch was offered.
5. **Himachal channel.** The owner has a Himachal channel but hasn't named it. Create it with
   `npm run new-channel -- <handle> --area himachal --name "…" --url <link>`.

---

## 6. Next steps (suggested order)

1. Fill in the four channel briefs from the owner's answer (section 5.1).
2. **Build `env.chandigarh`**, the main set for aroundtricity and the plains preset. It is registered as planned at
   `kits/chandigarh/`: modernist sector blocks, roundabouts, wide tree-lined roads, a market plaza. Follow
   `global/ASSET_STANDARD.md`:
   - a showcase video;
   - gates with 0 hard failures;
   - a cloud render with 0 glitches;
   - a preview image;
   - `npm run catalog` PASS;
   - `sync_skill.sh`.
3. **Build `env.himachal`**: hill town with slate-roof wooden houses, terraced fields, deodar trees, a mountain road, a temple
   and snow peaks (registered as planned at `kits/himachal/`).
4. **Build `obj.fighter-jet`**, an original design (registered as planned at `objects/vehicles/air/fighter-jet/`): folding gear,
   afterburner, optional missiles, a cockpit with a pilot. Model it from real dimensions × 0.68, like the train.
5. Render previews for the 7 assets that have none, so channel pages and the catalogue show them.
6. Ritty short v2…v6 once reference frames arrive:
   1. Measure brightness, shadow area, saturation, contrast, line thickness and character shapes for theirs and ours, in one table.
   2. Fix the biggest difference, keeping every version.
   3. Also fix the known v1 issues (section 4), add a voice-over (`src/engine/tools/timeline.py` builds the timeline from a
      real voice), and use dissolves at location changes.
7. First real video per channel: `npm run new-video -- <channel> 01_<story>`, following the skill's channel-first workflow.
8. Selling preparation:
   - Get the starter-kit author's permission for `kit-derived` assets, or replace them with original ones.
   - Decide repo visibility.
   - A pack = registry entries + their folders + previews.

---

## 7. Key decisions and why

| # | Decision | Why |
|---|---|---|
| D1 | Skill installed **in the project** (`.claude/skills/`), not in `~/.claude/skills` | The owner asked for "this project only". `install_kit.sh --personal` exists for an account-wide install. |
| D2 | **Work in `shorts/`**; the skill's `code/` is a snapshot made by `scripts/sync_skill.sh` | The skill folder stays complete on its own (portable, installable elsewhere) while day-to-day work happens in a normal project folder. |
| D3 | **Render in the cloud sandbox, always**, with `scripts/cloud_render.sh` (parallel processes at `--concurrency=1` each, joined with ffmpeg, then a glitch count) | Owner's choice ("cloud sandbox always"). In headless Chromium with SwiftShader, `--concurrency>1` in one process garbles about 1 frame in 5. Measured on frames 0–59: c1 = 0 bad, c2 = 4, c3 = 6, angle c3 = 4, 3 processes × c1 = 0. |
| D4 | **Lite** light by default | Owner chose "soft" in master prompt Step 4. Full stays available (`REMOTION_LOOK=full`). |
| D5 | Story = **James Ritty's cash register** | Picked from 5 ideas for the brand fit (CatchMyCash). Fact-checked: Dayton saloon; 1878 steamship propeller counter; patent 4 Nov 1879; sold 1881 to Jacob Eckert; NCR under John H. Patterson from 1884. The unconfirmed "$1,000 sale" claim was left out. Bartender lines are dramatized. |
| D6 | **Edition 1**: new ids + restyles, and the honest licensing caveat | The owner wanted "my modified version… to avoid the copyright claim" without losing quality. Two old ids were real inventors' surnames, so all ids became generic roles. The owner was told plainly that cosmetic changes don't change licensing, which is why every asset carries `origin: 'original' \| 'kit-derived'`. |
| D7 | Interior furniture **scaled to 1.4 m characters** (bar 0.72 m, tables 0.58 m, Cashier at scale 0.75) | The 1.15 m bar hid the faces (OCCL failures). |
| D8 | Rail kit modelled from **real dimensions × 0.68** and checked against a real 1870s 4-4-0 | v1 looked like a toy because the proportions were off: track width +64 %, boiler +35 %, body width +34 %, coach length −32 %. v2 is within ±5 % on every part. |
| D9 | Rail demo in **day** light, not golden hour | Measured on the train shots: +13–15 % contrast and +20–33 % sharpness, and the owner asked for "crisp" and "clear". |
| D10 | **Wardrobe styles override `Look` fields once per video** (`applyStyle`); a second, different style throws | Character textures are painted once and cached, so a style must be applied before anything draws, and only one per render. |
| D11 | Every new hat needs **camera sizes** (`HAT_TOP` / `HAT_W` in `camera/camera.ts`); unknown hats fall back to the tallest | The first Himachal render was black: the missing `topi` entry gave NaN framing. |
| D12 | **Registry = single source of truth** (`src/engine/library/registry.ts`); `npm run catalog` must PASS | The owner wants everything categorised, reusable and sellable. The catalogue fails on unregistered folders, missing files or exports, and unknown ids. |
| D13 | Skill **v1 frozen as a separate skill** (`catchmycash-shorts-kit-v1`, "use only when asked"); v2 keeps the main name | The owner asked to keep the complete main skill as version 1. A different name and a "use only when asked" description stop both skills from triggering on the same request. |
| D14 | Channels hold a **profile that lists MAIN asset ids**, not copies of asset code; everything else is GLOBAL | The owner wants per-channel MAIN kits plus a global pool "not necessarily required". Copying code per channel would split fixes. A channel-only asset lives in `src/channels/<id>/assets/` until a second channel needs it, then moves to the global library. |
| D15 | Skill `library/` renamed **`global/`**; added a skill-level `channels/` | Matches the owner's mental model: "main" per channel, "global" for the rest. |
| D16 | Channel ids = **channel handles** (`aroundtricity`…); video ids `VIDEO=<channel>/<NN_name>` | Unambiguous, and they map straight to the Instagram handle and folder. Example videos keep plain ids (`02_ritty_register`). |
| D17 | Every video's **`stage.ts` imports `./channel` first** (as well as `set.tsx`) | The gates read `stage.ts`, not `set.tsx`, so without this the gates checked plain hats while the render drew topis. |
| D18 | Scaffolding (`new_channel.ts`, `new_video.ts`, `gates.ts`) written in **Node/TypeScript**, not sed or bash | Works on Mac, Windows and Linux. The owner may install the kit in other accounts and on other machines. |
| D19 | Channel briefs written as **marked drafts** instead of blocking | Instagram is blocked in the sandbox. The structure works now, and the owner confirms the content later. |
| D20 | No outward changes without asking (repo visibility, default branch, PRs) | Those are the owner's decisions. Both questions were asked and are still open. |

---

## 8. Complete context of the conversation

### 8.1 The master prompt (pasted by the owner, being followed for the Ritty short)

"VERSION 6 — MASTER PROMPT v2 (premium light)": Claude acts as the owner's animated-shorts producer.
1. Welcome.
2. Language: **English**.
3. Skill installed? (Yes, read SKILL.md, 01_WORKFLOW, 02_STORY_FORMULA, 08_PREMIUM_LIGHT.)
4. Light: Lite or Full → **Lite ("soft")**.
5. Story ("anything" → 5 ideas offered → **"the cash register one"**). Fact-check it and check whether someone already made
   it: no animated Ritty short was found, but TikTok and YouTube couldn't be searched from here.
6. Script, 45–65 s with the hook formula → owner said **"fime"** (fine).
7. Plan: reuse the kit, cast, sets, shot list, build steps, time estimate → owner said **"ok"**.
8. Build v1, run the checks, ask where to render → **"cloud sandbox always"**. Watch the whole preview (contact sheets every ~0.5 s).
9. **"Don't ask, measure"**: get ~20 reference frames, measure theirs and ours with code in one table, and fix the column
   that is most off. **← open, waiting for frames.**
10. Repeat render → measure → fix up to v6. When a problem won't go away, find the cause first.

**Rules (still in force):**
- short answers;
- one question at a time;
- never delete a version;
- numbers instead of opinions;
- before/after always from the same moment;
- the owner is the final judge.

### 8.2 The Ritty script (v1, approved)

The full text with `[shot]` markers is in `shorts/src/videos/02_ritty_register/script.txt`: 15 beats, about 200 words, 56.5 s.
- **Beats:** hook, bar, short, shrug, ship, engine, idea, work, keys, laugh, matched, name, sold, ncr, ending.
- **Hook:** "He built a machine just to catch his own bartenders stealing from him."
- **Ending:** "…where nobody was shrugging anymore."
- **Cast:**
  - Ritty = `owner`;
  - brother John = `fixer`;
  - bartenders = `dandy` + `barkeep`;
  - customers = `cowpoke`, `miss` and others;
  - ship engineer = `worker`;
  - Jacob Eckert = `gent`;
  - John Patterson = `tycoon`.
- **Sources used:** Wikipedia (James Ritty; Cash register), National Inventors Hall of Fame, invent.org, American Heritage,
  Retail Brew, History-Computer.

### 8.3 Everything the owner asked, in order

1. "check my catchmycash project". The repo was empty, which the owner was told.
2. "Install this skill for this project only… we can use this repo for this project as well". Done (D1).
3. "I reconnected GitHub, push it now". Pushed.
4. The master prompt, then the answers "english", "soft", "anything", "the cash register one", "fime", "ok",
   "cloud sandbox always". Ritty v1 was built and rendered (section 4).
5. "Modify a little the existing skill characters and objects so I can use them freely as my modified version… don't affect
   the quality… push the skill and code so I can reuse them… I will ask for new characters/objects later." Edition 1 (D6).
6. "Create new objects like a train… it should be really stunning by design." Rail kit v1.
7. "Why is the train not close to the real one… make it more accurate and crisp… without impacting any other components."
   Rail kit v2 (D8, D9). The other videos' check results are unchanged.
8. Area-specific channels:
   - plain/Chandigarh with the cast as now;
   - Himachal with the Himachali cap;
   - one environment per area, to be generated later;
   - a global channel with new objects like a fighter plane;
   - everything categorised and reusable in any Claude Code account, possibly sold.

   Result: the library, wardrobe, channels, registry and catalogue (commit `10ca476`).
9. "Copy the complete skill and keep it as version 1, create version 2 (channel based)… main per channel, the rest global
   but not necessarily required". The owner gave 4 example channels: instagram.com/moneymetershow, /aroundtricity,
   /widecreators, /fourthalphaprofile, and has many more. Result: skill v1 frozen and v2 built (commit `3f698bd`).
10. "Write a HANDOFF.md… update CLAUDE.md with the project information… commit and push both". This file.

### 8.4 Other context

- The owner also has a "CatchMyCash Home Page Redesign" artifact in their claude.ai account. It is unrelated to this repo so far.
- Assets fall into two groups:
  - **Original (yours outright):** the saloon kit (saloon, NCR front, workshop, steamship deck + engine room), the
    Incorruptible Cashier, the rail kit (train + Maple Creek station), the Himachal topi style, and the planned Chandigarh,
    Himachal and fighter-jet assets.
  - **Kit-derived (came from a purchased starter kit with no license file):** the 16 characters (restyled), the market,
    downtown and car. Selling them needs the kit author's permission.

---

## 9. How to run things (from `shorts/`)

```bash
npm install                                            # once (Node 22 works)
VIDEO=02_ritty_register npm run gates                  # checks; must show "hard=0" before any render
VIDEO=aroundtricity/00_cast npm run gates              # channel video ids are <channel>/<video>
npm run catalog                                        # validates registry + channels, regenerates the skill's pages
npm run new-channel -- <id> --area plain|himachal|global --name "Name" --url <link> [--region "text"]
npm run new-video -- <channel> 01_my_story
bash scripts/cloud_render.sh aroundtricity/00_cast out/x_v1.mp4 Preview lite 4   # sandbox render, reports glitches
python3 src/engine/tools/sheet.py <video.mp4> <outdir> 0.5                         # contact sheets + motion report
bash scripts/sync_skill.sh                             # copy shorts/ into the skill's code/ and re-run the catalogue
bash scripts/install_kit.sh <other-project> [--personal] [--with-v1]               # install the kit elsewhere
```

Stills (cloud):

```bash
VIDEO=<id> npx remotion bundle src/index.ts --out-dir /tmp/b
npx remotion still /tmp/b Preview out/x.png --frame=30 --browser-executable=/opt/pw-browsers/chromium --gl=swangle
```

---

## 10. Gotchas

- **`out/` is not pushed.** The renders exist only in the cloud container that made them and are lost when it is reclaimed:
  - `02_ritty_register_lite_preview_v1.mp4`
  - `03_rail_showcase_lite_preview_v1.mp4` and `_v2.mp4`
  - `cast_*.png` and review sheets

  Committed contact sheets live in `shorts/*.jpg`, and previews in the skill.
- **Never** plain `remotion render --concurrency>1` in the sandbox (D3).
- `SHOT_START` is in **frames**; `SHOT_REAL` is in **seconds**. Mixing them up made every shot use the same take once.
- The FGBLOCK gate misfires on far extras near the camera plane: move the extra or change the camera angle.
- Characters are 1.4 m tall and stand at y = 0 (FLOOR gate). Furniture must suit that height (D7).
- A new hat or garment must be drawn in **both** `chars/charparts.ts` and `chars_full/charparts.ts`, and needs camera sizes (D11).
- The older example videos (`00_cast_sheet`, `01_example`, `02_ritty_register`, `03_rail_showcase`) were made before channels.
  They have no `channel.ts` and use the plain cast. Copies made from `_template` or with `new-video` do have one.
- `tsc` shows existing JSX/R3F typing errors in the engine. Remotion bundles without type-checking, so ignore them.
- `sync_skill.sh` only adds and overwrites files in `code/`. If you delete or rename a file in `shorts/`, delete it from the
  skill's `code/` too.
- The cloud environment has a stop hook that asks for untracked files to be committed and pushed (`out/` is ignored, so renders
  are fine).
- Instagram (and most non-allowlisted hosts) can't be reached from the sandbox.
- The repo is **public** (section 5.3).

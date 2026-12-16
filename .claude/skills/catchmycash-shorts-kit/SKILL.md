---
name: catchmycash-shorts-kit
description: CatchMyCash shorts kit VERSION 2 (channel based). Make viral-style 2D-character / 3D-world animated story shorts (YouTube Shorts, Instagram Reels, TikTok) with Claude, Three.js and Remotion FOR A SPECIFIC CHANNEL (moneymetershow, aroundtricity, widecreators, fourthalphaprofile, or a new one). Each channel has its own folder with its brief and MAIN kit (characters, wardrobe such as the Himachali topi, sets, objects); everything else is a GLOBAL library available to every channel. Use when someone wants to plan, script, build, check, render or improve an animated short, add a channel, or add new characters, sets or objects. (Version 1, the frozen pre-channel skill, is catchmycash-shorts-kit-v1: use it only when asked.)
---

# CatchMyCash Shorts Kit — VERSION 2 (channel based)

A reusable mini studio for animated story shorts: flat 2D characters in a 3D toon world, built with Three.js + Remotion.
Version 2 organises everything **by channel**:

- **`channels/<id>/`**: one folder per channel. It holds the brief and the **MAIN** kit, meaning the characters, sets and
  objects that channel uses all the time, in its own wardrobe. It also has a main-cast preview and the channel's videos.
- **`global/`**: everything else (16 characters, sets, objects, styles). Every channel can use it, but none of it is required.

Version 1 is frozen in `catchmycash-shorts-kit-v1` (do not edit it).

## What is inside
| Folder | What | Read it when |
|---|---|---|
| `channels/INDEX.md` | All channels: handle, area, wardrobe, topic, MAIN-kit size, videos, draft / confirmed | **Always first**: which channel? |
| `channels/<id>/README.md` | One channel: brief, MAIN kit (with `main/cast.jpg`), global extras, videos, commands | Making anything for that channel |
| `global/CATALOG.md` | Every asset (`char.*`, `style.*`, `env.*`, `obj.*`) with status, origin, preview, and the channels that have it as MAIN | "What do we have?" |
| `global/CHANNELS.md` | Channels, area presets (plain, himachal, global), wardrobe styles; how to add a channel or a style | New channel / new style |
| `global/ASSET_STANDARD.md` | Folder layout (global vs channel-only), build rules, quality gate, selling rules | Before building ANY new asset |
| `global/characters/`, `global/environments/` | Character cards + cast sheet; sets, props, palette, how to build new sets | Casting, building sets / objects |
| `references/01_WORKFLOW.md` | The 4-step method + versions, render, checks | Always |
| `references/02_STORY_FORMULA.md` | Hook, story arc, details, ending, captions, sound | Writing the script |
| `references/03_CAMERA_GRAMMAR.md` | Measured camera rules | Planning shots |
| `references/04_SHAPE_GUIDE.md` | Character shapes, proportions, line weight | Building/editing characters |
| `references/05_AGENT_TEAM.md` | Prompts for the agent team, the director and the judge | Improving a version |
| `references/06_CHECKS.md` | Logic + framing checklists and hard gates | Before every render |
| `references/07_BASIC_LIGHT.md` / `08_PREMIUM_LIGHT.md` | Light rules; premium light Lite / Full; measure → compare → prompt | Lighting |
| `references/09_MAP_VIDEOS.md` | Map videos: satellite camera, overlays, Google Earth Studio project, stand-in preview | Geography / map shorts |
| `code/` | The working studio: read `code/CODE_README.md` | Building / rendering |

## How to work with the user
0. **Channel first.** Ask which channel the video is for, unless the user already said, then read `channels/<id>/README.md`.
   - Follow its brief: language, tone, topic, audience.
   - Cast from its MAIN characters, with the wardrobe applied automatically.
   - Build from its MAIN sets and objects. Take a GLOBAL extra only when the story needs it.
   - If the brief is **DRAFT**, confirm the lines that matter for this video with the user. Ask one question at a time.
   - New channel: `npm run new-channel` (below). Then fill its brief together with the user.
1. Pick the story, or help pick one. Fact-check it with web search, and check nobody has already made the same short.
2. Write the script with `02_STORY_FORMULA.md`: 45–65 s, a one-sentence hook, no year or "once upon a time" opening.
3. Plan shots with `03_CAMERA_GRAMMAR.md`. Build something new only when the story really needs it.
   - Build it in the same style and register it (`ASSET_STANDARD.md`).
   - If only this channel will use it, it goes in that channel's `assets/`; otherwise it goes in the global library.
4. Build in `code/` (copy it to the project as `shorts/`, or use `scripts/install_kit.sh`):
   - Run `npm run new-video -- <channel> <NN_name>`; the video lands in `src/channels/<channel>/videos/<NN_name>`.
   - Edit timeline, stage, takes, set, look and solids. Keep `import './channel'` first in `stage.ts` and `set.tsx`.
5. Run the gates with code, not by eye: `VIDEO=<channel>/<NN_name> npm run gates` (`06_CHECKS.md`). Never render while a hard gate fails.
6. Render where the user wants:
   - On their own computer: `render.command`, the fastest option; it lists channel videos too.
   - In the cloud sandbox: `scripts/cloud_render.sh <channel>/<NN_name> out/<channel>_<NN_name>_v1.mp4 Preview lite 4`.
   - NEVER run plain `remotion render --concurrency>1` in a sandbox without a GPU: it garbles about 1 frame in 5.
7. Watch the WHOLE preview with `src/engine/tools/sheet.py` (contact sheets every 0.5 s) and `shotsheet.py` (one frame per take),
   fix it, and keep every version (v1, v2, …). Compare versions at the same moments with `moments.py` (numbers, not opinions).
8. The user is the final judge. Compare versions with numbers instead of opinions, and show before/after from the same moment.

## Channels and assets: the commands (run in `shorts/`)
| Task | Command |
|---|---|
| New channel | `npm run new-channel -- <id> --area plain\|himachal\|global --name "Name" --url <link> [--region "text"]` |
| Main-cast preview | `VIDEO=<id>/00_cast npm run gates`, then a still saved to the skill as `channels/<id>/main/cast.jpg` (540×960) |
| New video | `npm run new-video -- <channel> <NN_name>` |
| Change a channel's MAIN kit | edit `src/channels/<id>/profile.ts` (`main`); update `BRIEF.md`; set `status: 'confirmed'` once the owner agrees |
| New global asset | `src/engine/objects/<group>/<subgroup>/<name>/` or `src/engine/kits/<name>/`, registered in `src/engine/library/registry.ts` |
| New channel-only asset | `src/channels/<id>/assets/...`, registered the same way |
| New wardrobe style | `src/engine/library/wardrobe.ts` (see `global/CHANNELS.md`) |
| Check everything | `npm run catalog` (must PASS; regenerates `global/CATALOG.md` and `channels/`), then `npm run gates` for every video |
| Update this skill | `bash scripts/sync_skill.sh` |
| Install in another project / account | `bash scripts/install_kit.sh <project> [--personal]` |

Selling: only `origin: 'original'` assets are fully yours. `kit-derived` ones come from the starter kit, so get its author's permission first.

## Light
Two tiers:
- **Lite**: premium light and colour (the default).
- **Full**: Lite plus face shading that follows the sun and brush line weight. Turn it on with `REMOTION_LOOK=full`.

After v1, use `08_PREMIUM_LIGHT.md`: measure against the reference, fix the biggest difference, then measure again.

## Scale facts (measured, save time)
- Characters are about 1.4 m tall (face centre 1.1 m, chin 0.82 m).
- Counters and bars should be about 0.72 m and tables about 0.58 m, or faces get hidden.
- Interior sets need about 10 m of free space in front for wide shots (camera solver), or use a wider lens (fov 50–56) for groups.
- Moving subjects (a jet, a train): return `props: {name: [centre, half-size]}` from `stage()`; `prop:name` then follows it frame by frame (tracking camera, or `pan: true` for a fixed camera). Keep the centre outside the solids. Example: `widecreators/90_fighter_jet_showcase`.
- Real objects are modelled from real dimensions × 0.68.

---
name: catchmycash-shorts-kit
description: CatchMyCash edition of the animated-shorts studio. Make viral-style 2D-character / 3D-world animated story shorts (YouTube Shorts, TikTok, Reels) with Claude, Three.js and Remotion. Use when someone wants to plan, script, build, check, render or improve an animated short, or add new characters, sets or props to this library — story formula, 16 edition characters, market / downtown / saloon / steamship / workshop / steam-train + railway-station sets, camera rules, agent team, logic/framing checkers, cloud render script and a version workflow.
---

# CatchMyCash Shorts Kit (edition 1)

A reusable mini studio for animated story shorts: flat 2D characters in a 3D toon world, built with Three.js + Remotion.
This edition is the CatchMyCash adaptation of a purchased starter kit: the characters are renamed and restyled (new ids, colours,
accessories, head shapes), the market and town signs/ads are rewritten, and the saloon / steamship / workshop kit, the
Incorruptible Cashier prop, a cast-sheet video and a glitch-free cloud render script are new. Everything is meant to be re-used
and extended: new characters and objects go INTO the library (see the "Make your own" sections), not into one video.

## What is inside
| Folder | What | Read it when |
|---|---|---|
| `references/01_WORKFLOW.md` | The 4-step method + versions, render, checks | Always first |
| `references/02_STORY_FORMULA.md` | Hook, story arc, details, ending, captions, sound | Writing the script |
| `references/03_CAMERA_GRAMMAR.md` | Measured camera rules (push-ins, travel instead of cutting, framing) | Planning shots |
| `references/04_SHAPE_GUIDE.md` | Character shapes, proportions, line weight | Building/editing characters |
| `references/05_AGENT_TEAM.md` | Ready prompts for the agent team, the director and the judge | Improving a version |
| `references/06_CHECKS.md` | Logic + framing checklists and hard gates | Before every render |
| `references/07_BASIC_LIGHT.md` / `08_PREMIUM_LIGHT.md` | Light rules; premium light Lite / Full and the measure → compare → prompt method | Lighting, making it look premium |
| `library/characters/` | 16 edition characters (JSON + table + `cast_sheet.png`) and how to make new ones | Casting, new characters |
| `library/environments/` | Market, downtown street, saloon kit, steamship, workshop, steam train + station (rail kit), props, palette, how to build new sets | Building the set, new objects |
| `code/` | The working studio — read `code/CODE_README.md` | Building / rendering a video |

## How to work with the user
1. Ask what the story is (or help pick one). Fact-check it with web search, and check nobody has already made the same short.
2. Write the script with `02_STORY_FORMULA.md` (45–65 s, one-sentence hook, no year/"once upon a time" opening).
3. Plan shots with `03_CAMERA_GRAMMAR.md`. Reuse the library first: cast from `library/characters`, build sets from `library/environments`.
   Only build something new when the story really needs it — then build it in the same style AND add it to the library.
4. Build with `code/` (see `code/CODE_README.md`): copy `code/` to a project folder (e.g. `shorts/`), copy `src/videos/_template`
   (or `02_ritty_register` as a full worked example) to `src/videos/NN_name`, edit timeline/stage/takes/set/look/solids.
5. Run the gates (`06_CHECKS.md`) with code, not by eye. No render while a hard gate fails.
6. Render where the user wants: their computer (`render.command`, fastest) or the cloud sandbox with
   `scripts/cloud_render.sh` (NEVER plain `remotion render --concurrency>1` in a GPU-less sandbox: it garbles ~1 in 5 frames).
7. Watch the WHOLE preview (`src/engine/tools/sheet.py`, contact sheets every 0.5 s), fix, keep every version (v1, v2, …).
8. The user is the final judge. Numbers instead of opinions when comparing versions; before/after from the same moment.

## Light
Two tiers: **Lite** (premium light + colour, default) and **Full** (Lite + sun-following face shading + brush line weight; set
`REMOTION_LOOK=full`). After v1, use `08_PREMIUM_LIGHT.md`: measure against the reference, fix the biggest difference, measure again.

## Scale facts (measured, save time)
Characters are ~1.4 m tall (face centre 1.1 m, chin 0.82 m): counters/bars ≈ 0.72 m, tables ≈ 0.58 m, or faces get hidden.
Interior sets need ~10 m of free space in front for wide shots (camera solver), or use a wider lens (fov 50–56) for groups.

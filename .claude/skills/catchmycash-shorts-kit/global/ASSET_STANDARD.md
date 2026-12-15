# Asset standard — how to make and store a new asset

Every asset follows the same rules so it works in any video, passes the checkers, and can be packaged on its own.

## 1 · Identity (register it first)
Add an entry to `shorts/src/engine/library/registry.ts`:
- `id`: `char.<name>` · `style.<name>` · `env.<name>` · `obj.<name>` (lowercase, kebab-case, never reused)
- `type`, `category` (e.g. `vehicles/air`, `vehicles/rail`, `machines`, `city`, `mountain`, `people`)
- `name`, `desc`, `tags`, `region`, `era`, `channels` (channel ids or `*`; which channels have it in their MAIN kit is set in each channel's `profile.ts`), `size` (metres at kit scale)
- `status`: `planned` → `beta` → `ready` · `version`: `major.minor` (major = proportions / API change) · `origin`: `original` | `kit-derived`
- `file` + `exports`: where it lives and what a video imports · `preview`: image in `global/previews/`

## 2 · Where the files go
```
shorts/src/engine/
  objects/<group>/<subgroup>/<name>/      e.g. objects/vehicles/air/fighter-jet/
      <name>.tsx        component(s) + use<Name>Mats() materials hook (exported)
      <name>Data.ts     checker solids: <name>Solids(...) -> [x0,x1,y0,y1,z0,z1,'label'][]
      README.md         what it is, props, scale, animation inputs, known limits
  kits/<name>/                            environments (sets): <name>.tsx + <name>Data.ts (+ README.md)
shorts/src/channels/<id>/assets/          the same layout, for an asset ONLY one channel uses (objects/ environments/ characters/)
src/videos/9x_<name>_showcase/            a short demo video that exercises every feature -> preview stills
.claude/skills/catchmycash-shorts-kit/global/previews/<type>_<name>.jpg   (540 px wide)
```
**Global or channel?** An asset one channel uses goes in that channel's `assets/` (registry `file` relative to `src/engine`,
e.g. `../channels/aroundtricity/assets/objects/auto-rickshaw/`). As soon as a second channel needs it, move it to the global
`objects/` / `kits/`, bump its minor version, and list it in both channels' MAIN kit.
`npm run catalog` fails if a folder under `kits/`, `objects/` or `channels/<id>/assets/` is not registered, or a ready asset's file / export / preview is missing.

## 3 · Build rules
- **Scale**: 1 unit = 1 m; characters are **1.4 m** (face ~1.09 m, chin 0.82, hips 0.39). Real objects are modelled from real
  dimensions × **0.68** (the steam train is the reference: within ±5 % of a real 1870s 4-4-0). Put the real-vs-model table in the README.
- **Axes**: y up, ground / floor top at **y = 0** (people stand there), camera side is +z. Vehicles face −x and move along x unless stated.
- **Look**: `lookToon` materials (flat toon ramp), canvas-painted textures (≥ 2× the pixels they cover in a close-up; anisotropy 8),
  matcap only for brass / chrome / glass. No photo textures, no downloaded models, no third-party logos, brands or real liveries.
- **Ink**: closed solid shapes (the ink pass draws outlines from depth / normals); give thin parts real thickness (≥ 1.5 cm).
- **Animation**: drive everything from props (frame `f`, position, angle…) — no internal state, no `Math.random()` (use a seeded RNG),
  so every frame renders the same on every machine and in parallel render processes. Particles must grow in / fade out (no pops).
- **Self-contained**: a kit or object imports only `look/`, `core/` and its own folder. It must not change shared engine files;
  if it truly needs one (e.g. a new hat size for the camera), keep it additive and re-run **all** videos' gates.
- **Performance**: instanced meshes for repeats (> 50), shared geometries at module level, materials made once in the hook.

## 4 · Quality gate before `ready`
1. Showcase video passes `npm run gates` with **0 hard** failures; every existing video's gates are unchanged.
2. Cloud render with `scripts/cloud_render.sh` → **0 glitch frames**; `sheet.py` motion report has no unexplained POP.
3. Measure (numbers, not opinions): proportions vs reference, contrast / sharpness on the hero shot; record them in the README.
4. Preview still saved; `npm run catalog` PASS; `bash scripts/sync_skill.sh`; commit with the asset id in the message.

## 5 · Selling / sharing
- Only `origin: 'original'` assets are yours outright. `kit-derived` ones (the starter kit's characters, market, downtown, car)
  were restyled from a kit that came with **no license file** — get the author's permission before selling anything that includes them.
- A pack = the registry entries + their folders + previews. Keep the repository **private** if the assets are for sale.

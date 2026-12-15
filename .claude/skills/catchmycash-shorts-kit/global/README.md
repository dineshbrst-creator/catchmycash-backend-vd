# GLOBAL library (version 2)

Everything the kit can put on screen. Every channel can use any of it; none of it is required. A channel's **MAIN** kit
(what it uses all the time) is listed in its profile and shown in [`../channels/<id>/README.md`](../channels/INDEX.md).

| What | Where (code, under `shorts/src/`) | Docs here |
|---|---|---|
| **Catalogue** (one entry per asset) | `engine/library/registry.ts` | [`CATALOG.md`](CATALOG.md) (generated) |
| **Characters** (16, 2D rigged) | `engine/chars/charparts.ts` (+ `chars_full/` for the full look) | [`characters/`](characters/) |
| **Wardrobe styles** (per area: plain, himachal) | `engine/library/wardrobe.ts` | [`CHANNELS.md`](CHANNELS.md) |
| **Channel profiles + presets** | `channels/<id>/profile.ts` · presets in `engine/library/channels.ts` | [`CHANNELS.md`](CHANNELS.md), [`../channels/`](../channels/INDEX.md) |
| **Environments** (sets) | `engine/kits/<name>/` | [`environments/`](environments/) |
| **Objects** (vehicles, machines, props) | `engine/objects/<group>/<subgroup>/<name>/` (older objects live inside their kit) | [`CATALOG.md`](CATALOG.md) |
| **Channel-only assets** | `channels/<id>/assets/` | that channel's README |
| **Previews** (one image per asset) | — | [`previews/`](previews/) |
| **How to make + store a new asset** | — | [`ASSET_STANDARD.md`](ASSET_STANDARD.md) |

Commands (run in `shorts/`): `npm run catalog` (check + regenerate CATALOG.md and the channel pages) · `npm run gates` ·
`npm run new-channel` · `npm run new-video` · `bash scripts/sync_skill.sh` (copy the code into this skill) ·
`bash scripts/install_kit.sh <project>` (install the kit into another project / Claude Code account).

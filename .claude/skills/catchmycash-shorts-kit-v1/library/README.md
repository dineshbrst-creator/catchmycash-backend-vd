# CatchMyCash asset library

Everything the kit can put on screen, catalogued so it can be reused, extended and packaged.

| What | Where (code, under `shorts/src/engine/`) | Docs here |
|---|---|---|
| **Catalogue** (one entry per asset) | `library/registry.ts` | [`CATALOG.md`](CATALOG.md) (generated) |
| **Characters** (16, 2D rigged) | `chars/charparts.ts` (+ `chars_full/` for the full look) | [`characters/`](characters/) |
| **Wardrobe styles** (per region / channel) | `library/wardrobe.ts` | [`CHANNELS.md`](CHANNELS.md) |
| **Channel profiles** (plain, himachal, global) | `library/channels.ts` | [`CHANNELS.md`](CHANNELS.md) |
| **Environments** (sets) | `kits/<name>/` | [`environments/`](environments/) |
| **Objects** (vehicles, machines, props) | `objects/<group>/<subgroup>/<name>/` (older objects live inside their kit) | [`CATALOG.md`](CATALOG.md) |
| **Previews** (one image per asset) | — | [`previews/`](previews/) |
| **How to make + store a new asset** | — | [`ASSET_STANDARD.md`](ASSET_STANDARD.md) |

Commands (run in `shorts/`): `npm run catalog` (check + regenerate CATALOG.md) · `npm run gates` · `bash scripts/sync_skill.sh` (copy the code into this skill) ·
`bash scripts/install_kit.sh <project>` (install the kit into another project / Claude Code account).

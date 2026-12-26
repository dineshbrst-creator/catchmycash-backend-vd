# The 3D scenes of "Chandigarh ke gardens ka 8 km connection"

Blender 5.2 or newer, Cycles. All geometry is made by these scripts: no downloaded models. **The scene frame is the reel frame** (loose petals and the little stands count on their own); files are named `<scene letter><frame>` (`v0900.png`).

| Build | Makes | Letter | Frames | What |
|---|---|---|---|---|
| `build_hook.py` | `hook.blend` | **h** | 168–240 | The real photo falls back onto a table; three stands, a dotted line, a question mark |
| `build_valley.py` | `valley.blend` | **v** | 720–960, 1200–1431, 1503–1668 | The measured strip of land, 3.3 × 8.8 km: today's city sinks in a wave, the valley stays, the city comes back; three number coins |
| `build_carve.py` | `carve.blend` | **e** | 1054–1140 | The same cut land before the valley: rain, a brown stream, the soil goes, then grass and an almost dry bed |
| `build_toys.py` | `toys.blend` | **t** | 0–89 rose, 100–189 footbridge, 200–289 white flowers | The three stands, turning, **transparent ground**: they stand on the maps, beside the names and on the follow card |
| `build_petals.py` | `petals.blend` | **d** 76–140, **p** 119–153, **l** 167–201, **w** 209–243, **b** 83–117 | see left | Loose rose petals and four sweeps (petals, leaves, white blossoms, bougainvillea), **transparent ground** |

Shared parts: `lib.py`, `kit.py`, `parts.py` (from the last reels), `valley_model.py` (land, streets, houses, trees, hills), `flora.py` (roses, blossoms, leaves), `toys.py` (the three stands), the font `Poppins-Bold.ttf` (Open Font License).

Data, **not in the repository** (a copy is in the reel's folder on the GPU server): `valley.npz` (4 MB) with `ground_city.jpg` and `ground_nature.jpg`, made by `make_valley.py` from OpenStreetMap tiles, and `photo_valley.jpg`, the kit's photo of Leisure Valley (RIDH-1, 6 March 2026, CC0) for the table.

```bash
python ../../07_chandigarh_aisa_hota/blender/get_osm.py osm 76.72 30.71 76.82 30.78 0.01
```
```bash
python make_valley.py osm .
```

**Real:** the outlines of parks, sector roads, streets, large buildings and the stream (© OpenStreetMap contributors, ODbL). **Invented:** the depth of the valley (about ten times too deep, so that it can be seen: the reel says "Gehraai badha kar dikhayi"), small houses, trees, flower beds, colours, the hills' shape and the land before the city.
The camera of frame 720 is the camera of map 04 (straight down, 55° from north), so the map turns into the model without a jump.

## Rendering (the owner's GPU server; rules in `HANDOFF.md` B22.1)

- One scene: `blender -b --python build_valley.py`, then `blender -b --python render.py -- valley.blend <out dir> <width> <samples> v720-960`. Finished frames are skipped, so a stopped job continues. A changed scene needs a new out dir.
- Several scenes as one job: `blender -b --python batch.py -- build_hook.py+hook.blend:final:1080:96:h168-240 build_carve.py+carve.blend:final:1080:96:e1054-1140`
- `build_valley.py` also writes `valley_points.json` (where the coins and the front edge of the land are on the screen). After a change to the camera or the coins copy it to `../ges/`, together with the new frames.
- 1,274 frames in all. Measured at 1080 × 1920 on an RTX 4060 Ti: valley 6–9 s a frame, soil 5–6 s, table 2–3 s, petals 1–4 s.

Places on the screen that must stay free: the label (y 214–271), one headline (y 292–392) and the captions (y 1,525–1,665).

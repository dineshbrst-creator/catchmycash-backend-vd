# The 3D scenes of "Chandigarh ke gardens ka 8 km connection"

Blender 5.2 or newer, Cycles. All geometry is made by these scripts: no downloaded models. **The scene frame is the reel frame** (the hook counts 100 more; loose petals and the little stands count on their own); files are named `<scene letter><frame>` (`v0900.png`).

| Build | Makes | Letter | Frames | What |
|---|---|---|---|---|
| `build_lid.py` | `lid.blend`, `lid_points.json` | **o** | 88–339 (reel −12 to 239) | The hook: the city at dusk is lifted like a lid, light comes out; it falls shut; a gap with walking people and their shadows; the dive that ends on the first picture of map 01. The land is flat here: the valley is the answer and comes later |
| `build_valley.py` | `valley.blend` | **v** | 720–960, 1200–1431, 1503–1668 | The measured strip of land, 3.3 × 8.8 km: today's city sinks in a wave, the valley stays, the city comes back; three number coins |
| `build_carve.py` | `carve.blend` | **e** | 1054–1140 | The same cut land before the valley: rain, a brown stream, the soil goes, then grass and an almost dry bed |
| `build_toys.py` | `toys.blend` | **t** | 0–89 rose, 100–189 footbridge, 200–289 white flowers | The three stands, turning, **transparent ground**: they stand on the maps, beside the names and on the follow card |
| `build_petals.py` | `petals.blend` | **p** 119–153, **b** 83–117 | see left | Two sweeps (rose petals, bougainvillea), **transparent ground** |

Only in draft v1 (the edit of commit `4254888`): `build_hook.py` (**h** 168–240, the photo that falls back onto a table) and the petals **d**, **l**, **w**.

Shared parts: `lib.py`, `kit.py`, `parts.py` (from the last reels), `valley_model.py` (land, streets, houses, trees, hills), `flora.py` (roses, blossoms, leaves), `toys.py` (the three stands), the font `Poppins-Bold.ttf` (Open Font License).

Data, **not in the repository** (a copy is in the reel's folder on the GPU server): `valley.npz` (4 MB) with `ground_city.jpg` and `ground_nature.jpg`, made by `make_valley.py` from OpenStreetMap tiles. `photo_valley.jpg`, the kit's photo of Leisure Valley (RIDH-1, 6 March 2026, CC0), is only needed for `build_hook.py` (draft v1).

```bash
python ../../07_chandigarh_aisa_hota/blender/get_osm.py osm 76.72 30.71 76.82 30.78 0.01
```
```bash
python make_valley.py osm .
```

**Real:** the outlines of parks, sector roads, streets, large buildings and the stream (© OpenStreetMap contributors, ODbL). **Invented:** the depth of the valley (v2: 64 m in scale, stream bed included, middle value of 21 cross-sections; the terrain data say 3 m, at most 8 m, so it is still drawn 10 to 20 times too deep, so that it can be seen; v1 was 135 m; one number, `VALLEY_DEPTH` in `make_valley.py`, sets it and every scene follows: the reel says "Gehraai badha kar dikhayi"), small houses, trees, flower beds, colours, the hills' shape and the land before the city.
The camera of frame 720 is the camera of map 04 (straight down, 55° from north), so the map turns into the model without a jump.

## Rendering (the owner's GPU server; rules in `HANDOFF.md` B22.1)

- One scene: `blender -b --python build_valley.py`, then `blender -b --python render.py -- valley.blend <out dir> <width> <samples> v720-960`. Finished frames are skipped, so a stopped job continues. A changed scene needs a new out dir.
- Several scenes as one job: `blender -b --python batch.py -- build_hook.py+hook.blend:final:1080:96:h168-240 build_carve.py+carve.blend:final:1080:96:e1054-1140`
- **The hook needs one more step:** `python glow.py <raw o frames> <out folder> lid_points.json` puts soft bloom and the rays of light on the finished frames (OpenCV, 0.15 s a frame on four cores). Raw frames alone look flat. `lid_points.json` must come from the same build as the frames.
- The hook's beats (`SLAM, GAP, SHUT, LAND` in `build_lid.py`) must be those of `HOOK` in `../edit.ts`; the gates compare them.
- `build_valley.py` also writes `valley_points.json` (where the coins and the front edge of the land are on the screen). After a change to the camera or the coins copy it to `../ges/`, together with the new frames.
- 1,318 frames in all. Measured at 1080 × 1920 on an RTX 4060 Ti: valley 6–9 s a frame, hook 6–8 s, soil 5–6 s, petals 1–4 s.

Places on the screen that must stay free: the label (y 214–271), one headline (y 292–392) and the captions (y 1,525–1,665). In the hook the headline stands at y 288–470.

Two things that cost time here: many see-through sheets one behind the other turn **black** when there are more than `transparent_max_bounces` (`parts.finish(…, clear=48)`), and `batch.py` stops when a build fails, because it once rendered the last good scene instead.

# The 3D scenes of "Chandigarh aisa hota?"

Blender 5.2 or newer, Cycles. All geometry is made by these scripts: no downloaded models, no pictures inside. **The scene frame is the reel frame**; files are named `<scene letter><frame>` (`h0092.png`).

| Build | Makes | Scenes (first letter) | Reel frames |
|---|---|---|---|
| `build_hook.py` | `hook.blend` | **h** today's streets, the dive, the bend, the golden tree | 44–158 |
| `build_ride.py` | `ride.blend` | **k** the ride on the curved road | 150–240 |
| `build_land.py` | `land.blend` | **l** the land of 1950 | 240–330 |
| `build_desk.py` | `desk.blend` | **d** the drawing table, **q** the two lamps | 330–480, 978–1182 |
| `build_plan.py` | `plan.blend` | **f** grid, flight, hand fan; **c** compare; **v** vote | 480–750, 1332–1572, 1572–1728 |
| `build_block.py` | `block.blend` | **s** one neighbourhood | 750–978 |

Shared parts: `lib.py`, `kit.py`, `parts.py`, `city_model.py` (the plan as a model), `amaltas.py`, `people.py`, the font `Poppins-Bold.ttf` (Open Font License).
Data: `camera01.json` (the planned camera of map 01 in the model's metres), `plan.npz` (both plans as a net of points, `make_plan.py` from the kit's `story/Plans_A_B.svg`), and `city.npz` (14 MB, **not in the repository**):

```bash
python get_osm.py osm 76.765 30.725 76.820 30.775 0.005
```
```bash
python make_city.py osm city.npz
```

`make_city.py` needs numpy, shapely and triangle. Streets, parks and building outlines: © OpenStreetMap contributors, ODbL. Heights, colours, trees and the small houses along the streets are invented.

## Rendering (the owner's GPU server; rules in `HANDOFF.md` B22.1)

- One scene: `blender -b --python build_plan.py`, then `blender -b --python render.py -- plan.blend <out dir> <width> <samples> f480-749`. Finished frames are skipped, so a stopped job continues. A changed scene needs a new out dir.
- Several scenes as one job: `blender -b --python batch.py -- build_plan.py+plan.blend:final:1080:96:f480-749 build_block.py+block.blend:final:1080:96:s750-977`
- Motion blur only where a scene asks for it (the scene property `blur`: frame ranges).
- After a change to the hand fan: `blender -b plan.blend --python check_fan.py` measures the gap between the fan and the city in every frame (exit code 1 if it cuts through). In the first full render its waves went down into the city (21 frames, up to 7.5 cm deep); now its free edge lifts, and frames 663–711 were rendered again.
- Final frames: 1080 × 1920, 96 samples, denoiser on the GPU; the cut uses h44–154, k155–239, l240–329, d330–479, f480–749, s750–977, q978–1181, c1332–1571, v1572–1727 (1,534 frames).

Measured on an RTX 4060 Ti at 1080 × 1920, 96 samples: hook 12–17 s a frame, ride up to 34 s, land 8 s, neighbourhood 6 s, everything else 3–5 s; all 1,534 frames in under 2 h 50 min.

Places on the screen that must stay free: the label (y 214–271), one headline (y 292–392) and the captions (y 1,526–1,642).

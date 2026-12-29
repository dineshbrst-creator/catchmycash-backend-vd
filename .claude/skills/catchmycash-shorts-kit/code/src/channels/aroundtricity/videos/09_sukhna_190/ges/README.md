# Sukhna Lake, 190 baandh?: your Google Earth Studio steps

Four camera projects, 750 frames. Straight down, north up. No text, pins or lines in them.
**Use the four files that end in `_v2`.** The kit's own files open too tight (see `sukhna_190_before_after_v1.jpg`): their heights were made for a wider lens than Earth Studio's default.
Keep `sukhna_190_framing_v1.jpg` open while you check. `sukhna_190_camera_guide_v1.mp4` shows the same four moves in motion.

## 1. Test E1 first
1. In Chrome, open **earth.google.com/studio** and sign in.
2. Choose **Import** (start screen, or **File → Import**) and pick `E1_Lake_to_Forest_v2.esp`.
3. Check five things:
   - the project says **1080 × 1920, 30 fps, 180 frames** (6 seconds);
   - **frame 0**: the **whole** Sukhna Lake is in the middle, with land on all sides. If you see almost only water, the wrong file is open;
   - **frame 90**: the lake is smaller and drifts to the lower left;
   - **frame 164 to 179**: it stands still. The lake is at the lower left, the green hills fill the upper right;
   - the picture stays north up, straight down, with no horizon.
4. Render only the first 10 frames as a sample. Open one: is the shoreline sharp, and are Google's logo and the imagery names readable at the bottom left?
5. If anything is different, stop and send me a screenshot.

## 2. Check the other three
- `E2_West_Pair_v2.esp`: frame 0 is the last picture of E1. It comes down into the forest and stands still from frame 124.
- `E3_East_Pair_v2.esp`: starts 4.3 km wide and comes down over the eastern pair. Still from frame 138.
- `E4_Return_v2.esp`: stands still over lake and hills until frame 48, then returns. From frame 218 it is exactly the first picture of E1.

Look for **brown or green ponds** near the middle at the end of E2 and E3. In satellite pictures from the autumns of 2023, 2025 and 2026 there is water 55 to 97 m from each of the four study points. Google may show a dry month. That is fine: then we show the forest and draw no ring.

## 3. Render each project on its own

| Project | Frames | In the Reel | ZIP name |
|---|---|---|---|
| `E1_Lake_to_Forest_v2` | 180 | 2–8 s | **`E1.zip`** |
| `E2_West_Pair_v2` | 150 | 8–13 s | **`E2.zip`** |
| `E3_East_Pair_v2` | 180 | 40–46 s | **`E3.zip`** |
| `E4_Return_v2` | 240 | 54–62 s | **`E4.zip`** |

- **Output:** image sequence (JPEG), **1080 × 1920**, 30 fps, the whole range.
- **Attribution:** **on**, bottom left, as in your earlier renders. Use the same place in all four.
- **3D tracking data (.jsx):** please tick it for all four. The kit says it isn't needed, but with it I can put a label or a ring exactly on the ground.
- **The scouting KML** (`Sukhna_Scout_Only.kml`): only for checking. Hide the whole layer before you render.

One extra picture per project is normal (181, 151, 181 or 241). It repeats the last still, and I leave it out.

## 4. ZIP each project on its own
Keep everything inside: the frames, `ImagerySources.txt` and the `.jsx`. Don't rename the frames. Upload the four ZIPs to Drive as "Anyone with the link" and paste the links in the chat.

## 5. If the import fails
1. Make a new blank project: 1080 × 1920, 30 fps, 6 seconds.
2. Add a camera keyframe (position and rotation) at frame 0, move the camera, and add another at frame 179. Any two views will do.
3. **File → Export**, and send me the `.esp` it saves. I'll rebuild all four from it.
4. If you'd rather not wait, `KEYFRAME_SHEET.md` has every number for building the shots by hand.

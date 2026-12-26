# Chandigarh ke gardens ka 8 km connection: your Google Earth Studio steps

Four camera projects, 480 frames, about 15 minutes of your time. Straight down, turned 55° so the valley runs along the phone. No text, pins or lines in them.
Keep `leisure_valley_framing_v1.jpg` open while you check. `leisure_valley_camera_guide_v1.mp4` shows the same four moves in motion.

## 1. Test `01_Rose.esp` first
1. In Chrome, open **earth.google.com/studio** and sign in.
2. Choose **Import** (start screen, or **File → Import**) and pick `01_Rose.esp`.
3. Check four things:
   - the project says **1080 × 1920, 30 fps, 90 frames**;
   - frame 0 looks straight down on the **Rose Garden**, with the round **Matka Chowk** at the top right. North points to the upper left: that is right, don't rotate it;
   - when you press play it moves at once and rises straight up over the garden;
   - from frame 78 it stands still, with the whole garden in the middle and Jan Marg as a straight road to its right.
4. If anything is different, stop and send me a screenshot.

## 2. Check the other three
- `02_Shanti.esp`: the same move over **Shanti Kunj**. At the end it lies between the Rose Garden (above) and the round cricket stadium (below).
- `03_Fragrance.esp`: the same move over the long, narrow **Garden of Fragrance** in Sector 36.
- `04_Valley.esp`: frame 0 is the last picture of 03. From frame 89 it stands still: Sector 1 and the hills at the top, Sukhna Lake at the upper right, Mohali at the bottom.

## 3. Render each project on its own

| Project | Frames | In the Reel | ZIP name |
|---|---|---|---|
| `01_Rose` | 90 | 8–11 s | `01_Rose.zip` |
| `02_Shanti` | 90 | 11–14 s | `02_Shanti.zip` |
| `03_Fragrance` | 90 | 14–17 s | `03_Fragrance.zip` |
| `04_Valley` | 210 | 17–24 s | `04_Valley.zip` |

- **Output:** image sequence (JPEG), **1080 × 1920**, 30 fps, the whole range.
- **Attribution:** **on**, in the same place as your earlier renders (bottom left). It then sits under the subtitles and left of the Reel buttons. Use the same place in all four.
- **3D tracking data (.jsx):** please tick it for all four. With it I put the garden names and the green line exactly on the ground, so you don't need the kit's `Align_Overlay.html`.
- **The kit's KML:** not needed. If you load it, hide the whole layer before you render.

One extra file per project is normal (91 or 211). It repeats the last still, and I leave it out.

## 4. ZIP each project on its own
Keep everything inside: the frames, `ImagerySources.txt` and the `.jsx`. Don't rename the frames. Upload the four ZIPs to Drive as "Anyone with the link" and paste the links in the chat.

## 5. If an import fails
1. Make a new blank project: 1080 × 1920, 30 fps, 90 frames.
2. Add a camera keyframe (position and rotation) at frame 0, move the camera, and add another at frame 78. Any two views will do.
3. **File → Export**, and send me the `.esp` it saves. I'll rebuild all four from it.

`KEYFRAME_SHEET.md` has every number if you'd rather build a shot by hand.

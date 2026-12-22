# Chandigarh ke 8 ped: your Google Earth Studio steps

Your renders of 01 to 04 already work, so you only render what is new. Nothing is drawn on the map; graphics come later.

| Render | Files | Why |
|---|---|---|
| **Needed** | `05_Bargad_29D`, `06_Aam_35A`, `07_JanMarg`, `08_UdyanPath`, `09_Peepal_9C_v2` | New places |
| **Recommended** | `04_Chandigarh_8stops_v2` | Your old 04 works as a city view, but the 35-A and Jan Marg stops are outside its frame. Here all eight are inside, so each tree can light up at the end |
| **Recommended** | `01_Sector16_close`, `02_Sector27_close` | Twice as close as the old ones, to match the new shots. The old 02 also shows part of Sector 29 (12 % of the frame) |
| Keep | your old `03_DividingRoad` render | Same place, same length, starts on the old 02's last view |

**Use the `_v2` files of 09 and 04_8stops.** The first versions (in the earlier ZIP) showed only one of the two parks in Sector 9 that
could be the Peepal park.

If you skip the recommended ones, the old 01, 02 and 04 renders fit the edit as they are.

## 1. Test `05_Bargad_29D.esp` first
1. In Chrome, open **earth.google.com/studio** and sign in.
2. Choose **Import** (start screen, or **File → Import**) and pick `05_Bargad_29D.esp`.
3. Check four things:
   - the project says **1080 × 1920, 30 fps, 120 frames**;
   - frame 0 looks straight down, north up, with Sector 29 around the middle;
   - it moves in to a curved street with a shopping strip and car park on its left and white and red temple roofs on its right;
   - from frame 108 the picture stands still.
4. If anything is different, stop and tell me. `KEYFRAME_SHEET.md` has every number for building a shot by hand.

## 2. Render
Import and render them one at a time.
- **Output:** image sequence (JPEG), **1080 × 1920**, 30 fps, all frames.
- **Attribution:** keep it **on**, in the same position as your earlier renders.
- **3D tracking data (.jsx):** please tick it, as you did last time. It keeps the graphics glued to the ground.

One extra frame at the end (121 files for 120 frames) is normal.

## 3. ZIP each shot separately
One ZIP per shot, with the same name as its project, for example `05_Bargad_29D.zip`. Keep everything inside: the frames,
`ImagerySources.txt` and the `.jsx` file. Upload to Drive as "Anyone with the link" and paste the link in the chat.

## 4. If an import fails
1. New blank project: 1080 × 1920, 30 fps, 120 frames.
2. At frame 0, look straight down on Sector 29 and add keyframes for position and rotation.
3. At frame 108, zoom in and add them again.
4. **File → Export**, and send me the `.esp` it saves.

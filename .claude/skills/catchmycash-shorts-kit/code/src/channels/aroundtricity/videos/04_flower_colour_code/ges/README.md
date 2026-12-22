# Chandigarh ka flower colour code: your Google Earth Studio steps

Four short projects. Test the first one before you render the rest. Nothing is drawn on the map; graphics come later.

## 1. Test `01_Sector16.esp` first
1. In Chrome, open **earth.google.com/studio** and sign in.
2. Choose **Import** (start screen, or **File → Import**) and pick `01_Sector16.esp`.
3. Check these four things:
   - the project says **1080 × 1920, 30 fps, 120 frames**;
   - frame 0 looks straight down on the sector grid, north up, with Sector 16 in the middle of the frame, a little to the left;
   - it moves in smoothly to Sector 16: the round cricket stadium lower left, the Rose Garden on the right;
   - from frame 108 the picture stands still.
4. If `Sector_guides.kml` is loaded, **hide it** before rendering.
5. If anything is different, or the import fails, stop and see section 5.

## 2. Render the four shots
Import and render them one at a time, in this order: 01, 02, 03, 04.
- **Output:** image sequence (JPEG), **1080 × 1920**, 30 fps, all frames.
- **Attribution:** keep it **on**. If you can choose the position, use the same one for all four shots.
- **3D tracking data (Advanced):** optional. It helps most on shot 03, where a line has to sit on the road.

Earlier projects exported one frame more than their length (for example 121 files for 120 frames). That is fine: the
extra frame is the same still view.

## 3. ZIP each shot separately
Make four ZIPs: `01_Sector16.zip`, `02_Sector27.zip`, `03_DividingRoad.zip`, `04_Chandigarh.zip`. If Earth Studio already
gives you a ZIP per render, just rename it. Keep everything inside: the frames, `ImagerySources.txt` (the imagery credits)
and the tracking file if you made one. Upload them to Drive as "Anyone with the link" and paste the links in the chat.

## 4. If you use tracking: good points to mark
Large road crossings are easy to see and don't move. Latitude, longitude:

| Shot | Point | Latitude, longitude |
|---|---|---|
| 01 | Roundabout at the corner of Sectors 16, 17, 22 and 23, beside the cricket stadium | 30.73974, 76.77425 |
| 01 | Corner of Sectors 9, 10, 16 and 17, at the Rose Garden's east end | 30.74663, 76.78565 |
| 02 | Where the market street meets Chandi Path | 30.72013, 76.80143 |
| 02 | Madhya Marg corner of Sectors 26, 27 and 28 | 30.72345, 76.80676 |
| 03 | **A**: west end of the dividing road (corner of Sectors 27, 28, 29 and 30) | 30.71641, 76.79547 |
| 03 | **B**: middle, where the market street crosses | 30.72013, 76.80143 |
| 03 | **C**: east end, at Madhya Marg | 30.72345, 76.80676 |
| 04 | The roundabout from shot 01, plus A and C | as above |

## 5. If an import fails
Make a tiny example so I can match your version of Earth Studio:
1. New blank project: 1080 × 1920, 30 fps, 120 frames.
2. At frame 0, look straight down on Sector 16 and add keyframes for position and rotation.
3. At frame 108, zoom in and add them again.
4. **File → Export**, and send me the `.esp` it saves.

Until then you can build the shots by hand from `KEYFRAME_SHEET.md`.

## Attribution in the Reel
In your earlier renders the Google Earth logo sat about 120–185 px above the bottom edge. Instagram's caption covers that area. In
the edit, repeat "Google Earth" and the names from `ImagerySources.txt` as small text above the caption and left of the
buttons (about x 60, y 1500 in the 1080 × 1920 frame). Don't crop or cover the original logo.

# Rose Garden se PCA Stadium tak: your Google Earth Studio checklist

Five projects, **750 frames**, 1080 × 1920, 30 fps. Straight down, north up, no pins or text in them.
Four are your own kit files, unchanged. Only **E01** is a corrected copy (`_v2`): the supplied one cut off the west side of the Rose Garden.
Keep `rose_pca_framing_v1.jpg` open while you check. `rose_pca_camera_guide_v1.mp4` shows the same five moves in motion.

## 1. Test E01 first
1. In Chrome, open **earth.google.com/studio** and sign in. Choose **File → Import** and pick `E01_Rose_Garden_v2.esp`.
2. The project must say **1080 × 1920, 30 fps, 150 frames** (5 seconds).
3. **Frame 0**: the Rose Garden is left of the middle, the big roundabout to its right.
4. **Frame 149**: the **whole** garden is in the picture, with roads on all sides, and nothing moves from frame 137 on.
5. No cricket ground at the lower left in any frame. (That one is the Sector 16 stadium, the wrong one.)
6. Render the first 10 frames as a sample: is it sharp, and are Google's logo and the imagery names readable at the bottom left?
7. If anything is different, stop and send me a screenshot.

## 2. First and last picture of each project

| # | Project | First frame | Last frame |
|---|---|---|---|
| 1 | `E01_Rose_Garden_v2` | **0**: garden left of the middle, 1,250 m wide | **149**: whole garden, 800 m wide |
| 2 | `E02_Sectors` | **0**: Sector 36, green belt across the middle, 2.3 km wide | **149**: Sector 53 on the left, Sector 36 at the right edge, 2.7 km wide |
| 3 | `E03_PCA_Mohali` | **0**: round cricket ground just below the middle, 1.5 km wide | **149**: cricket ground in the middle with roads around it, 555 m wide |
| 4 | `E04_Beyond_Mohali` | **0**: the same cricket ground, small, in the exact middle, 1.7 km wide | **179**: Chandigarh in the upper half, fields down to the Ghaggar, 42 km wide |
| 5 | `E05_Ghaggar` | **0**: fields, a straight canal, a winding river, 3.3 km wide | **119**: closer on the river bend, 2.1 km wide |

Two look-alikes to know:
- **E03:** the blue rectangle at the lower left of the cricket ground is the **Hockey Stadium**. It is the direct neighbour, so it will be in the picture. The round one in the middle is right.
- **E05:** the dead-straight line is a **canal**. The Ghaggar is the winding one.

## 3. Render each project on its own

| Project | Frames | In the Reel | ZIP name |
|---|---|---|---|
| `E01_Rose_Garden_v2` | **150** | 6.5–11.5 s | `E01_Rose_Garden.zip` |
| `E02_Sectors` | **150** | 16.5–21.5 s | `E02_Sectors.zip` |
| `E03_PCA_Mohali` | **150** | 21.5–26.5 s | `E03_PCA_Mohali.zip` |
| `E04_Beyond_Mohali` | **180** | 31.5–37.5 s | `E04_Beyond_Mohali.zip` |
| `E05_Ghaggar` | **120** | 37.5–41.5 s | `E05_Ghaggar.zip` |

- **Output:** image sequence (JPEG), 1080 × 1920, 30 fps, the whole range.
- **Attribution:** **on**, bottom left, the same place in all five.
- **3D tracking data (.jsx):** please tick it for all five. With it I can put icons and names exactly on the ground.
- **The scouting KML** (`Scouting_only.kml`): only for looking places up. Hide the whole layer before you render.
- One extra picture per project is normal (151, 151, 151, 181, 121). It repeats the last still, and I leave it out.

## 4. ZIP and send
Keep everything inside: the frames, `ImagerySources.txt` and the `.jsx`. Don't rename the frames. Upload the five ZIPs to Drive as "Anyone with the link" and paste the links in the chat.

## 5. If an import fails
1. Make a new blank project: 1080 × 1920, 30 fps, 5 seconds. Set a camera keyframe at frame 0, move the camera, set another at frame 149.
2. **File → Export**, and send me the `.esp` it saves. I'll rebuild all five from it.
3. If you'd rather not wait, `KEYFRAME_SHEET.md` has every number. Don't use the heights in the kit's `Manual_keyframes.csv`: they are 500 m lower than what the files show.

# Chandigarh aisa hota?: your Google Earth Studio steps

Two camera projects, 240 frames, about 10 minutes of your time. North up, straight down, no text, pins or lines in them.
Keep `chandigarh_aisa_hota_framing_v1.jpg` open while you check. It shows what each view should look like.

## 1. Test `01_Straight.esp` first
1. In Chrome, open **earth.google.com/studio** and sign in.
2. Choose **Import** (start screen, or **File → Import**) and pick `01_Straight.esp`.
3. Check four things:
   - the project says **1080 × 1920, 30 fps, 90 frames**;
   - frame 0 looks straight down, north up, with the round **Matka Chowk** in the exact middle;
   - when you press play it moves at once and pushes in on the chowk;
   - from frame 79 it stands still, and the two straight avenues (Jan Marg and Madhya Marg) cross the picture like an **X**.
4. If anything is different, stop and send me a screenshot.

## 2. Check `02_Grid.esp`
Frame 0 is the same chowk. At frame 134 it stands still and shows about 5.5 km of the city, with the chowk in the upper third. The grid lies
diagonally, as it really does. Don't rotate it.

## 3. Render each project on its own

| Project | Frames | In the Reel | ZIP name |
|---|---|---|---|
| `01_Straight` | 90 | 0–3 s, and its first frame again at the very end | `01_Straight.zip` |
| `02_Grid` | 150 | 39.4–44.4 s | `02_Grid.zip` |

- **Output:** image sequence (JPEG), **1080 × 1920**, 30 fps, the whole range.
- **Attribution:** **on**, in the same place as your earlier renders (bottom left). It then sits under the subtitles and left of the Reel
  buttons. Use the same place in both.
- **3D tracking data (.jsx):** please tick it for both. The hook needs it: the real map turns into my 3D model of the same crossing, from exactly the same camera.
- **The kit's KML:** not needed. If you load it, hide it before you render. Its pin is in the middle of Sector 17, not on a road.

One extra file per project is normal (91 or 151). It repeats the last still, and I leave it out.

## 4. ZIP each project on its own
Keep everything inside: the frames, `ImagerySources.txt` and the `.jsx`. Don't rename the frames. Upload to Drive as "Anyone with the link"
and paste the two links in the chat.

## 5. If an import fails
1. Make a new blank project: 1080 × 1920, 30 fps, 90 frames.
2. Add a camera keyframe (position and rotation) at frame 0, move the camera, and add another at frame 79. Any two views will do.
3. **File → Export**, and send me the `.esp` it saves. I'll rebuild both from it.

`KEYFRAME_SHEET.md` has every number if you'd rather build a shot by hand.

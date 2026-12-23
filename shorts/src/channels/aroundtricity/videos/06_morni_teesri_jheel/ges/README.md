# Morni Hills ki teesri jheel: your Google Earth Studio steps

Four camera projects, 630 frames, no text or lines on the map. **Imported and rendered by the owner on 23 December 2026: all correct, so the
`.esp` files are frozen.** The steps below are how it was done.

In the ZIP, `render_these` holds the four projects. `spare_500m` holds two spares that you only need if Sherla looks soft.
Keep `morni_teesri_jheel_framing_v1.jpg` open while you check. It shows what each view should look like.

## 1. Test `01_Tikkar_push.esp` first
1. In Chrome, open **earth.google.com/studio** and sign in.
2. Choose **Import** (start screen, or **File → Import**) and pick `01_Tikkar_push.esp`.
3. Check four things:
   - the project says **1080 × 1920, 30 fps, 180 frames**;
   - frame 0 looks straight down, north up, with the two small Tikkar lakes left of the middle;
   - when you press play it moves at once, and pushes in to both lakes;
   - from frame 162 it stands still, with both lakes whole and the hill between them.
4. If anything is different, stop and send me a screenshot.

## 2. Check Sherla in `03_Sherla_reveal.esp`
Import it and go to **frame 104**. The pond should be in the middle, with a narrow road reaching its lower left corner. In your last
Morni render it was a **pale green patch, not blue**, about 120 m wide and 180 m long. *(Your render of 03 then showed it full and jade green, with raised banks.)*
- **Sharp:** carry on.
- **Soft or blurry:** use the two files in `spare_500m` **instead of** 03 and 04. They show Sherla 500 m across, not 300 m.
- **No pond there:** stop and send me a screenshot.

## 3. Render each project on its own

| Project | Frames | In the Reel | ZIP name |
|---|---|---|---|
| `01_Tikkar_push` | 180 | 0–6 s | `01_Tikkar_push.zip` |
| `02_Find_the_third` | 150 | 10–15 s | `02_Find_the_third.zip` |
| `03_Sherla_reveal` | 150 | 15–20 s | `03_Sherla_reveal.zip` |
| `04_Three_lakes` | 150 | 51–56 s | `04_Three_lakes.zip` |

- **Output:** image sequence (JPEG), **1080 × 1920**, 30 fps, the whole range.
- **Attribution:** **on**, in the same place as your earlier renders (bottom left). The Google Earth logo then sits under the subtitles
  and left of the Reel buttons. Use the same place in all four.
- **3D tracking data (.jsx):** optional, but please tick it. It keeps the pulse and the name exactly on the lakes.
- **Your KML:** not needed. If you load it to check the pins, hide it before you render.

One extra file per project is normal (181 or 151). It repeats the last still, and I leave it out, so the total stays 630.

## 4. ZIP each project on its own
Name each folder and ZIP after its project, as in the table. Keep everything inside: the frames, `ImagerySources.txt` and the `.jsx`. Don't rename
the frames. If you used the spares, keep `_500m` in the name. Upload to Drive as "Anyone with the link" and paste the links in the chat.

## 5. If an import fails
1. Make a new blank project: 1080 × 1920, 30 fps, 180 frames.
2. Add a camera keyframe (position and rotation) at frame 0, move the camera, and add another at frame 162. Any two views will do.
3. **File → Export**, and send me the `.esp` it saves. I'll rebuild all four from it.

`KEYFRAME_SHEET.md` has every number if you'd rather build a shot by hand.

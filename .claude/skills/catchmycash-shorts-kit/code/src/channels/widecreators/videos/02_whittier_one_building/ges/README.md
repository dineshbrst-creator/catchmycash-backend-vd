# Google Earth Studio: your part (about 10 minutes)

The file `whittier_one_building_v2.esp` holds the whole camera path: 60.13 s, 1,804 frames, 903 camera keys. The
overlays, captions and sound are already timed to it.

1. On a computer, open **Chrome** and go to **earth.google.com/studio**. Sign in with any Google account. If Earth
   Studio asks for access, fill in its short form.
2. Download `whittier_one_building_v2.esp` from this folder on GitHub (open the file, then the **Download raw file** button).
3. In Earth Studio choose **Import** (on the start screen, or **File → Import**) and pick the `.esp` file.
4. Press play once. The camera should start over all of Alaska, dive onto one building in Whittier, and end on the
   same building. If it starts somewhere else, stop and tell Claude; the file format then needs a fix.
5. Click **Render** and set:
   - **Dimensions:** Custom, **1080 × 1920**;
   - **Frame rate:** 30;
   - **Attribution:** keep it on and choose **bottom left** (it is required, and the bottom-left corner is clear of our
     graphics);
   - **Advanced → 3D tracking data:** tick it (After Effects JSON). It lets Claude lock the overlays to the footage.
6. Click **Start**. When it finishes, Earth Studio downloads a **zip** (the frames + `tracking.json`).
7. Send the zip to Claude: upload it to Google Drive and share the link in the chat, or connect your computer to
   the session.

Then Claude:
1. puts the frames in `shorts/public/ges/whittier_v2/` and sets `ges` in `map.ts`;
2. sets `fovV` from `tracking.json`'s `fovVertical`;
3. re-traces the 9 `EST` coordinates (the tower, the Buckner Building, the school, the tunnel portals) on the frames;
4. renders the 1080×1920 `Video` with `cloud_render.sh`;
5. mixes the sound at −14 LUFS.

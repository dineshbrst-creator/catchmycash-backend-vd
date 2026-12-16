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
2. ~~sets `fovV` from `tracking.json`'s `fovVertical`~~ *(superseded, C2.6)*: this Earth Studio version wrote an After
   Effects script (`whittier_one_building_v2.jsx`), not `tracking.json`. `scripts/map_track.ts` turns it into
   `ges/track.json` (Earth Studio's own camera for every frame; vertical lens 20.0°), and the overlays use it;
3. re-traces the `EST` coordinates on the frames (`scripts/map_trace.ts`, `src/engine/tools/map_trace_sheet.py`);
4. renders the 1080×1920 `Video` with `cloud_render.sh`;
5. mixes the sound at −14 LUFS.

## Done (C2.6, v3)

The owner rendered this project (1,805 JPEG frames, 2.1 GB zip, shared from Drive). Earth Studio imported our `.esp` as
written. Findings:
- the lens is **20.0° vertical** (After Effects zoom 5,444.43 px for 1,920 px), not the 35° the path was planned with;
- Earth Studio's globe is a **sphere of radius 6,371,010 m**: its camera positions sit 20 km from WGS84 positions;
- its camera rotations match ours to 0.14° on average (After Effects order Rx·Ry·Rz);
- at Whittier the imagery is **flat** (no 3D buildings): the facades in the photo are baked in, so places trace at
  ground level;
- the path dived onto a guessed Buckner location 200 m west of the real building, so v3 holds frame 930 (the real
  building in view) and pushes in (`retime` in `map.ts`).
- Imagery credit (Earth Studio's `ImagerySources.txt`): Landsat / Copernicus, Data SIO, NOAA, U.S. Navy, NGA, GEBCO,
  IBCAO, Airbus, Maxar Technologies, CNES / Airbus. The Google Earth logo is burned into every frame.

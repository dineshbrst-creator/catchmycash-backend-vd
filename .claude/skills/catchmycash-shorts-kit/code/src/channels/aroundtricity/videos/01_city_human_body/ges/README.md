# Google Earth Studio: your part (about 10 minutes)

The file `chandigarh_city_human_body_v1.esp` holds the whole camera path: 57.73 s, 1,732 frames, 867 camera keys
(heading 56°, so the Capitol is always at the top, like a head). The overlays, Hinglish captions and sound are already
timed to it.

1. On a computer, open **Chrome** and go to **earth.google.com/studio**. Sign in with any Google account.
2. Download `chandigarh_city_human_body_v1.esp` from this folder on GitHub (open the file, then **Download raw file**),
   or use the copy Claude sent in the chat.
3. In Earth Studio choose **Import** (on the start screen, or **File → Import**) and pick the `.esp` file.
4. Press play once. The camera should start low over **Sector 17**, pull up until all of Chandigarh fills the frame,
   dive onto the **Capitol Complex**, circle the **Open Hand**, fly back to Sector 17, the parks and the **Rose Garden**,
   rise over the whole grid again, drop onto **Sector 22**, and end over Sector 17 where it started. If it starts
   somewhere else, stop and tell Claude.
5. Click **Render** and set (the same as Whittier):
   - **Dimensions:** Custom, **1080 × 1920**;
   - **Frame rate:** 30;
   - **Attribution:** on, **bottom left**;
   - **Advanced → 3D tracking data:** tick it.
6. Click **Start**. When it finishes, Earth Studio downloads a **zip** (the frames + the After Effects `.jsx`).
7. Upload the zip to Google Drive, set it to "Anyone with the link", and paste the link in the chat (as for Whittier).

Then Claude:
1. puts the frames in `shorts/public/ges/chandigarh_v1/` (gitignored) and sets `ges` in `map.ts`;
2. turns the `.jsx` into `ges/track.json` (`scripts/map_track.ts`), so the overlays lock to Earth Studio's own camera;
3. re-traces on the frames: the `EST` walking path in Sector 22, and checks the OSM shapes against the imagery;
4. renders the 1080×1920 `Video` with `cloud_render.sh` and mixes the sound at −14 LUFS.

Credit in the post's description: "Map data © OpenStreetMap contributors; imagery Google Earth" (Earth Studio also burns
its own attribution into the frames).

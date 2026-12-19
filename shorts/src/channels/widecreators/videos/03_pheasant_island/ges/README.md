# Google Earth Studio: your part (about 10 minutes)

The file `pheasant_island_v1.esp` holds the whole camera path: 50.63 s, 1,519 frames, 760 camera keys. The overlays,
captions and sound are already timed to it.

1. On a computer, open **Chrome** and go to **earth.google.com/studio**. Sign in with any Google account.
2. Download `pheasant_island_v1.esp` from this folder on GitHub (open the file, then the **Download raw file** button),
   or use the copy sent in the chat.
3. In Earth Studio choose **Import** (on the start screen, or **File → Import**) and pick the `.esp` file.
4. Press play once and check the path:
   - it starts high over France and Spain and dives onto a tiny island in the Bidasoa river, between Hendaye and Irun;
   - at about 4–7 s it pulls out to show the river and the bay;
   - at about 43 s it pulls far out over the coast (San Sebastián and Bayonne, turned 45°);
   - it ends back over the island.
   If it starts somewhere else, stop and tell Claude.
5. Click **Render** and set:
   - **Dimensions:** Custom, **1080 × 1920**;
   - **Frame rate:** 30;
   - **Attribution:** keep it on, **bottom left**;
   - **Advanced → 3D tracking data:** tick it.
6. Click **Start**. Earth Studio downloads a **zip** (the frames and a `.jsx` file with the camera).
7. Upload the zip to Google Drive, set it to "Anyone with the link", and paste the link in the chat.

Then Claude:
1. puts the frames in `shorts/public/ges/pheasant_v1/` and sets `ges` in `map.ts`;
2. runs `scripts/map_track.ts` on the `.jsx` to write `ges/track.json` (Earth Studio's own camera for every frame);
3. re-traces the `EST` places on the frames (the river banks, the city centres) and checks the island and border outlines;
4. renders the 1080×1920 `Video` with `cloud_render.sh` and mixes the sound at −14 LUFS.

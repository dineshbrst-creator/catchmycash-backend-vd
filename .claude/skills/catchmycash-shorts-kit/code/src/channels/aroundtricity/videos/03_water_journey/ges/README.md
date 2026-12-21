# Google Earth Studio: your part (about 10 minutes)

The file `chandigarh_water_journey_v1.esp` holds the whole camera path: 52.90 s, 1,587 frames, 794 camera keys. The
voice, captions and graphics are already timed to it.

1. On a computer, open **Chrome** and go to **earth.google.com/studio**. Sign in with any Google account.
2. Download `chandigarh_water_journey_v1.esp` from this folder on GitHub (open the file, then the **Download raw file**
   button), or use the copy sent in the chat.
3. In Earth Studio choose **Import** (on the start screen, or **File → Import**) and pick the `.esp` file.
4. Press play once and check the path:
   - **0–4 s:** over Sukhna Lake, with the sectors beside it;
   - **4–6 s:** it rises very high, over Punjab and the Himachal hills;
   - **6–12 s:** it dives onto **Bhakra Dam**, looking at the wall with Gobind Sagar behind it, then turns slowly and closes in;
   - **12–18 s:** it pulls back over Nangal and follows the canal south past Ropar;
   - **about 19.5 s:** a high view, Kajauli at the bottom and Chandigarh at the top; **20–23 s:** close over Kajauli,
     by the canal near Morinda;
   - **24–27 s:** it flies east into Chandigarh; **27–31 s:** over Sector 39;
   - **32–38 s:** down to the houses of Sector 40, then up again;
   - **40–44 s:** the whole city from above; **45–49 s:** very high again, the whole route from Bhakra to Chandigarh;
   - it ends back over Sukhna Lake.
   If it starts somewhere else, stop and tell Claude.
5. Click **Render** and set:
   - **Dimensions:** Custom, **1080 × 1920**;
   - **Frame rate:** 30;
   - **Attribution:** keep it on, **bottom left**;
   - **Advanced → 3D tracking data:** tick it.
6. Click **Start**. Earth Studio downloads a **zip** (the frames and a `.jsx` file with the camera).
7. Upload the zip to Google Drive, set it to "Anyone with the link", and paste the link in the chat.

Then Claude:
1. puts the frames in `shorts/public/ges/water_v1/` and sets `ges` in `map.ts`;
2. runs `scripts/map_track.ts` on the `.jsx` to write `ges/track.json` (Earth Studio's own camera for every frame);
3. fits the ground height (the dam, the Punjab plains and Chandigarh sit at different heights) and re-traces the `EST`
   places on the frames: the Kajauli waterworks, the Sector 39 water works, the Sutlej below the dam, the home;
4. renders the 1080×1920 `Video` with `cloud_render.sh` and mixes the voice, music and sound effects at −14 LUFS.

## Done (C3.7)
The owner's zip arrived (1,588 frames, 1080×1920, imagery Airbus, Landsat / Copernicus, Maxar Technologies). The frames
are in `shorts/public/ges/water_v1/` (2.8 GB, gitignored); `track.json` (1,588 frames, fov 20.000°) and `motion.json` are
committed. The camera keys in `map.ts` are those the owner rendered (`keysIn: 'footage'`): **do not run `map_esp.ts`
again**, it would overwrite this `.esp`. The voice is 1.16 s longer than the footage (the new CTA), so `ges.clock` slows
the last beat on the footage's slow frames (`contentClock`).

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

## Done (C2.9, v2)

The owner rendered this project (1,733 JPEG frames 1080×1920, 3.1 GB zip, shared from Drive; the After Effects `.jsx`
gave `ges/track.json`, lens 20.0° as planned). Findings:
- **Chandigarh's ground is ~380 m above sea level** (fitted on roundabouts: 375 m at the Sector 16/17 corner, frame 900;
  388 m on the Capitol road, frame 510). The overlays now sit on that ground (`ground` in `map.ts`, D59); top-down shots
  barely change, tilted shots moved up to ~240 px.
- The v1 keys were planned at sea level, so the **Open Hand dive** centred ~500 m short, reached the treetops at frame 738
  and went **under the terrain (frames 794–860 are black)**. v2 holds frame 718 (3.1 km up, the Open Hand's sunken square
  in view) with a 1.12× push-in, then cuts to frames 882 → 897 (already over Sector 17), which flow into the live footage.
  The push-in stays ≤ 1.12 so the Google Earth logo remains in frame.
- Imagery credit (`ImagerySources.txt`): **Airbus**. The Google Earth logo is burned into every frame.
- For the next inland map video: plan the keys with the ground height (alt above the terrain, not sea level).

## v3 (C2.10): the same footage, a new voice
v3 keeps these frames but uses a new, slower voice take (63.2 s instead of 57.7 s). `ges.clock` in `map.ts` maps every
camera-key word of the new take to the same word of the old one (`audio/words_viraj_v2.json`), so the footage plays at
0.7–1.4× speed between words and each move still lands on its word; frames in between are blended. The retime segments
(Open Hand hold, cut to Sector 17) are in footage time.

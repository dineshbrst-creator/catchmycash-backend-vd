# Map videos (satellite geography shorts): the map engine

The format: one continuous satellite camera, glowing regions, pins, word captions and title slams (research:
`research/MAP_VIDEOS.md` in the repo). First video: `widecreators/02_whittier_one_building`.
The complete context and history of the map videos (both videos, every version, decisions, services, restore steps) is
`map-based-handover.md` in the repo root.

## How a map video is made
1. **Facts:** `facts.md`, one row per claim, with sources and coordinates. Mark guessed coordinates `EST`.
2. **Script:** `script.txt` with `[beat]` markers, then the ElevenLabs voice → `words.json`, then `timeline.py` → `timeline.ts`
   (as for 3D videos).
3. **Story file:** `map.ts` (camera + overlays). Every time comes from `w('word')`, the start of a spoken word, so a
   new voice take re-times everything.
   - Camera keys: `aim(t, [lon, lat], range_m, heading, tilt)`. They are interpolated in look space, so the subject stays
     centred through turns.
   - Tilted shots near mountains: look from over water or flat ground. The camera sits `range × sin(tilt)` behind
     the target at `range × cos(tilt)` altitude.
   - Overlays: `region`, `route` (+ `movers`), `pin`, `label`, `icon`, `chips`, `title`, `year`, `counter`, `people`, `tag`,
     `sign` and `night` (see `src/engine/map/spec.ts`).
4. **The `KIND` file** contains `map`. `remotion.config.ts` then registers the map engine's Root; the composition ids stay
   `Video` / `Preview`.
5. **Checks:** `VIDEO=<id> npm run gates` runs `src/engine/map/check.ts`. HARD failures: key order, overlays off screen
   (including sign and chip widths), missing Earth Studio frames.
6. **Earth Studio project:** `npx tsx scripts/map_esp.ts` writes `ges/<title>.esp`. The owner imports it in Google Earth
   Studio, renders 1080×1920 at 30 fps with attribution and 3D tracking data, and sends the zip (`ges/README.md`).
7. **Preview before the footage:** `cloud_render.sh` renders the overlays on a STAND-IN map (Natural Earth 1:10m). It is
   for timing only.
8. **With the footage** (done for Whittier in C2.6):
   - put the frames in `public/ges/<dir>/` (gitignored) and set `MAP.ges`;
   - `VIDEO=<id> npx tsx scripts/map_track.ts <export>.jsx` writes `ges/track.json` (Earth Studio's camera per frame), and
     `map.ts` sets `ges.track` to it: the overlays then use Earth Studio's exact camera and lens (its globe is a sphere of
     radius 6,371,010 m; the lens was 20.0° vertical);
   - re-trace every `EST`: `python3 src/engine/tools/map_trace_sheet.py <id> out.jpg <frame> --grid --all` draws the
     overlays on a frame, and `npx tsx scripts/map_trace.ts <frame> x,y` turns a pixel into [lon, lat];
   - if a place is out of the footage, a `retime` segment can hold a frame and push in (zoom ≤ 1.3) instead of re-rendering;
   - then gates and render `Video`.
9. **Sound:** `npx tsx scripts/map_cues.ts` places the SFX from the overlay and camera timings → `cues.json` → `mix.py`.

## Rules learned (C2.5)
- An empty frame (no graphic for > 0.5 s) reads as dead air: start the next graphic on the word that leads into it.
- Titles fit automatically: the font size is capped so the longest line is ≤ 990 px wide.
- Hand-drawn coastline polygons go wrong: highlight water with a pin + icon until it can be traced on the footage.
- Big polygons that reach behind the camera must be clipped at the near plane (done in `standin.tsx`), or the fill flips.

## City shapes, Hinglish, heartbeat (C2.8, example `aroundtricity/01_city_human_body`)
- **Plan with fovV 20** (Earth Studio's lens at 1080×1920): ground view height ≈ 0.3527 × altitude, width ≈ 0.1984 × altitude.
  A 9.8 km figure fills ~1,150 px at 46 km.
- **Real outlines from OpenStreetMap:** Nominatim (`polygon_geojson=1`, 3 s between requests; Overpass drops from the
  sandbox), simplified to ~4 m, written into the video's `places.ts`, credited "© OpenStreetMap contributors" (ODbL).
- **A city's own "up":** for a grid city, turn every shot to the grid's bearing (Chandigarh 56°) and place shapes in a
  city frame `C(x, y)` (metres right / up of an origin) so metaphor drawings (the human outline) stay upright.
- **Hinglish voice:** write `script_pairs.txt` (marker / Roman caption line / spoken line, token for token, `_` joins
  spoken words); `python3 src/engine/tools/hinglish.py build` → `script.txt` + `audio/tts_text.txt`; TTS with
  `/with-timestamps`; `hinglish.py words` → `words.json` with Roman words and spoken times; then `timeline.py`. Spoken
  text in mixed script (Hindi words in Devanagari) is said more correctly than Roman Hinglish; check with speech-to-text.
  Write **Indian names in Devanagari too** (चंडीगढ़): the Roman "Chandigarh" was read the English way (C2.11, D61).
  To fix one word in an approved take, re-voice only its sentence (same settings, a few takes, the closest in pitch and
  length), splice it in the following pause, then `tighten.py` and `timeline.py` again: the other words keep their times.
- **Overlay extras:** region `pulse` (beats per second: a lub-dub glow), icon `pulse` / `color`, icons heart, lungs,
  brain, hand, court, tree, flower; `MAP.standin = {box, lines, areas}` draws streets and parks on the stand-in map;
  `map_cues.ts` adds a heartbeat sound on every beat of a pulsing region.
- **Gates:** an overlay's anchor must stay on screen while it shows. When the camera leaves, end the overlay first (or
  give a big region a `labelAt` inside the frame).

## Inland cities: the ground height (C2.9, D59)
- Earth Studio draws its imagery on terrain. Away from the sea, set `MAP.ground` (m above sea level, a number or
  `(lon, lat) => h`) or tilted shots put overlays below the real places (Chandigarh ~380 m: ~240 px).
- Fit it on sharp ground points in tilted frames (roundabouts at sector corners): project the point for h = 0…500 m and
  keep the h that lands on the pixel.
- Plan camera keys **above the terrain**: keys planned at sea level put Chandigarh's Open Hand shot under the ground
  (67 black frames). Check `track.json` altitudes against the ground before rendering.
- A push-in (`retime.zoom`) must keep the burned-in Google Earth logo in frame: ≤ ~1.12 when anchored at the top.

## The clean look, a new voice on old footage, softer sound (C2.10, D60)
- **`MAP.look = 'clean'`** (engine `src/engine/map/clean.tsx`): glowing double-line borders with a tracing spark and an
  inner-glow fill, pill labels with a coloured dot, round gradient badge icons with a ripple, outlined titles, karaoke
  captions (the spoken word in gold), soft scrims. The classic look stays the default (older videos render unchanged).
- **A new voice take on footage planned for an older take:** set `ges.clock` to anchor pairs [new word time, old word
  time] (the camera-key words); the footage follows with a smooth (monotone cubic) clock and blends frames instead of
  repeating them. Retime segments stay in footage time. Keep the speed between ~0.7 and 1.4.
- **Natural voice, short pauses:** `python3 src/engine/tools/tighten.py <tts.mp3> <words.json> <script.txt> <voice.wav>
  <words out>` caps the pauses (beats 0.55 s, sentences 0.40, commas 0.26, words 0.16), keeps the word times true, and
  runs a light voice chain (high-pass, de-mud, de-ess) + loudnorm −16.
- **Soft sound set** (`map_cues.ts` with the clean look): soft hit only on big one-line titles and years, soft pops,
  soft whooshes, heartbeats only on focus regions, one shimmer on the outline reveal; `MAP.bed` names the music bed.
- Stills without copying the 3–5 GB footage: bundle with `--public-dir` pointing at a folder that holds a symlink
  `ges/<dir>` to the real frames (46 MB bundle, ~20 s for 13 stills).

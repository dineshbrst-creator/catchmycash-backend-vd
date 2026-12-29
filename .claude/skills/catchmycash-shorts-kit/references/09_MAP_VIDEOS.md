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

## The owner's own Earth Studio project, explainer graphics (C3.1, D62–D64, example `aroundtricity/02_morni_twin_lakes`)
- **The owner may send their own `.esp` + render zip with their KML burned in** (outlines, labels, markers). Then: decode the
  `.esp` for the camera beats, `map_track.ts` + `ges_motion.py` as usual, fit `ground` on the burned-in outlines (Morni 660 m,
  median 0.4–0.6 px), lay the voice on their camera with `ges.clock` word anchors, and **complement** what is burned in: no
  second outline fill, labels and badges where the KML has none, big words. Blank the KML file references (`"url"`) in the
  committed `.esp` copy (they point at the owner's files; the repo is public).
- **Explainer kinds** (`src/engine/map/extras.tsx`, each with a sound in `map_cues.ts`):
  - `ripple` {at, r (m), n, period, color}: rings on the ground (a target, still water, "look here");
  - `gauge` {bars [{label, tone, at}], level, eqAt, eqText, x, y, h}: glass tubes fill to one level, "=" badge, leader lines;
  - `section` {left, right, title, soilAt, rockAt, crackAt, flowAt, askAt, labels, y}: an underground cross-section card;
  - `stamp` {text, tone, rot, y}: a rubber stamp slam (the font sizes itself to the text);
  - `note` {icon, text, sub, tone, y}: a source or call-to-action card;
  - `route` `arc` (m up; negative = under the ground), `flow` (glowing dots), `caps` (ruler ends); icons `lake1`, `lake2`,
    `mountain`, `question`, `boat`, `eye`, `drop`, `chat`, `doc`, `arrowdown`; tone `cyan`.
- **Layout lessons:** keep labels and badges off the caption line (y ≈ 1,250); number badges in story order (a letter can
  read as the other name: a gold "B" on Chhota read as "Bada"); an anchor that passes a frame corner in a fast move fails
  the gates: start the overlay once it swings in.
- **C3.4 (example `widecreators/03_pheasant_island`):** `calendar` {a, b, split, paint, dur, hand, now, y, r, pills}: a 12-month
  wheel shared by two owners (the hand paints each half; the hub flag shrinks and grows back at each change of owner, timed
  by the pure `engine/map/calendar.ts` that the sound cues share; at rest it shows the half the hand came from; sounds: clock
  + pop); icons
  `flagFR`, `flagES` (own colours), `crown`, `ring`, `swords`. Borders from OSM: the shared edge of the two sides' town
  boundaries (Nominatim polygons), tinted per side with the far corners off screen.
- **C3.5 (Pheasant Island on the footage):** check every overlay on real frames (`map_trace_sheet.py`) before rendering: guessed
  river-bank points sat on roofs (trace water paths with `map_trace.ts`), and a red stamp vanished on red roofs (`plate: true`
  gives it a cream backing). Tints need ~0.34 opacity on real imagery. A region's `dim` darkens the whole frame: give it `dimTo`
  so it lifts when the camera pulls out (v4 ran 40 % darker than the footage there). For US viewers (D66): an American football field
  (120 × 53⅓ yd) instead of a soccer pitch, US dates; icon `football`.
- **C3.6 (example `aroundtricity/03_water_journey`, a journey across two states):** one continuous flight, every key over the
  terrain (`aimG`: `aim` + `ground` at the target, D59); rise / move / descend keys for long moves (a fast low flight makes
  the ground whiz past); headings planned so they never cross north. An unlabelled route (a canal, a pipeline) passes the
  gates while any part of its line is on screen (D67). Icons `dam`, `pump`, `filter`, `house`, `tap`, `well`. Places not in
  OSM (water works) stay `EST` until traced on the footage. A pin's label sits 205 px above the point: check it against a
  counter or title at the top; a `label` with `dy` can sit under the pin instead.
- **C3.7 (the water journey on the owner's footage; engagement + CTA):** a journey story gets a **progress bar** under the
  captions (`journey` {stops [{icon, label, tone, at}], done}: stops light up as the voice reaches them, gold at `done`), and
  a follow CTA is **shown as an action** (`follow` {handle, text, sub, icon, button, tapAt}: a finger taps the button, it
  turns to FOLLOWING ✓; the handle from the channel's `profile.ts`); both leave 0.35 s before the end so the loop frame is
  clean (D70). A guess prompt ("Andaza lagao: kitne km?") holds the eye through a fast camera swing; the counter answers it.
  When the owner has rendered our `.esp`, freeze its keys (`keysIn: 'footage'`) and change only `ges.clock` when the voice
  changes; never run `map_esp.ts` again (D69). Places only visible for a moment (the real water works) get a pin while on
  screen; the symbols stay where the camera holds. Icons `canal`, `bell`, `pointer`.
- **C3.8 (pronunciation):** "Tricity" is spoken ट्राई-सिटी ("trai-si-tee"; the Roman word was read "tri-si-TEE"), the
  caption keeps "Tricity" (D71). Speech-to-text cannot tell such variants apart: make a few takes in a few spellings and
  measure the vowel (a diphthong "ai" = F1 falling, F2 rising; length and loudness for the stress). If the new voice outruns
  the music bed, use a slightly slower copy of the bed (`atempo`, ~1 %) via `MAP.bed`, or the fade is cut.
- **C3.10 (separate shots for an edited video):** put the shots in the video's `shots.ts` (`from`, `to`, `frames`, `hold`,
  `edit`) and run `VIDEO=<channel>/<video> npx tsx scripts/map_shots.ts`: one `.esp` per shot + `ges/KEYFRAMES.csv` (D72;
  example `aroundtricity/04_flower_colour_code`). Straight down, north up, one move, an exact hold. An `.esp` that exists is
  not changed without `FORCE=1`. Key times are frame / duration (D73).
- **C3.11 (the finished edited reel, example `aroundtricity/04_flower_colour_code`):** `KIND` = `edit` (own `Root.tsx`, `Reel.tsx`,
  `check.ts`; D74). One track per shot (`map_track.ts <shot>.jsx track_<shot>.json`), drawn with `projector(trackPose(...))`. Cut on the
  spoken word (keep one object in the same screen position across the cut); let the tracked outline open as a window into the 3D
  model; label photos as species, models as illustration (D75). Blender: build by script, small preview first, then all frames
  (Cycles CPU 8 samples, `denoising_prefilter = 'FAST'`). Render with `PUBLIC_DIR=public/ges/<name>`.
- **C3.12 (several real places, example `aroundtricity/05_chandigarh_8_ped`):** check each place on OpenStreetMap (Nominatim) and on earlier
  Earth Studio frames before making the `.esp`; keep every candidate of an unclear place in frame and say so (D77). `look(place, width)` in
  `shots.ts` keeps the subject above the captions. Its `check.ts` reads every `.esp` back.
- **C3.15 (the edit of that reel):** keep the edit's data in `edit.ts` and let `check.ts` compare every on-screen name with its spoken word; put a sign on a pole only
  where the place is confirmed (D79); fade the map tint out above the logo; show a timing draft with held model frames and full-size stills before a long
  GPU render (D78).
- **C3.16 (v2 of that reel, a new story on the same material):** one shot table (`SEGS`) drives maps, photos and models; Blender scenes are re-timed by pairs of frames, never
  rebuilt (D80, `blender/times.ts`, `render.py times:…`). A score with baked-in transition sounds is cleaned by its own loop (`audio/score_v2.py`). Numbers on plates: lower value,
  year of the count, past tense for a plan (D81).
- **C3.17 (credits off the picture, D82):** only when the owner asks. Never cover Earth Studio's own logo; put every credit in the post caption and let `check.ts` compare it with
  `photo_credits.json` and Instagram's 2,200 characters. The follow card for edited reels is `Follow` in that video's `art.tsx`.
- **C3.19 (full GPU renders):** send all remaining frames as one server job (D84), test the full-size frames for single-frame jumps (a preview with held frames hides them), and
  soften a hard visibility switch with a short masked fade (`blender/soften.py` in `aroundtricity/05_chandigarh_8_ped`).
- **Unconfirmed claims (D64):** attribute them ("Haryana Tourism ke mutabik… bataya gaya hai"), say a theory in the
  subjunctive ("pahunchta ho"), then show "not confirmed" and leave the question open (the comment hook).
- **C3.20 (short shots in hills, example `aroundtricity/06_morni_teesri_jheel`):** optional shot fields in `shots.ts`: `ground` (this place's own height above sea level, D86), `lead` (a still start), `ramp`
  (speeding up / slowing down; a third number makes the first frame move at once), `focus` (a small subject glides evenly to its place while the camera zooms). Match the frame **widths** of a camera sheet and keep the
  default 20° lens (D85). Unknown sharpness: ship a spare pair that ends farther out (D87). Check a small lake on dated Sentinel-2 photos too (D88; free, `sentinel-cogs` on AWS, 10 m a pixel; heights from
  `elevation-tiles-prod`). Export `SHEET()` for a keyframe table in the owner's own order.
- **C3.21 (the edit of that reel):** a name that must stay secret until a moment is a gate, not a habit: `check.ts` looks for it in the voice, the captions and every on-screen text before its frame (D90). A follow
  card on top of a fixed length comes after the story, and both lengths are delivered (D89). Captions: two lines of 30 letters at most, the box ends at x 931 of 1080 (D91; ` // ` in the script starts a new caption).
  Real 10 m height lines (terrain tiles → `contours.json`) can leave the map and become the ridge of a photo. When a map dissolves, keep its lowest 230 px sharp: Earth Studio's logo lives there.
  Sound: measure every **word** against the other sounds in the speech band, not only the whole mix; effects step back under words. Blender water: a finer mesh and a weaker mirror image of the sun stop square glints;
  hide soft lamps from reflections. Let the scene frame be the reel frame, and export the pixels the drawn lines hang on (`model_anchors.json`).
- **C3.22 (finishing it):** `audio/master_v1.py` of that video makes voice / music / effects stems and a master at one constant level (`mix.py` can drift by 1 dB when peaks are high). Test full-size model frames by
  comparing each with the average of its two neighbours, whole and in cells: it finds a flash, a pop and a switch.
- **C3.23 (from the map into 3D, example `aroundtricity/07_chandigarh_aisa_hota`):** build the place in metres from OpenStreetMap round the shot's own centre, give Blender the camera of `shotCam` (`camera01.json`), open the 3D picture in a ring from a
  landmark and only then let the camera leave (D93). Label it "3D illustration" from its first full frame; never draw an imagined layout on the satellite picture. Plan with frames of the real edit: `scripts/stills.mjs`, stand-in maps
  (`REMOTION_STANDIN=1` writes "PREVIEW" on them), estimated word times (`audio/estimate.py`), `scripts/plan_pdf.mjs` for the PDF. Measure in a local build where things land on screen (headline ends y 392, captions start y 1,526) before the shared GPU is asked (D97, `blender/batch.py`).
- **C3.25 (voice and sound of that reel):** when the 3D frames are already rendering, the voice must fit the picture: place the parts between two breaths on the beats (`audio/place_voice.py`) and let a gate compare every beat with its word (at most 12 frames early, 15 late). Read the
  frames of the sounds out of the scene files, not from the film. After the mix run `src/engine/tools/voice_clear.py`: no word less than 7 dB above music + effects (D99). A score can be cut from the channel's own pieces when tempo and key fit (`music_beats.py`); a kit
  that allows only approved audio gets two cue lists, with and without the proposal (D98).
- **C3.27 (finishing it):** look at every frame of a fast 3D moment in the draft, not at ten stills per scene, and let a script measure the gap between a moving object and the models under it (`blender/check_fan.py`: one height map, then every frame, 10 s; D100). One silent master
  with the follow card also gives the version without it (`select` on the frame numbers), so two renders make four files.
- **C3.28 (a diagonal subject, example `aroundtricity/08_leisure_valley`):** `head` in `shots.ts` turns the whole shot (0–360, the direction that points up on the phone), so a valley or an avenue stands upright; use one heading for all shots of a row (D101). Compare every scouting point of a kit with the mapped outline and
  aim at its middle (D102). Shots that follow each other as a row start already moving (`ramp` with a third number) and end still. If earlier Earth Studio frames of the area are at hand, draw the planned cameras from them: a framing picture and a moving guide for the owner, never committed (D103).
- **C3.29 (3D signs on the map, example `aroundtricity/08_leisure_valley`):** render each symbol once as a 90-frame turning loop with a transparent ground (`blender/build_toys.py`) and let it land on the real place, fly to the title row and stand in the wide view (D105). From the wide view into 3D: build the model round the shot's own camera point and heading,
  draw a frame round that piece of land on the map, then dissolve; no jump. Say exaggerated depth on the picture (D106). Cut a score at 90 bpm: one beat is 20 frames, so cuts and the final chord can sit on beats (D107). Dark plates behind headlines on bright 3D pictures, long names in two lines.
- **C3.30 (a hook with a question, example `aroundtricity/08_leisure_valley`):** one concrete 3D picture (the city opens like a lid), the question on the screen from frame 0, a stop ("Ruko!"), a hint, and the answer only when the story reaches it; a gate looks for the answer's words in headline, labels and captions of the hook (D108).
  From 3D into a map: end the 3D shot on the map's own camera (point, width, 20° lens, heading), stand three frames, dissolve over six (D109). Bloom and light rays: `blender/glow.py` on the finished frames (D110).
- **C3.32 (finishing the Leisure Valley reel):** decide the sample count with a test of six frames at half and full samples (numbers + three-times zoom), because the GPU is shared (D112). If a transition still runs where the shorter version ends, render those last frames on their own instead of
  cutting them out of the long master. An object that is seen from its first frame on must grow or fade in; look for this in neighbouring draft frames.
- **C3.33 (a landform in 3D):** measure the real depth or height in cross-sections of the public terrain tiles before drawing it, write the real and the drawn value side by side, and let one number set it for all scenes (D113). A low valley stays readable with thinner soil layers, bare earth in the steepest banks, a line along the cut edge and a camera that stands closer.
- **C3.35 (a supplied camera project, example `aroundtricity/09_sukhna_190`):** first check the picture width with the default lens (height above ground × 0.198) against what the sheet or preview means; wrong heights are corrected in a copy, everything else stays bit-equal (`ges/make_v2.ts`, D114). A place no earlier render shows: draw the guide from a public Sentinel-2 picture with its credit (D115).

## Icons on finished map renders (C3.37)
The owner's frames need no KML: project the real point with `projector(trackPose(track, frame), …)` at the ground height of `shots.ts` and draw the icon there (example `aroundtricity/09_sukhna_190/Reel.tsx`). Small 3D icons (rendered once, 90 frames, see-through) look best with a ring on the ground under them.
A marker says only what was checked: "water" stands where satellite pictures of several dates show water and the frame shows it too (D117). Look at an overview sheet with frames 216 px wide before a render: that is how a phone feed shows the reel (D116).
**Finding real dams (C3.38, D120):** at 1.4 to 2.6 m a pixel a small dam shows as a straight edge where its water stops. Crop each water place from the sharpest frame, draw the direction in which the terrain falls away, and accept a wall only within 30° of it. A published position rounded to 0.001° may be 70 m off: test the rounding box, not the point. Then a gold line on the wall and a 3D pin on the line (`blender/build_pin.py`, `Wall` and `Toy` in `art.tsx`); let a big title step back when the pins need its place (D121).
**The area behind a lake (C3.39, D122):** a catchment can be computed from public terrain tiles: priority flood from the lake over a 20 m grid (`blender/area_data.py`). Terrain alone may miss an inlet that runs beside the lake on a flat plain (first try 19.5 instead of 42 sq km): add the stream bed that is seen in the footage, then compare with the published size. Draw the line from the lake round both sides (`Area` in `art.tsx`).
**A 3D scene that ends in the map (D124):** print the tracked camera as centre and width in the scene's units (`blender/e1_cam.ts`), use the same terrain and satellite colours, and let the 3D camera follow these numbers from the cut on.

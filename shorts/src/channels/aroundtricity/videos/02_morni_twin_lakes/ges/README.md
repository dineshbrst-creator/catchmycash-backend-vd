# Google Earth Studio: the owner's project

`morni_twin_lakes_owner.esp` is the owner's own Earth Studio project ("Morni_Hills_Twin_Lakes_58s", 58 s, 1,741 frames at
30 fps, 1080 × 1920, lens 20.0°). The owner rendered it with their KML files loaded, so the frames already show the lake
outlines (cyan Bada, yellow Chhota), the small labels, the hill marker ("HILL BETWEEN THE LAKES") and, in the wide shot,
the Chandigarh / Panchkula / Morni Hills markers. The overlays in `map.ts` add to these and never redraw a second outline.

Files here:
- `morni_twin_lakes_owner.esp`: the camera (from the owner's render zip; the camera keys are the same as the uploaded .esp).
  The four KML file references are blanked in this public copy (they pointed at the owner's uploaded files); their names
  are kept, so to render it again in Earth Studio, re-add the KML files by hand.
- `track.json`: Earth Studio's camera for every frame, from the zip's After Effects `.jsx` (`scripts/map_track.ts`).
- `motion.json`: how much each frame changes (`src/engine/tools/ges_motion.py`), for the footage clock.

The frames (3.1 GB zip, 1,741 JPEGs, imagery Airbus) live in `shorts/public/ges/morni_v1/` (gitignored), so they exist only
in the container that downloaded them. To render again in a new container: download the owner's zip again, then unzip the
`.jpeg` frames into `shorts/public/ges/morni_v1/` (prefix `Morni_Hills_Twin_Lakes_58s_`, 4 digits).

The owner's camera, in footage seconds: hold on both lakes 0–4.5; pull out to ~176 km 4.5–9.5; wide hold to 11.5; dive onto
Bada 11.5–15.5; Bada 15.5–19; over the hill to Chhota 19–25; Chhota to 28; pull back to both lakes 28–31.5; tilt and orbit
round the hill 31.5–42 (the hill stays at pixel 540, 962 from 34.5 to 42.5); back to straight down 42–49.5; settle onto the
first frame (a loop) 49.5–58.

The ground under the overlays is **660 m** (`ground` in `map.ts`): the lake rings projected at 660 m match the outlines
burned into frames 0, 540, 780, 1,140 and 1,260 within 0.4–0.6 px (median).

Credit in the post's description: "Map data © OpenStreetMap contributors; imagery Google Earth / Airbus" (Earth Studio also
burns its own attribution into the frames).

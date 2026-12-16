# Map-based geography shorts: research (2026-12-16, C2.1)

The owner asked: how do we make map videos like the channel `thetopquest` (Instagram; also YouTube @theTopQuest,
"videos about Geography, Geopolitics and Maps"), at the same quality.

**Sources:**
- 3 of their Reels that the owner uploaded (A 85.7 s, B 70.7 s, C 108.7 s), measured with `shorts/src/engine/tools/sheet.py`
  and ffmpeg (ebur128);
- the cover image and 4 auto-frames of each of 16 of their latest YouTube Shorts.

Instagram is blocked from the sandbox. YouTube video pages ask for sign-in, so only the public thumbnails were read. **No
frames of theirs are stored in this repo**, because it is public.

## 1. What they make (measured)

| Item | Measured |
|---|---|
| Delivered file (Instagram) | 720×1280, 30 fps, H.264 1.8–2.5 Mbps, AAC 48 kHz. Instagram re-encodes, so the master is probably 1080×1920. |
| Length | 70.7 / 85.7 / 108.7 s (titles of the form "60 Seconds of…" also exist) |
| Loudness | −14.3 LUFS on all three, LRA 2.0–2.5 LU: voice and music bed, heavily compressed. Our `mix.py` target is −14 LUFS. |
| Hard cuts | A: **0** in 86 s (one continuous satellite camera). B: 13 cut frames in 4 clusters (whip transitions to a flat map and back). C: 4. |
| Hook | 0.0 s wide view (continent or state) → zoom to the place by about 1.0 s, with a pin drop → stacked 3-colour title at about 2.0 s ("Richest / Island in / The U.S."). |
| Captions | 1–3 words at a time, white bold rounded sans with a soft shadow, fixed at about 70 % of the height, word-synced to the voice. |

**The visual grammar** (from the frames):
1. **Base:** Google-Earth-style satellite imagery, sharp down to houses, with a blue bathymetry ocean at world scale. The camera
   pans and zooms continuously, sometimes with a low tilt over 3D terrain and buildings.
2. **Region highlight:** a polygon traced along real boundaries, filled with saturated red, purple, blue, yellow or green at
   about 60–70 % opacity. It has a thin lighter stroke, a soft outer glow, a slight drop shadow, and the map dims outside it.
   It animates in by a wipe or trace.
3. **Sub-features:** each gets its own colour and a small white label (a beach as a yellow line, a golf course in green, a
   marina in yellow, tennis courts in blue).
4. **Big titles:** 2–3 stacked lines, very heavy font, mixed colours (red / white / yellow-orange gradient), a drop shadow,
   and a pop-scale entrance. A red strike-through marks negations ("not in ~~Las Vegas~~").
5. **Numbers:** a yellow price tag chip ("$9.5 Million"), counting numbers ("89 Ac." counts up to "203 Ac."), and a 3D year
   ("2025", "1849").
6. **Icons:** flat white pictograms (people, CEO, building), 3D-style objects (golf cart, sports car, money stacks, gold bars),
   a 3D cartoon explorer character, old photos as tilted print cards, portrait bubbles with leader lines, and map shapes with
   eyes.
7. **Map-style switches:** satellite ↔ a flat colour map (an orange California, a purple California), whip transitions, state
   mosaics, dotted routes, globe insets, and 2–3 stacked split panels.
8. **Topics:** "richest / largest / strangest place in the U.S.", border oddities, "X vs Y: what's the difference?", and "why
   is…" geopolitics.

How they make it is **inferred, not confirmed**: most likely Google Earth Studio (camera + imagery) with After Effects
overlays (the GEOlayers plugin or hand-traced masks).

## 2. Can we match it "without losing 1 % quality"?

- **The format:** yes. Every element above can be built in our stack (Remotion + code), and our renders are 1080×1920, sharper
  than their 720p delivery.
- **Copying their videos one-for-one** (their scripts, voice, character or graphics): no. That is copyright infringement, it
  trips Instagram and YouTube "unoriginal / reused content" rules, and the project rule is original designs only. We make the
  **same format with our own stories**.
- **The one limit is imagery sharpness.** Their block-level crispness comes from Google's high-resolution imagery.
  - **Free open data:** Sentinel-2 is 10 m/px, which is too soft for a street-level zoom. NASA Blue Marble works only for
    world views.
  - **Google Earth Studio:** free, the same imagery. Online video for education or entertainment needs no permission, but on-screen
    "Google Earth" plus provider attribution is mandatory (stamped on every frame); promotional videos need approval; there is
    no licence without attribution. It is a browser app that needs a Google sign-in, so it runs on the owner's computer, not
    in the cloud sandbox.
  - **Satellite tiles inside Remotion** (Mapbox Satellite, or MapLibre with an imagery provider): fully automated in the
    cloud render. It needs an account, an API key (network secret), the host added to the environment, and attribution per the
    provider's terms.

## 3. Proposed build: a `map` kit (global)

1. **Map layer:** a Remotion composition renders satellite tiles with MapLibre/Mapbox GL. The camera (centre, zoom, bearing,
   pitch) is driven by the frame number, and rendering waits until every tile is loaded (`delayRender`), so there is no grey frame.
2. **Boundaries:** Natural Earth (public domain) for countries and states, US Census TIGER (public domain) for US places, and
   OpenStreetMap (ODbL, attribution) for islands, parks, malls and the like. Turf.js handles trace, area and centroid.
3. **Overlay layer:** glow fill, stroke, outer dim, trace-in, pins, labels and dotted routes, all projected with the same camera.
4. **Text:** word captions from the ElevenLabs timestamps we already use (`words.json`), plus title-slam, strike-through,
   counter and price-chip components.
5. **Icons:** our own original icon set (no Apple or other emoji art, no third-party logos).
6. **Sound:** the existing `mix.py` at −14 LUFS (matches their −14.3).
7. **Checks:** a tile-loaded gate, a caption-safe zone, and same-moment numbers against a reference.

**Owner decision needed first:** the imagery source (Google Earth Studio on the owner's computer, or a tile provider with an
API key for full automation in the cloud).

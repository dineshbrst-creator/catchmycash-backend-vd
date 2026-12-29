# Earth Studio handoff

These four model-version 18 files were prepared from a local copy of your earlier Sukhna water-journey ESP. The camera positions, timing and names have been rebuilt for this film. No exported Earth imagery is bundled. Preserve Google and each imagery provider's changing attribution in all uses.

## Test E1 first
1. In Google Earth Studio use File > Import to load **E1_Lake_to_Forest.esp**. If presented with the project browser, use its local ESP import option. Check for 1080 × 1920, 30 fps, six seconds.
2. Check frames 0, 90 and 179. The lake should be recognisable on frame 0. Expect a move northeast into the forest, with the lake still in context. E2 must start from exactly the last E1 position. Save any end-camera adjustment into both projects. No globe, horizon or roll.
3. If E1 opens, render a short sample at the intended output size. Check sharpness, north-up orientation, shoreline, and Google and provider credits in the actual saved image. Keep them clear of caption and Reel UI zones. Pick an appropriate attribution position in the render settings where available. Correct placement at source.
4. If it fails, make a new 1080 × 1920, 30 fps, 6 s local test in your account. Key the Sukhna overhead view at frame 0, pull back at frame 179, select those camera properties, then File > Export or Export as ESP. Give the resulting file and the original camera CSV to Claude. Build from that copy or use the manual values now. A JSON parse cannot guarantee an Earth Studio import.

## Manual setup
**Camera_keyframes.csv** has exact endpoint values. Use the column “Manual UI frame 0-based” when the final valid frame is N−1. The project boundary N is exclusive and repeats a stationary hold. The CSV values are camera positions looking straight down with no camera target constraints. Coordinates are WGS84, heading north 0°, tilt off vertical 0°, roll 0°. Height is the absolute Earth camera altitude in metres. The approximate ground and above-ground figures are for orientation. Do not add ground elevation twice. Preserve the default field of view and visually adjust height to the imagery. If the project labels are in feet, switch to metres or multiply metres by 3.28084.

For a manual rebuild use smooth ease at both ends, a gradually changing rate of zoom, and identical positions across hold frames. The provided files densely sample a smooth move. Use the CSV to adjust large moves rather than fighting individual keys.

| Archive | Project | Frames inclusive | Check the image |
|---|---|---|---|
| E1.zip | E1_Lake_to_Forest | 0–179 | Lake to forest |
| E2.zip | E2_West_Pair | 0–149 | Near Majla Wala 3 and Julahe Wala 4 |
| E3.zip | E3_East_Pair | 0–179 | Near Kandalewla 2 and 1 |
| E4.zip | E4_Return | 0–239 | Show both areas, ease back toward Sukhna |

## Scout and render
Open **Sukhna_Scout_Only.kml** as a separate KML overlay in Earth Studio or Google Earth for reference. KML uses longitude first. CSV lists latitude first. The four study sites are rounded to 0.001°, so allow a mismatch of tens of metres or more. Never infer an exact crest position from a sampling point. Check the surrounding seasonal stream bed and banks. Avoid a super-tight shot if evidence is weak. Shots E2 and E3 concern separate groups. Do not imply the four sites drain into one another. Switch off all guide overlays before rendering.

Export each shot as its own JPEG or PNG sequence at full native size. Number frames continuously, preserve all attribution, and put only that sequence inside its ZIP. No tracking export is required. An extra still on the end can occur with inclusive out-points. Inspect it before dropping it. The combined Earth duration is 750 frames, 25 seconds. The separate locator preview videos are for timing only.

[Earth Studio rendering](https://earth.google.com/studio/docs/making-animations/rendering/) · [Attribution](https://earth.google.com/studio/docs/attribution/) · [Google Geo guidelines](https://about.google/brand-resource-center/products-and-services/geo-guidelines/)

# Shot manifest: Sukhna Lake, 190 baandh? (62 s, @aroundtricity)

All four shots: 1080 × 1920, 30 fps, straight down, north up, no roll, Earth Studio's default lens, and no text, pins or lines.
"In the Reel" gives frames of the 1,860-frame edit; the last number is not included.

| Order | File | Frames | In the Reel | Moves | Width shown | ZIP |
|---|---|---|---|---|---|---|
| 1 | `E1_Lake_to_Forest_v2.esp` | 180 (f0–179) | 2–8 s, 60–240 | f12–164 | 3,739 → 8,450 m | `E1.zip` |
| 2 | `E2_West_Pair_v2.esp` | 150 (f0–149) | 8–13 s, 240–390 | f0–124 | 8,450 → 1,851 m | `E2.zip` |
| 3 | `E3_East_Pair_v2.esp` | 180 (f0–179) | 40–46 s, 1,200–1,380 | f6–138 | 4,320 → 1,460 m | `E3.zip` |
| 4 | `E4_Return_v2.esp` | 240 (f0–239) | 54–62 s, 1,620–1,860 | f48–218 | 9,326 → 3,739 m | `E4.zip` |
| | **Total** | **750** | | | | |

## The four supplied files, checked

| Your checklist | Result |
|---|---|
| Model version, size, frame rate | 18, 1080 × 1920, 30 fps in all four |
| Duration = scene = playback end | 180 / 150 / 180 / 240 |
| Camera groups | complete, and nested as in your own Morni project that Earth Studio saved |
| Key times | one key on every frame, always rising; all values inside their ranges |
| North up, straight down, no roll | in every frame |
| Start and end views | equal to `Camera_keyframes.csv`; E1's end = E2's start; E4's end = E1's start |
| Height above the hills | more than 2 km in every frame, so the camera never goes into terrain |
| **Picture width with the default lens** | **Fault: 3.2 times too tight** |

## The one correction

The kit's heights show the planned pictures only with a lens of 35° across the picture. Its own preview confirms that. Earth Studio's default lens sees 20° from top to bottom, and the kit asks to keep it.

| View | Supplied files show | Planned, and now in `_v2` |
|---|---|---|
| E1 start, E4 end | 1,165 m: the 2 km long lake is cut off | 3,739 m: the whole shoreline |
| E2 end | 576 m: both points near the edge | 1,851 m |
| E3 end | 457 m | 1,460 m |

Only the height keys and the project names changed. Centres, timing, holds, heading and structure are the kit's. The ground heights were also set to what Earth Studio shows here (378 m at the lake, 405 m and 447 m at the two pairs).

## Where things are on the screen (planned pixels)

| View | Place | x | y |
|---|---|---|---|
| E1 f0–12, E4 f218–239 | Sukhna Lake | 223–861 | 768–1,145 |
| E1 f164–179, E2 f0 | Sukhna Lake | 140–423 | 1,014–1,181 |
| E2 f124–149 | study point Majla Wala 3 | 428 | 1,057 |
| E2 f124–149 | study point Julahe Wala 4 | 652 | 863 |
| E3 f138–179 | study point Kandalewla 2 | 505 | 919 |
| E3 f138–179 | study point Kandalewla 1 | 575 | 1,001 |
| E4 f0–48 | the four points | 647–902 | 790–957 |

The points are rounded to 0.001°, so each can be 50 to 70 m off. Clear of the headline (to y 440), the subtitles (y 1,500–1,640), the Google Earth logo (x 190–556, y 1,735–1,800) and the Reel buttons (from x 950).

## Tests

- All gates pass (`hard=0`), and all 8 faults planted on purpose were caught.
- Fastest movement near the picture's edge: 19 pixels a frame (comfort limit 40).

**Import:** `E1_Lake_to_Forest_v2.esp` opens fine in your Earth Studio (29 December 2026). The other three are built the same way.

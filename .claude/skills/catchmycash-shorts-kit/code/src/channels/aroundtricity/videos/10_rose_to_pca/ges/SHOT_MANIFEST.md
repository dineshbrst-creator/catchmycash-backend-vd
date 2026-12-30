# Shot manifest and change notes: Rose Garden se PCA Stadium tak (50 s, @aroundtricity)

All five: 1080 × 1920, 30 fps, straight down, north up, no roll, Earth Studio's default lens, no text, pins or lines. The last edit frame is included.

| Order | File | Frames | In the Reel (edit frames) | Moves | Width shown | ZIP |
|---|---|---|---|---|---|---|
| 1 | `E01_Rose_Garden_v2.esp` (**corrected copy**) | 150 (f0–149) | 6.5–11.5 s, 195–344 | f7–137 | 1,250 → 800 m | `E01_Rose_Garden.zip` |
| 2 | `E02_Sectors.esp` (yours, unchanged) | 150 (f0–149) | 16.5–21.5 s, 495–644 | f6–134 | 2,309 → 2,687 m | `E02_Sectors.zip` |
| 3 | `E03_PCA_Mohali.esp` (yours, unchanged) | 150 (f0–149) | 21.5–26.5 s, 645–794 | f4–131 | 1,480 → 555 m | `E03_PCA_Mohali.zip` |
| 4 | `E04_Beyond_Mohali.esp` (yours, unchanged) | 180 (f0–179) | 31.5–37.5 s, 945–1124 | f6–155 | 1.7 → 42.5 km | `E04_Beyond_Mohali.zip` |
| 5 | `E05_Ghaggar.esp` (yours, unchanged) | 120 (f0–119) | 37.5–41.5 s, 1125–1244 | f5–98 | 3,266 → 2,106 m | `E05_Ghaggar.zip` |
| | **Total** | **750** | | | | |

## The five supplied files, checked

| Your list | Result |
|---|---|
| Model version, size, frame rate | 18, 1080 × 1920, 30 fps in all five |
| Scenes, duration, playback range | one scene each; 150 / 150 / 150 / 180 / 120 in all three places |
| Motion tracks | one key on every frame, always rising, all values between 0 and 1 |
| Camera groups | nested as in your own Morni project that Earth Studio saved |
| Rotation | heading, tilt and roll 0 in every frame |
| Holds | first and last views stand perfectly still where the sheet says so |
| Lens | none in the files, so Earth Studio's default, as the kit assumes |
| **Altitude units** | **metres, but every camera opens 500 m higher than the sheet** (see below) |
| **E01 picture** | **The garden's west side leaves the picture from frame 54 on** |

## Finding 1: the 500 m (no change needed)

The heights were worked out for a scale that starts at −500 m, but the files say it starts at 0. Your earlier renders prove that Earth Studio follows the file.
In E02, E04 and E05 that changes the picture width by 0 to 6 %. In E03 it helps: the oval is 416 instead of 505 pixels wide, and the roads and the channel beside the stands stay in view. So these four stay exactly as you made them. The backup sheet here has the true heights.

## Finding 2: E01 (corrected copy)

| | Supplied | `_v2` |
|---|---|---|
| Middle of the picture | 30.74671, 76.78253 (108 m up the valley from the garden's middle) | 30.7466, 76.7840 → 30.74548, 76.78171 |
| Width | 910 → 571 m | 1,250 → 800 m |
| Rose Garden (636 m across) | west side cut off from frame 54 | whole in every frame |
| Sector 16 cricket ground | not in the picture | not in the picture |

Only the position and height values and the project's name changed. Timing, holds, easing, rotation and structure are yours, bit for bit. Your original file is unchanged.

## Where things are on the screen (planned pixels)

| View | Place | x | y |
|---|---|---|---|
| E01 f0 → f149 | Rose Garden, outline | 63–613 → 90–950 | 750–1,264 → 465–1,267 |
| E02 f0 → f80 | Sector 36 sampling point | 463 → 808 | 978 → 752 |
| E02 f95 → f149 | Sector 53 sampling point | 119 → 214 | 1,105 → 1,046 |
| E03 f60, the name lands | PCA Stadium | 424–656 | 1,095–1,324 |
| E03 f149 | PCA Stadium | 333–749 | 748–1,160 |
| E04 f179 | Rose Garden / Ghaggar | 712 / 334 | 363 / 1,607 |
| E05 f0 → f119 | Ghaggar sampling point | 520 → 519 | 1,135 → 1,060 |

Clear of the title card (to y 362), the captions (y 1,370–1,493), the Google logo and credits (y 1,735–1,800) and the Reel buttons (from x 950).

## Tests
- All gates pass (`hard=0`), and all 12 faults planted on purpose were caught.
- Fastest movement near the picture's edge: 8 to 18 pixels a frame. Only E04 is faster (48), on purpose: it is the "Zoom out karo!" moment.
- **Not tested: the import.** Only your Earth Studio can do that. The files have the same structure as the Leisure Valley and Sukhna projects that opened there.

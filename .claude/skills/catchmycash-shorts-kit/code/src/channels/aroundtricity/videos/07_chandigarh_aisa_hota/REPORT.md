# Render report: Chandigarh aisa hota?, v1 (25 December 2026)

## What was rendered
| File | What | Checked after export |
|---|---|---|
| `chandigarh_aisa_hota_v1.mp4` | Final with captions: your 58 s story + the 5 s follow card | 1,890 frames, 63.0 s, 124 MB, 0 glitch frames |
| `chandigarh_aisa_hota_v1_58s.mp4` | Your exact 1,740 frames, with captions, without the follow card | 1,740 frames, 58.0 s, 120 MB, 0 glitch frames |
| `chandigarh_aisa_hota_v1_clean.mp4` | 63 s without captions; titles, labels and map credits kept | 1,890 frames, 63.0 s, 124 MB, 0 glitch frames |
| `chandigarh_aisa_hota_v1_58s_clean.mp4` | 58 s without captions; titles, labels and map credits kept | 1,740 frames, 58.0 s, 121 MB, 0 glitch frames |

All: 1080 × 1920, 30 fps, H.264 High, yuv420p, BT.709, and AAC 48 kHz stereo.

## The Earth Studio renders you sent
| Shot | Frames expected | Frames found | |
|---|---|---|---|
| 01_Straight | 90 (91 with the last key) | 91 | used: 0–51 (from 43 on the 3D city opens in a ring) and frame 0 again for the loop |
| 02_Grid | 150 (151 with the last key) | 151 | used: 0–149, all 150 |

No gaps, no duplicates, no jump. Provider named by Earth Studio: Airbus. The Google Earth logo and "Airbus" stay readable on every map frame.

## Checks on the exported files
- **Cuts:** all at the planned frames, no other jump.
- **Loop:** the last frame against the first: 0.7 of 255 apart, so the reel repeats without a jump.
- **Google Earth logo:** on every map frame (356 in the 63 s files, 206 in the 58 s files), never covered, at most 1.2 of 255 different from your renders. The small "Airbus" stands beside it.
- **Sound:** −14.0 LUFS in all four files, highest peak −1.7 dBFS; the voice sits on its place to the millisecond at the start, the middle and the end.
- **Clean versions:** the same picture without the captions (outside the caption lines at most 1.0 of 255 different, 315 frames compared).
- **At phone size** the opening, the reveal, the A / B chart, the loop and the map credits were looked at one by one; all text is readable.
- **The reveal:** plan B is never seen whole before 22 s. The hand fan lies exactly on it at 22.0 s, lifts on "haath ke pankhe", and the whole plan is open at 23.5 s, while the voice says "jaisa tha!".
- **The edit's own checks:** 0 errors, 0 warnings (labels in every 3D frame, captions word for word, portrait exactly 39.4–42.4 s, credits).

## The 3D scenes
1,534 frames at 1080 × 1920, Cycles on CUDA, 96 samples, on your GPU server (RTX 4060 Ti): under 2 h 50 min in one job.
- **Every frame against its neighbours:** no flash, no pop, no damaged frame. The spots the test marked were looked at: petals flying past the lens, letters standing up, pins dropping.
- **One flaw found and fixed:** just before the reveal the hand fan dipped into the city model for 21 frames. Its two waves now lift instead; a new script measured the gap in every frame, and 49 frames were rendered again.
- **The six `.blend` files** (in the project ZIP) were opened again: nothing linked from outside except the font that lies beside them.

## Voice, music, sound
- **Voice:** no recording was in the kit, so the lines are read by Rudra, the voice of your earlier reels (ElevenLabs). One take, no word changed; only the pauses are placed on the pictures. The pictures come at most 9 frames before and 11 frames after their words.
- **Music:** the one you approved: a new cut of your own flower and city scores plus a small motif made in code (straight roads = even marimba notes, curves = a santoor line that bends). It stops at “Pehchaana?” and is almost silent at the two lamps.
- **Effects:** small and near, like a model on a table: 23 sounds made in code for this reel, the rest from your earlier reels. At the two lamps there is only their hum and one quiet switch: no crash, no hit.
- **Level:** −14 LUFS, one constant level from start to end. Every single word stands at least 8 dB above music and effects (half of the words 17 dB or more).

## What is real and what is an illustration
- **Real:** both Google Earth shots, unchanged under the lines; the 1964 portrait (still, never moved); both avenues and 55 sector outlines on the map (OpenStreetMap); in the 3D city of the hook the streets, parks and 1,350 building outlines.
- **Illustration, labelled on screen in every version** ("3D illustration", "Kalpana • 3D", "1950 • Illustration", "Dramatisation"): all 3D scenes. Heights, colours, trees, people and the small houses are invented.
- **The curves of 1950 are never drawn on the real map.** Plan B keeps your kit's outline (narrow top, wide curved base), it is not a round fan, and it is never seen whole before 22 s.
- The film does not say that the crash caused the straight roads, that the first plan was rejected or that it had no sectors.

## Changes from the brief
- **Opening place:** Matka Chowk instead of the scout point in Sector 17, which is 379 m from the nearest avenue.
- **Map 01 runs 1.5 s instead of 3 s**, then the same view opens as a 3D model and bends into curves. You asked for eye-catching 3D in the hook.
- **3D scenes instead of the kit's six AI pictures and its preview clip**, with the same subjects. The kit's cover stays the cover.
- **Two lamps and two empty stools** instead of one empty chair: two people, two sentences, two lights.
- **Follow card:** 5 s after the story, as in your last reels. The 58 s files are the brief's exact length.
- **No photo or data credits on the picture**, as in your last reels (only Google Earth and Airbus): the caption in `POST_CAPTION.md` must go into every post.

## Open points
- No placeholders and no missing frames.
- The Earth Studio imagery has no visible date, so the label only says "Chandigarh | Aaj".
- Not tested: playback inside the Instagram app. Please look at one private upload before you publish.

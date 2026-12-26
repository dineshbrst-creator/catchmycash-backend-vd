# Render report: Chandigarh ke gardens ka 8 km connection, v1 (26 December 2026)

## What was rendered
| File | What | Checked after export |
|---|---|---|
| `chandigarh_leisure_valley_v1.mp4` | Final with captions: your 58 s story + the 5 s follow card | 1,890 frames, 63.0 s, 178 MB, 0 glitch frames |
| `chandigarh_leisure_valley_v1_58s.mp4` | Your exact 1,740 frames, with captions, without the follow card | 1,740 frames, 58.0 s, 175 MB, 0 glitch frames |
| `chandigarh_leisure_valley_v1_clean.mp4` | 63 s without captions; titles, labels and map credits kept | 1,890 frames, 63.0 s, 179 MB, 0 glitch frames |
| `chandigarh_leisure_valley_v1_58s_clean.mp4` | 58 s without captions; titles, labels and map credits kept | 1,740 frames, 58.0 s, 176 MB, 0 glitch frames |

These four carry my music proposal. **The same four without music** have `_nomusic` at the end of the name: same picture, voice and effects.

All: 1080 × 1920, 30 fps, H.264 High, yuv420p, BT.709, and AAC 48 kHz stereo.

## The Earth Studio renders you sent
| Shot | Frames expected | Frames found | |
|---|---|---|---|
| 01_Rose | 90 (91 with the last key) | 91 | used: 0–89 |
| 02_Shanti | 90 (91 with the last key) | 91 | used: 0–89 |
| 03_Fragrance | 90 (91 with the last key) | 91 | used: 0–89 |
| 04_Valley | 210 (211 with the last key) | 211 | used: 0–209 |

1080 × 1920, numbered without a gap, no duplicates, no invented frame. The step from 03 to 04 is 0.51 of 255 apart: you see one single zoom-out. Provider named by Earth Studio: Airbus, in all four. The
Google Earth logo and "Airbus" stay readable on every map frame.

## Checks on the exported files
- **Cuts:** all at the planned frames, no other jump.
- **Loop:** in the last frames the lid begins to rise, and the first frame goes on from there. The step from the last to the first frame (8.0 of 255) lies between its neighbours (9.0 before, 5.9 after).
- **Google Earth logo:** on all 480 map frames, never covered, at most 1.4 of 255 different from your renders. The small "Airbus" stands beside it.
- **Sound:** −14.0 LUFS (−14.1 in the two 63 s files without music), highest peak −1.5 dBFS; the voice sits on its place to the millisecond at the start, the middle and the end.
- **Clean versions:** the same picture without the captions (outside the caption lines at most 0.9 of 255 different, 315 frames compared).
- **At phone size** (390 pixels wide) ten pictures from the opening to Sector 53 were looked at one by one, the smallest labels included; all text is readable. The whole exported film was looked through, one picture every half second.
- **The answer stays hidden in the hook:** "8 km" appears at 21 s, "Leisure Valley" at 22 s, "ghaati" at 30 s.
- **The edit's own checks:** 0 errors, 0 warnings (labels in every 3D frame, captions word for word, the six markers on their parks, credits).

## The 3D scenes
1,318 frames at 1080 × 1920, Cycles on CUDA, 48 samples, on your GPU server (RTX 4060 Ti): 2 h 24 min in five jobs, downloads included.
- **Why 48 samples and not 96:** the same twelve pictures were rendered with both. At three times the size no difference is visible, and it takes a third less time.
- **Every frame against its neighbours:** no flash, no damaged or missing frame. The spots the test marked were looked at: petals flying past the lens, the lid falling shut, the numbered coins dropping.
- **One flaw found and fixed before the render:** the coin "53" was there from one frame to the next; now it grows from a point in six frames.
- **The five `.blend` files** (in the project ZIP) were opened again: nothing linked from outside except the font that lies beside them.

## Voice, music, sound
- **Voice:** no recording was in the kit, so the lines are read by Rudra, the voice of your earlier reels (ElevenLabs). Your words are unchanged except the first 8 seconds, the new hook you asked for. The pictures come at most 6 frames before and 12 frames after their words.
- **Music:** **my proposal, still waiting for your yes or no.** A new cut of three of your channel's own scores at 90 beats a minute, so the cuts fall on the beat. It begins with the hint (5.3 s); before that you hear only the lid.
- **Effects:** 32 sounds made in code for this reel, the rest from your earlier reels. Flowing water is heard twice: under the monsoon painting, and softly where the blue line of the N-Choe starts in Sector 3; the label beside it says "mausami dhaara" (seasonal stream).
- **Level:** −14 LUFS, one constant level from start to end. Every single word stands at least 8.8 dB above music and effects (half of the words 18.7 dB or more); without music at least 9.3 dB.

## What is real and what is an illustration
- **Real:** the four Google Earth shots, unchanged under the lines; the portrait of 1964 (still, never moved); the bougainvillea photo (a flower photo from Wikimedia Commons, not a picture of that garden); on the maps the outlines of the parks (OpenStreetMap).
- **Illustration, labelled on screen in every version** ("3D illustration", "Kalpana / Monsoon", "Illustration / Cross section"): all 3D scenes and the two paintings of your kit. The course of the valley, the parks and the streets of the 3D land follow the open map and terrain data; heights, trees and most houses are invented.
- **The valley is drawn deeper than it is.** "Gehraai badha kar dikhayi" stands on the picture when the valley is shown.
- The film does not call the 8 km a footpath, a canal or a river that always flows. The green strip on the map is a schematic, and the post caption says so.
- **The two starts stay apart:** the green belt from Rajendra Park (Sector 1), the N-Choe near Bougainvillea Garden (Sector 3).

## Changes from the brief
- **A new hook (0–8 s)**, your wish of 26 December: the 3D city opens like a lid, "Ruko!", a hint. It replaces the kit's first five pictures. The rose photo, the three opening paintings and the Leisure Valley photo of March 2026 are no longer in the reel, and their two photographers are no longer in the credits.
- **Your aerial frames instead of `Guide.png`:** the six markers and the green strip are placed with Earth Studio's own camera data, at most 9.4 pixels from the plan.
- **The erosion is a 3D scene of its own** instead of `05_Model_Detail.png`, which shows modern houses while the voice says "mitti kat-ti gayi". The cut comes 24 frames earlier, on that word.
- **The two starts are shown on the 3D land** instead of the flat drawings `Corridor.png` and `Two_Starts.png`.
- **The monsoon painting is mirrored**, so that its bend matches the 3D valley after it.
- **The loop** goes back to the hook's opening picture (the kit's rose is no longer the first picture).
- **Follow card:** 5 s after the story, as in your last reels. The 58 s files are the brief's exact length.
- **No photo or data credits on the picture**, as in your last reels (only Google Earth and Airbus): the caption in `POST_CAPTION.md` must go into every post.

## Your checklist before you post
1. **Music:** choose the version with or without.
2. **Caption:** `POST_CAPTION.md` must go into every post, because the credits are only there.
3. **Cover:** upload `06_Cover` as the Reel's cover; it is not in the video.
4. **One private upload first:** playback inside the Instagram app is not tested.
5. No placeholders and no missing frames. The Earth Studio imagery shows no date, so the labels name only the place.

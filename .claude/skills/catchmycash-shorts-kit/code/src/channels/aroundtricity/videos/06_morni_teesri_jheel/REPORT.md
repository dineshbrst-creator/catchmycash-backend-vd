# Render report: Morni Hills ki teesri jheel, v1 (2026-12-23)

## What was rendered
| File | What | Checked after export |
|---|---|---|
| `morni_teesri_jheel_v1.mp4` | Final, with captions: your 56 s story + the 5 s follow card | 1,830 frames, 61.0 s, 107 MB, 0 glitch frames |
| `morni_teesri_jheel_v1_clean.mp4` | The same without captions; titles, labels, tags and "Google Earth Airbus" kept | 1,830 frames, 61.0 s, 107 MB, 0 glitch frames |
| `morni_teesri_jheel_v1_56s.mp4` | Your exact 1,680 frames, with captions, without the follow card | 1,680 frames, 56.0 s, 104 MB, 0 glitch frames |

All: 1080 × 1920, 30 fps, H.264 High, yuv420p, BT.709, and AAC 48 kHz stereo.

## The Earth Studio renders you sent
| Shot | Frames expected | Frames found | |
|---|---|---|---|
| 01_Tikkar_push | 180 | 180 | used, frames 0–179 |
| 02_Find_the_third | 150 | 150 | used, 300–449 |
| 03_Sherla_reveal | 150 | 150 | used, 450–599 |
| 04_Three_lakes | 150 | 150 | used, 1530–1679 |
| 03 and 04, 500 m spares | 150 each | 150 each | not used: 300 m is sharp enough |

No gaps, no duplicates. The joins 02 → 03 and 04 → 01 are pixel-equal (difference 0.00). Every part of your `Timeline.csv` starts on its
frame, with two small differences: the camera starts its push into the mud at 35.1 s as planned and arrives at 35.7 s, and the core close-up starts 5 frames early, with the voice.

## Checks on the exported files
- **Cuts:** all at the planned frames; nothing jumps inside a shot. The change of photo at 8.6 s and of the last caption at 59.0 s are planned.
- **Loop:** the story's last frame and the video's last frame look like the first (0.5 and 0.7 of 255), so it repeats without a jump.
- **Google Earth logo:** on all 636 map frames, unchanged (at most 1.2 of 255) and never covered; the small "Airbus" stands beside it.
- **Sherla's name:** its first letter appears at 18.5 s, not a frame earlier; before that it is in no caption and not in the voice, and the cover does not name it. The last six frames of the story carry no text.
- **Sound (all three files):** −14.0 LUFS, highest peak −1.5 dBFS; the voice sits on its place to the millisecond at the start, the middle and the end.
- **Captions:** 24, at most two lines, clear of the bottom and the right-hand buttons, each on screen while it is spoken. The clean version is the same picture (0.2 of 255) without them.
- **Against the draft you approved:** the same timing in every shot; only the 3D scenes changed, from draft size to full size.
- **Text on screen** was read at full size, word by word. The edit's own checks: 0 errors, 0 warnings.

## The 3D scenes
807 frames at 1080 × 1920, Cycles on CUDA, 96 samples, on your GPU server (RTX 4060 Ti): 2 h 35 min in one job.
- **Every frame against its neighbours:** each one was compared with the average of the frame before and after it, as a whole and in 120-pixel cells. No flash, no pop, no sudden switch. The spots the test marked were looked at: falling
  drops, the digger's arm, the water line moving through the picture.
- **`sherla.blend`** (in the project ZIP, 104 MB) was opened again on the server: five scenes, five cameras, nothing linked from outside, output paths relative to the file.

## Voice, music, sound
- **Voice:** no recording was in the kit, so the lines are read by Rudra, the voice of your earlier reels (made with ElevenLabs). One take, no word changed. Every line sits within 0.36 s of your sheet; the shift makes room for the pause
  before "Sherla Taal" (0.48 s) and after "Sirf ek metre lamba!" (0.44 s).
- **Music:** a new cut of your own Morni and water-journey scores, plus santoor notes made in code. It steps back by 12 dB under the voice.
- **Effects:** 100 cues. Rain, digger, mud, corer and water drops are made in code.
- **Level:** one constant level from start to end (the draft's opening line was 1.3 dB quieter).

## What is real and what is an illustration
- **Real:** the Google Earth shots, unchanged under the graphics; the three photos (Tikkar Taal area, labelled); the 10 m height lines and the lake outlines (map data).
- **Illustration, labelled on screen:** the painting of Sherla, the 2023 picture ("Reconstruction"), the sediment core picture and all 3D scenes. The hut, hills, machine, layers and water depth are invented.
- **The timeline "Aaj – ~600 saal pehle"** is a plain line, not data. The layers do not stand for years.

## Changes from the brief
- **Follow card:** 5 s after the story, as you asked. The 56 s file is the brief's exact length.
- **Title moment:** the letters of SHERLA TAAL start at 18.5 s; the voice says the name at 19.2 s, after the pause you wanted.
- **Three small labels at the end** ("Chhota Tikkar", "Bada Tikkar", "Sherla") stand at the lakes' real places on the map.
- **No photo credits on the picture**, as in your last reel: every post needs one of the two captions in `POST_CAPTION.md`.

## Open points
- There was no licensed photo of Sherla itself, so the painting stands in, marked "Illustration".
- The cover says "PART 2", while the reel itself does not mention an earlier post, as you asked.
- The date of Google's picture of Sherla is not visible in the frames, so the video does not name one.

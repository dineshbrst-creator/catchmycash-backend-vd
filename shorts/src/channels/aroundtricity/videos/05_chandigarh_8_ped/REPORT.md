# Render report: Chandigarh ke 8 ped, v3 (2026-12-23)

## What was rendered
| File | What | Checked after export |
|---|---|---|
| `chandigarh_ke_8_ped_v3.mp4` | Final, with captions | 2,700 frames, 90.000 s, 141.3 MB |
| `chandigarh_ke_8_ped_v3_clean.mp4` | The same without captions; signs, fact plates and "Google Earth Airbus" kept | 2,700 frames, 90.000 s, 141.9 MB |

Both: 1080 × 1920, 30 fps, H.264 High, yuv420p, BT.709, and AAC 48 kHz stereo.

## Checks on the exported files
- **Frames:** 2,700 decoded in each file, 0 glitch frames, no black frames, no cut that is not in the edit
- **Sound:** −14.0 LUFS, −1.4 dBFS true peak; the voice is offset by 0.0 ms at 2, 40 and 82 s; the quiet beat before the pond answer is kept (−45 dB)
- **Google Earth logo:** compared with Earth Studio's own frame on all 845 map frames: the letters differ 1.7 on average, at most 2.4 of 255 (compression only). "Airbus" stands beside it on each of them
- **Loop:** the last frame matches the first photo, 0.45 of 255
- **Arjun:** the count runs 1 to 5, one number at each ridge
- **Aam:** the 62-foot line is level and spans the crown
- **Peepal:** all three trees stay in place while the pond rises
- **Gates:** hard 0, warnings 0

## The 3D scenes
1,286 frames at 1080 × 1920, Cycles on CUDA, 96 samples, on the owner's GPU server (RTX 4060 Ti): 3 h 26 min of render time in three jobs.
`trees.blend` (in the project ZIP) was opened again on the server: eight named tree collections, eight cameras, the font packed, no file linked from outside.
Two switches in the pond scene that happened in a single frame (the park's path, the water) were turned into short fades (`blender/soften.py`, 13 frames).

## What is real and what is an illustration
- **Real:** the Earth Studio shots, unchanged under the graphics; the photographs (the species, not these streets).
- **Illustration, labelled on screen:** all 3D scenes. The huts, the pond's shape and its place are invented.
- **Voice and sound effects** were made with ElevenLabs. The music is the kit's own score.

## Changes from the brief
- 90 s instead of 86 s: the follow line and card the owner asked for (v3).
- No photo credits on the picture (the owner's wish): **every post needs one of the two captions in `POST_CAPTION.md`**.

## Known limits
- No recording by the owner and no local photographs were supplied. The README says how to put in an own voice.
- The two articles behind the sector colours, and The Tribune's Arjun count, were read as search extracts. Open them once before posting.
- The heritage guide is from December 2021. Whether each tree still stands is not known.
- The three stems add up to the mix except for its peak limiter.

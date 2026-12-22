# Render report: Chandigarh ka flower colour code, v1 (2026-12-22)

## What was rendered
| File | What | Checked after export |
|---|---|---|
| `chandigarh_flower_colour_code_v1.mp4` | Final, with captions and credits | 1,350 frames, 45.000 s, 98.8 MB |
| `chandigarh_flower_colour_code_v1_clean.mp4` | The same without captions; photo bylines, labels and Google Earth credits kept | 1,350 frames, 45.000 s, 99.6 MB |

Both: 1080 × 1920, 30 fps, H.264 High, yuv420p, BT.709, and AAC 48 kHz stereo.

## Checks on the exported files
- **Frames:** 1,350 decoded in each file, 30 fps, no gaps
- **Glitches:** 0 in both
- **Cuts:** at frames 172, 272, 390, 510, 594–596 (photo folds into the model), 900, 1110, 1170 and 1342, as planned
- **Sound:** 45.0 s, −13.9 LUFS, −1.5 dBFS true peak; the voice in the export is offset by 0.0 ms against the voice track
- **Google Earth attribution:** the Google Earth logo compared with the original frame on all 602 Earth frames of each file: mean difference 3.7, worst 5.1 of 255 (compression only); the Airbus credit stays on every Earth shot, with OpenStreetMap where map lines are drawn
- **Loop:** the last photo matches the first in framing (difference 1.5 of 255 where no graphics sit)
- **Captions:** 18 lines, at most two rows, clear of the credits (gates: hard 0, warnings 0). Speech-to-text on the mix heard every word correctly.
- **Road tracking:** planned against real Earth Studio camera at most 4.3 px.

## What is real and what is an illustration
- **Real:** the four Earth Studio shots, unchanged under the graphics; three botanical photographs (species examples, not Chandigarh).
- **Illustration, labelled on screen:** the two market streets (722 Blender frames, original geometry).
- **Voice, music and sound effects** were generated with ElevenLabs for this video. No recording of the owner was supplied.

## Known limits
- The model was rendered on the processor with 8 samples and a denoiser, because the owner's GPU server could not be reached from here.
  `street.blend` is supplied for a render with more samples.
- Shot 01 frames the whole of Sector 16 and draws nothing on its market street: the street was not yet confirmed when the reel was edited.
- The Tribune articles behind the history were read only as search extracts. Open them once before posting.
- The "Kerala" and "Florida" origin of the photos is known from their file pages, so none may be captioned as a Chandigarh street.

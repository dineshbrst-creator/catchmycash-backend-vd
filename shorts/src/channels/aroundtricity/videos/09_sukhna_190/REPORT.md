# Render report: Sukhna Lake, 190 baandh?, v3 (30 December 2026)

## New in v3: the voice no longer breaks
You heard it right: in "Mitti ka kuch hissa yahin baith jaata … hai" the word "hai" came 1.3 s too late. The recording was fine; I had cut it one word too early when placing it on the picture. Now the sentence runs through, and the pause comes after "hai", where the speaker breathes.

- **Changed:** the sound between 34 and 39 s. Nothing else: the picture is v2's, bit for bit.
- **Made:** `sukhna_190_v3_clean.mp4` (67 s, without captions, with the music proposal), as you asked. Loudness −14.0 LUFS, peak −1.5 dBFS; a speech recogniser hears the sentence without a gap.
- **Not made yet:** v3 of the files with captions, of the 62 s files and of those without music. Their v2 still has the break: please do not post them.
- **Subtitles:** the times of two captions moved; `captions.srt` of the project (sent on request as `sukhna_190_v3.srt`) is right for v3, `sukhna_190_v2.srt` is not.
- The rest of this report is v2's and still holds.

## New in v2: a clearer opening
You asked for a clearer starting hook. The first 4.7 seconds are a new 3D scene, with the same words, timing and sounds:

| | v1 | v2 |
|---|---|---|
| Which lake is it? | only the caption said it | **SUKHNA** floats on the water in big 3D letters |
| What is the danger? | a brown wall rose behind the trees; it looked like rock | a flood of mud with foam and tree trunks runs down the valley and turns the water brown |
| What does 190 do? | it dropped in, and the mud was gone a quarter of a second later | it lands like a dam: **brown stays behind it, blue comes back in front** |
| "…baandh?" | the letters BAANDH? came up out of empty water | the letters SUKHNA turn over to **BAANDH?** on that word |

- **Changed:** the first 4.7 s and the last second before the loop, where the opening scene already begins (from 66.1 s in the 67 s version, from 61.3 s in the 62 s version).
- **Unchanged:** everything else: voice, captions, timing, sound, maps, lake, dams, follow card.
- **v1 is kept**, every file.

## What was rendered
| File | What | Checked after export |
|---|---|---|
| `sukhna_190_v2.mp4` | Final with captions: your 62 s story + the 5 s follow card | 2,010 frames, 67.0 s, 168 MB, 0 glitch frames |
| `sukhna_190_v2_62s.mp4` | Your exact 1,860 frames, with captions, without the follow card | 1,860 frames, 62.0 s, 165 MB, 0 glitch frames |
| `sukhna_190_v2_clean.mp4` | 67 s without captions; titles, labels and map credits kept | 2,010 frames, 67.0 s, 170 MB, 0 glitch frames |
| `sukhna_190_v2_62s_clean.mp4` | 62 s without captions; titles, labels and map credits kept | 1,860 frames, 62.0 s, 167 MB, 0 glitch frames |

These four carry my music proposal. **The same four without music** have `_nomusic` at the end of the name: same picture, voice and effects.

All: 1080 × 1920, 30 fps, H.264 High, yuv420p, BT.709, and AAC 48 kHz stereo.

## The Earth Studio renders you sent
| Shot | Frames expected | Frames found | |
|---|---|---|---|
| E1_Lake_to_Forest_v2 | 180 (181 with the last key) | 181 | used: 142–239 of the reel |
| E2_West_Pair_v2 | 150 (151) | 151 | used: 240–389 |
| E3_East_Pair_v2 | 180 (181) | 181 | used: 1,338–1,379 |
| E4_Return_v2 | 240 (241) | 241 | used: 1,620–1,841 |

1080 × 1920, numbered without a gap, no duplicates, no invented frame. The Google Earth logo and "Airbus" stay readable on every map frame. Every icon and line is placed with Earth Studio's own camera data, at most 1.5 pixels from the plan.

## Checks on the exported files
- **Only the opening changed:** every frame of v2 was compared with v1. Between 5.0 s and the last second the pictures differ at most 0.9 of 255 (compression), and the sound is identical, bit for bit, in all eight files.
- **Cuts:** all at the planned frames, no other jump, no missing shot.
- **Google Earth logo:** on all 497 map frames (491 in the 62 s files), never covered, at most 1.3 of 255 different from your renders. The small "Airbus" stands beside it.
- **Sound:** −14.0 LUFS in all eight files, highest peak −1.5 dBFS (−1.7 without music); the voice sits on its place to the millisecond at the start, the middle and the end.
- **Words:** the recording is v1's. A speech recogniser understood every word of the story; in the follow line it once heard something else for "Tricity" ("dry city"). Please listen to that word yourself.
- **Captions:** 24, word for word the spoken lines, none cut off. In the opening no caption covers the big letters.
- **Clean versions:** the same picture without the captions (outside the caption lines at most 0.9 of 255 different, 645 frames compared).
- **Without music:** exactly the same picture, bit for bit.
- **Loop:** smoother than in v1. Over the lake the step from the last to the first frame (6.3 of 255) is as small as the steps beside it (6.3 before, 5.9 after; v1: 10.6). Only the title and the first caption appear.
- **Looked at:** the opening in every fourth frame, ten of its moments at phone size, two at full size, and the whole film as a contact sheet.
- **The edit's own checks:** 0 errors, 0 warnings (labels in every 3D frame, captions, 16 pins on 13 dams, credits).

## The 3D scenes
169 new frames for the opening at 1080 × 1920, Cycles on CUDA, 48 samples, on your GPU server, started after your yes and with nothing else running: 21 minutes. The other 1,257 frames are v1's.
- **Every new frame was read and compared with its neighbours:** none missing, none damaged, none twice. The test marked three frames just before the loop: there the camera swings from the top view into the valley and the sky comes in, as planned.
- **The scene file** (`hook3.blend`) is in the project ZIP, beside v1's (`hook2.blend`).
- The numbers in the scenes are yours: 8,710 → 2,970 acre-feet, 34 % left in 1988.

## Voice, music, sound
- **Voice:** no recording was in the kit, so the lines are read by Rudra, the voice of your earlier reels (ElevenLabs). Your words are unchanged. Your voice can replace it: the package says how.
- **Music:** cut from your channel's own earlier music. You approved it on 30 December 2026.
- **Level:** −14 LUFS, one constant level from start to end. The voice stands at least 8.3 dB above music and effects at every word (half of the words: more than 18.5 dB).

## What is real and what is an illustration
- **Real:** the four Google Earth shots; the two lake photos (2012 and 2016, still, never moved); the lake's outline (OpenStreetMap); the 13 dam walls under the pins, seen in your own frames and checked with public height data, four of them with published names.
- **Computed:** the catchment line behind the lake, from public height data: 43.1 sq km (published: 42.07). It is a picture of the area, not a legal border.
- **A count, not places:** the 190 marks in the 3D view. No list with the places of all 190 was found, so the picture says "190 nishaan = ginti, jagah andaaze se".
- **Illustration, labelled on screen in every version:** the opening (the two ridges, the flood and the wall are not there; silt comes with every monsoon, not as one flood), the cut-open lake, the small dam, and your two AI pictures (rain, deer).
- **190** = silt retention dams, the reported total. **200 se zyada** = check dams, a separate number. 34 % is the storage capacity of 1988 against 1958, not today's water.

## Changes from the brief
- **A 3D opening instead of the sunrise photo:** a flood of mud on its way to Sukhna, stopped by the number 190. Map E1 is cut in at 142 instead of 60.
- **The lake and the small dam are new 3D scenes** with your numbers and labels, instead of the two supplied films.
- **Half of map E3 is a 3D view of the same land** (1,200–1,338): it shows the area with about 190 dams from Sukhna's true place, your wish of 29 December.
- **Pins on 13 real dams** (E2, E3, E4), your wish of 29 December.
- **Corrected copies of the four camera projects** (`_v2`): the supplied heights would have shown much more land than your sheet.
- **Follow card:** 5 s after the story, as in your last reels. The 62 s files are the brief's exact length.
- **No photo or data credits on the picture**, as in your last reels (only Google Earth and Airbus): the caption in `POST_CAPTION.md` must go into every post.

## Your checklist before you post
1. **Music:** approved; it is in `sukhna_190_v3_clean.mp4`.
2. **Caption:** `POST_CAPTION.md` must go into every post, because the photo and data credits are only there.
3. **Cover:** upload `sukhna_190_v2_cover_1080x1920.jpg` as the Reel's cover (the same as v1's); it is not in the video.
4. **One private upload first:** playback inside the Instagram app is not tested.
5. No placeholders and no missing frames. Nothing was published.

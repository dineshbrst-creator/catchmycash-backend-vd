# Render report: Sukhna Lake, 190 baandh?, v1 (29 December 2026)

## Changed since draft v3, as you wrote
- **The 3D lake is 35 % less deep.** Sukhna is also seen at the end of the small-dam scene, so it is shallower there too: the same lake, the same depth. The mud levels are unchanged (34 % / 66 %), and "Scale badla hai" stays on the picture.
- Four small faults fixed on the way: the mud on the lake floor appeared in one single frame, now it grows from small spots (the watch copy still shows the old version at 19.5 s); a dark shadow on the lake bed looked like a big fish; a thin gold line stuck out of the ground; the last map jumped in hard in draft v3, now it fades in as planned.
- Voice, words, timing, sound and maps did not change.

## What was rendered
| File | What | Checked after export |
|---|---|---|
| `sukhna_190_v1.mp4` | Final with captions: your 62 s story + the 5 s follow card | 2,010 frames, 67.0 s, 165 MB, 0 glitch frames |
| `sukhna_190_v1_62s.mp4` | Your exact 1,860 frames, with captions, without the follow card | 1,860 frames, 62.0 s, 162 MB, 0 glitch frames |
| `sukhna_190_v1_clean.mp4` | 67 s without captions; titles, labels and map credits kept | 2,010 frames, 67.0 s, 167 MB, 0 glitch frames |
| `sukhna_190_v1_62s_clean.mp4` | 62 s without captions; titles, labels and map credits kept | 1,860 frames, 62.0 s, 164 MB, 0 glitch frames |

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
- **Cuts:** all at the planned frames, no other jump, no missing shot.
- **Google Earth logo:** on all 497 map frames (491 in the 62 s files), never covered, at most 1.7 of 255 different from your renders. The small "Airbus" stands beside it.
- **Sound:** −14.0 LUFS in all eight files, highest peak −1.5 dBFS (−1.7 without music); the voice sits on its place to the millisecond at the start, the middle and the end.
- **Words:** a speech recogniser listened to both final mixes and understood every word of the story. In the follow line it heard "Tri-city" once and once something else ("dry city"): the recording is the same in both, please listen to that word yourself.
- **Captions:** 24, word for word the spoken lines, none cut off.
- **Clean versions:** the same picture without the captions (outside the caption lines at most 0.9 of 255 different, 645 frames compared).
- **Without music:** exactly the same picture, bit for bit.
- **Loop of the 62 s version:** in the last frames the mud wave is already rising, and the first frame goes on from there; only the title and the first caption appear. The sound runs through without a gap or a click.
- **Looked at:** the whole film as contact sheets and ten moments at phone size: all text is readable, every label stands at its object.
- **The edit's own checks:** 0 errors, 0 warnings (labels in every 3D frame, captions, 16 pins on 13 dams, credits).

## The 3D scenes
1,426 frames at 1080 × 1920, Cycles on CUDA, 48 samples, on your GPU server, started after your yes and with nothing else running. 48 samples were chosen by a test: twice as many change the picture by 1 to 2 of 255.
- **Every frame was read and compared with its neighbours:** none missing, none damaged, none twice.
- **One fault found that way:** the mud covered half of the lake floor in one single frame (at 19.5 s; drafts had it too). The scene was corrected and 14 frames were rendered again.
- The numbers in the scenes are yours: 8,710 → 2,970 acre-feet, 34 % left in 1988.

## Voice, music, sound
- **Voice:** no recording was in the kit, so the lines are read by Rudra, the voice of your earlier reels (ElevenLabs). Your words are unchanged. Your voice can replace it: the package says how.
- **Music:** a proposal cut from your channel's own earlier music. Please say yes or no.
- **Level:** −14 LUFS, one constant level from start to end. The voice stands at least 8.3 dB above music and effects at every word (half of the words: more than 18.5 dB).

## What is real and what is an illustration
- **Real:** the four Google Earth shots; the two lake photos (2012 and 2016, still, never moved); the lake's outline (OpenStreetMap); the 13 dam walls under the pins, seen in your own frames and checked with public height data, four of them with published names.
- **Computed:** the catchment line behind the lake, from public height data: 43.1 sq km (published: 42.07). It is a picture of the area, not a legal border.
- **A count, not places:** the 190 marks in the 3D view. No list with the places of all 190 was found, so the picture says "190 nishaan = ginti, jagah andaaze se".
- **Illustration, labelled on screen in every version:** the opening (silt comes with every monsoon, not as one wave), the cut-open lake, the small dam, and your two AI pictures (rain, deer).
- **190** = silt retention dams, the reported total. **200 se zyada** = check dams, a separate number. 34 % is the storage capacity of 1988 against 1958, not today's water.

## Changes from the brief
- **A 3D opening instead of the sunrise photo:** a wave of mud, stopped by the number 190. Map E1 is cut in at 142 instead of 60.
- **The lake and the small dam are new 3D scenes** with your numbers and labels, instead of the two supplied films.
- **Half of map E3 is a 3D view of the same land** (1,200–1,338): it shows the area with about 190 dams from Sukhna's true place, your wish of 29 December.
- **Pins on 13 real dams** (E2, E3, E4), your wish of 29 December.
- **Corrected copies of the four camera projects** (`_v2`): the supplied heights would have shown much more land than your sheet.
- **Follow card:** 5 s after the story, as in your last reels. The 62 s files are the brief's exact length.
- **No photo or data credits on the picture**, as in your last reels (only Google Earth and Airbus): the caption in `POST_CAPTION.md` must go into every post.

## Your checklist before you post
1. **Music:** choose the version with or without.
2. **Caption:** `POST_CAPTION.md` must go into every post, because the photo and data credits are only there.
3. **Cover:** upload `sukhna_190_v1_cover_1080x1920.jpg` as the Reel's cover; it is not in the video.
4. **One private upload first:** playback inside the Instagram app is not tested.
5. No placeholders and no missing frames. Nothing was published.

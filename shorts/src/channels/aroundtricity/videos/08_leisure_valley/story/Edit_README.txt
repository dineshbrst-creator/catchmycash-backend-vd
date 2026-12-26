LOCAL ASSEMBLY   /   OPTIONAL
The primary workflow uses the two Claude prompts. This utility builds the same review locally or assembles all four Google Earth image ZIPs. Extract the whole kit. Open a terminal in the directory containing 00_START_HERE.txt. Use Python 3.10+ and an FFmpeg build with libass and libx264. Add --ffmpeg "C:\path\to\ffmpeg.exe" when it is not on PATH.

Rebuild the diagram preview at 540 × 960

python Edit/Assemble.py --out My_Preview.mp4

Build a full-HD review with real imagery

python Edit/Assemble.py --maps Renders --overlay Aligned.png --out Review.mp4

Use a final 58-second recording or an approved mix

python Edit/Assemble.py --maps Renders --overlay Aligned.png --voice Voice.wav --out Review_VO.mp4

Renders must contain 01_Rose.zip, 02_Shanti.zip, 03_Fragrance.zip and 04_Valley.zip. Each ZIP must have one consecutive numbered image sequence, 1080 × 1920 at 30 fps. Check the dimensions and credit placement yourself. Counts are 90, 90, 90, 210. The script reads images only, looks for the final number in each filename, and validates sequencing. It creates temporary files beside the output and refuses to overwrite an existing MP4.

The overlay is optional. Place Aligned.png from Graphics/Align_Overlay.html in the main kit folder. The PNG must be transparent and 1080 × 1920. The overlay begins on frame 90 of the final Earth shot. Do not use raw Guide.png until you have checked it against the actual frame. Without an overlay, the wide shot remains unmarked. If the camera drifts during the hold, adjust the camera or track an overlay manually.

Titles.ass is the on-screen copy for the Earth edit. Preview.ass is for the icon-based sample. Both use Arial Bold or a local equivalent. The SRT contains only spoken captions. Adjust caption timings to the recording before posting. The utility burns in text, starts supplied sound at zero and cuts the output at 58 seconds. Without an audio input the result is silent. Review every Earth credit and illustration label. Keep the full original frame when placing maps.

Edit points
First garden 240, second 330, third 420, final aerial 510, locked highlight 600, model 720, illustrated monsoon 960, portrait 1140, city rebuild 1200, sector comparison 1320, loop frame 1728. All numbers start at zero.

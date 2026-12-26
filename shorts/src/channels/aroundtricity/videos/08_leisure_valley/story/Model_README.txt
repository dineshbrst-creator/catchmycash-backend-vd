THE VALLEY UNDER THE CITY
The animation uses an original low-poly miniature built from three-dimensional geometry. Its purpose is to explain how the modern city fits around a valley. Road positions, heights, channel width, colour, tree distribution and scale are illustrative. The water is a visual cue for a seasonal flow. The blue channel is not a claim about current water quality or permanent flow.

FAST CUT
Use City_to_Valley_8s.mp4 from 24 to 32 seconds. It is a clean 240-frame motion insert at 30 fps, 1080 × 1920, with no captions or audio. Add “3D illustration”. From 40 to 44 seconds use its first 120 frames in reverse, starting on source frame 119. City.png and Valley.png are stills from the two ends of the shot.

BLENDER OPTION
Open a fresh Blender desktop project. Keep the extracted GLB beside Setup_Blender.py. Go to Scripting, open the helper in the Text Editor, inspect the code, then Run Script. It creates a scene, imports the animated mesh, and sets a vertical camera and sun. Save As a new project in your own output folder before rendering. Set an unused output path. The script's default is //reel_render/CHD_.

Alternatively, set the scene to 30 fps BEFORE importing the GLB with Blender's glTF importer. Set the range to 0–239. The GLB contains animated model geometry. The camera and light are supplied by the helper. If your importer starts at 1, offset the keys left by one frame or render 1–240.

Inspect these frames in camera view
0      Modern roads, buildings and gardens
65     Urban blocks receding from the near edge
120    Houses cleared, revealing the valley
239    Lower camera, exposed earth section

Keep Terrain, Canopy and Desk in place. Houses, Roads, Cross and Pathways animate independently. The sinking action is a visual rewind. Keep a still landscape and avoid a disaster effect.

The supplied motion clip is a direct software render of the geometry. The GLB structure and Python syntax were checked. The Blender helper has not been run inside Blender, so lighting and import settings may need adjustment.

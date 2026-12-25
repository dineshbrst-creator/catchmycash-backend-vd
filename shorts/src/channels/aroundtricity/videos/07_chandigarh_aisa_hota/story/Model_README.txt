THE 3D REVEAL   /   EDIT 00:16–00:22
For an immediate cut, use Grid_to_Fan_6s.mp4 at 100% speed. It has 180 silent frames, 1080 × 1920, 30 fps. Keep “3D illustration” visible in the edit. The stills A_Grid.png and B_Fan.png match its two endpoint compositions. Compare and Vote are supplied as both editable SVG and ready-to-use PNG. Keep their letter assignments consistent.

For a custom Blender render
1. Extract the whole ZIP first. Keep the .glb and Setup_Blender.py together. Start in a new Blender file.
2. In Scripting, open Setup_Blender.py in the Text Editor, inspect it, then Run Script. It creates a new scene and imports the binary glTF. It sets a vertical orthographic camera, a sun light and 30 fps. Save As a new .blend in a writable project folder. The default frame output is //reel_render/CHD_.
3. Play frames 0 to 179. Inspect 0, 44, 89 and 179 in camera view before rendering. Expect a bare tabletop for a few frames between models. Keep the 3D camera uncropped and do not rotate a geographic north arrow onto these graphics.
4. To use the raw model alone, set 30 fps BEFORE glTF import. Use Blender's glTF 2.0 import and select Chandigarh_Study.glb. Set the playback range to 0–179. If your importer places the first key on frame 1, use 1–180 or shift all keys one frame left. The GLB holds the mesh animation. The Python helper adds the camera and light.
5. The first 20 moving groups start with A_ and the next 20 with B_. Groups are named by row and layer. Land, Streets, Homes and Trees rise separately. The Desk hides the idle layout, so keep it visible. To isolate the two stages as separate still scenes use frames 0 and 179. Edit the Gold, Road and Roof materials to change accents.

The delivered clip is a direct software render of the same original geometry. Blender lighting and tone mapping will vary. The scene helper was syntax-checked. A Blender session was unavailable for an import or render test.

Interpretation
The model teaches layout shapes. It uses the same number of demonstration cells in both layouts to keep the comparison simple. The cells, road widths, orientation, heights, building designs, placement of trees and exact bends are illustrative. Do not assign sector numbers, infer addresses or count planned sectors from it. The orange marks compare planning ideas, not individual real buildings. The city never physically transformed as the animation shows.

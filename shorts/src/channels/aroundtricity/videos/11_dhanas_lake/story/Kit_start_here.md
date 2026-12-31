# Chandigarh ki woh jheel jo khud bijli banati hai!

@aroundtricity · Dhanas Lake · 43 seconds · 1080 × 1920 · 30 fps

The finished Reel is delivered separately as AroundTricity_Dhanas_Lake.mp4. It uses simulated water jets, generated photographic backgrounds, original 3D renders, a spoken Hinglish track and an original instrumental score. Choose Dhanas_Cover.jpg for the mystery version of the cover. The SRT is for editing and accessibility. The video already includes large editorial titles and selected captions.

## Watch the two questions

| Time | What the viewer hears or sees | Why this cut is here |
| --- | --- | --- |
| 0–5.73 s | A fountain rises. “Chandigarh ki is jheel mein bijli banti hai. Ab batao, paani se ya dhoop se?” | The spray and sunlight suggest competing answers. Make a guess before the close-up. |
| 5.73–9.70 s | “Dhoop se!” A bright reflection, then the aerial identifies Dhanas. | Pay off the first question before introducing equipment or a date. |
| 9.70–15.20 s | Float detail, exploded 3D panel and 500 kWp label. | Show what keeps the panel up and where sunlight lands. The rating is peak capacity. |
| 15.20–18.70 s | Three water jets, with heights for comparison. | The fountain seen at the start uses electricity. The panels make it. |
| 18.70–23.80 s | “Par is jheel ka shehar ki in buildings ke bijli bill se kya connection hai?” | The music falls away and a paper bill enters. This brings the question into a familiar monthly expense. |
| 23.80–31.20 s | Match the lake to the solar credit line on the illustrated bill. | The gap between generation and billing is the explanation. |
| 31.20–37.10 s | Fourteen Forest Department buildings pop up. Add one gold Secretariat building. | Count the buildings and leave the last one for a second beat. They are symbolic miniatures. |
| 37.10–40 s | One lake, 15 buildings. | Hold the whole answer before asking for a comment. |
| 40–43 s | “Waise aapne kya socha tha? Paani ya dhoop?” | Return to the jet and the original choice. No end card. |

## Reuse the production files

- **art** contains generated stills. They illustrate a scene and do not document exact site conditions. The bill is drawn in edit/reel.py. The bill has no fake account number or savings figure.
- **audio** contains separate narration and underscore WAVs. Keep the voice in front and the music low. The stereo score is mixed down to mono in this export.
- **blender** contains two animated GLBs and a Python builder. Import a GLB directly or run the following in a new working directory after extracting the ZIP. Use Blender 4.4+ in background mode with the executable on your path.

```sh
blender --background --factory-startup --python blender/Build_in_Blender.py
```

The builder creates camera-equipped editable projects beside the GLBs. It refuses to overwrite an existing .blend. For the panel, render frames 0–107. For the buildings, render 0–176. The delivered MP4 uses the included software renderer with the same source geometry. The builder was syntax-checked and the GLB data were inspected. A Blender import and render have not been tested here.

- **edit** contains the render source. On Windows use Python 3.12 with Segoe UI, Impact and Arial installed. Run these from the extracted folder. The output goes one directory above this folder and will not overwrite an existing video. Allow extra space for renders.

```sh
python -m pip install -r edit/requirements.txt
python edit/timeline.py
python edit/reel.py
```

To rebuild both 3D assets after working on copies of the geometry, run `python edit/geometry.py`. The procedural fountain lives in edit/spray.py. No extra scene files are required for it.

- **earth** contains optional .esp projects, the manual keyframe sheet, the KML reference and a shot manifest. These were generated from a previous local Earth Studio template. Camera values, key counts, framing assumptions and project structure were checked locally. Import and current image dates require manual review. The delivered MP4 contains no Google Earth imagery. Read the two prompts before replacing the aerial shots.
- **Research_and_post.md** includes the fact checks, full source links, Instagram copy and a test for audience response.

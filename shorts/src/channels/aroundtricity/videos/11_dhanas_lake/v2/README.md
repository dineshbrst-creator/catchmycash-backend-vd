# Dhanas Lake, the short one: "Raaz" (35.2 s)

The owner, 2 January 2027: v1 "is not working as I thought"; one curiosity hook first, then the information, 30 to 40 seconds, a stunning animated hook, new `.esp` files. v1 (60 s) is kept unchanged.
The first hook idea for it (lightning lights 15 houses, "TAAR KAHAN HAI?") was refused the same day: it had **no regional touch and no suspense that lasts to the end**. The owner's own line is now the story: *"Chandigarh mein ek jheel hai, jiske baare mein aapne na suna ho, but vahan se bijli generate hoti hai. Ab ek suspense hai: ye bijli kisi dam, power house se nahi, ye main bataunga."*

**One question, asked at 9.3 s, answered only at 27.6 s (D145).** Until then no word and no picture names or shows the solar panels: the 3D scenes before it are built without them, and a golden "?" stands on the plant on both Google Earth flights. A strip at the top right keeps the clues in sight: dam ✗, power house ✗, "?".

| Time | Said (voice: Rudra, take `voice_raaz_b`) | Picture |
|---|---|---|
| 0.0–5.0 | Chandigarh mein ek jheel hai, jiska naam shayad aapne suna bhi na ho… par yahan bijli banti hai! | **3D hook** (`../blender/build_raaz.py`): night on the lake, a big sign of light bulbs CHANDIGARH / चंडीगढ़ / ਚੰਡੀਗੜ੍ਹ with a rose of bulbs; power cut; the lake's name as a riddle "_ _ _ _ _ _ LAKE"; lightning shoots up out of the water in front of the sign and lights the letters one by one |
| 5.0–9.3 | Aur ye bijli na kisi dam se aati hai… na kisi power house se! | a dam rises out of the water, red cross, it sinks; a power house, red cross, it sinks |
| 9.3–10.7 | Toh phir kahan se? | over the letters into the mist: a golden "?" of light bulbs |
| 10.7–15.1 | Ye hai Dhanas Lake. Aur iska raaz… paani ke beecho-beech chhupa hai! | **Google Earth `01_Lake_Dive`**; the six tiles turn over: DHANAS; "Yahin chhupa hai!" |
| 15.1–17.5 | Isi bijli se chale jheel ke teen favvaare. | 3D fountains (frames of v1 in which no panel shows) |
| 17.5–20.6 | Aur isi ne 15 buildings ke bijli bill bhi ghataye! | the lightning switches on 15 houses (`../blender/build_bolt.py`), a counter |
| 20.6–24.8 | Ek building toh yahaan se kareeb chaar kilometre door hai! | **Google Earth `02_Lake_to_Sector9`**, kilometre counter |
| 24.8–25.9 | Toh raaz kya hai? | the lake at dawn (frames of v1): a floating path leads into a **bank of mist** that hides the plant (`mist.py`) |
| 25.9–31.5 | Paani par tairta hua… poora solar plant! Peak capacity: 500 kilowatt. | on "poora" the mist tears open and the camera shoots up: the panels; then the meter (frames of v1) |
| 31.5–35.2 | Tricity ke aise aur raaz ke liye, follow karo! | the 3D follow scene of v1, shortened; the light goes out, as at the beginning |

**Words:** electricity "na kisi dam se **aati** hai", never "there is no dam here" (a stone bank stands between the two basins). Fountains and bills in the past tense. "Yahan bijli banti hai" is the owner's own wording; no report after 2023 says that the plant still runs (`../facts.md`). Letters, lightning, dam, power house and houses are symbols and keep the label "AI + 3D VISUAL · symbolic"; dam, power house and sign are original models, no real building, no emblem.

| File | What |
|---|---|
| `edit.ts` | every beat, in frames. `Short.tsx`, `parts.tsx`: the pictures over the scenes. `tracks.ts`: the two cameras. `check.ts`: the gates (run by `../check.ts`) |
| `audio/place_raaz.py` | takes the voice apart into phrases, puts each on its second, writes `words.json`, `captions.json`, `captions.srt` |
| `audio/sound_raaz.py` | music (a new cut of v1's approved scores), effects, mix and master: −14 LUFS; every word at least 9 dB above the rest |
| `audio/make_sfx.py` | the new sound effects |
| `mist.py` | the bank of mist over v1's dawn pictures: `python mist.py <folder with h0000.jpg …>` writes m0000–m0090 into the same folder. v1's pictures show the panels from the first frame of the question on (24.8 s), 2.8 s before the word; now the first rows show 10 frames before "poora" |
| `shots.ts`, `build_esp.ts`, `ges/` | the two Earth Studio flights: **delivered, never change them** (a gate compares their checksums) |
| `../blender/sketch_raaz.py` | the opening as a moving **sketch** without rendering it: `build_raaz.py` is built with the local `bpy`, its faces are projected with its own camera and painted flat (Pillow). `<python with bpy + Pillow> sketch_raaz.py <out folder> <first> <last> [step]`, each range in its own empty folder; 2 s a picture |
| `hook_draft.py` | the refused lightning hook's draft; `draft_points.json` belongs to it |

```bash
export VIDEO=aroundtricity/11_dhanas_lake PUBLIC_DIR=public/ges/dhanas_v2      # footage and 3D frames (gitignored)
REMOTION_DRAFT=1 REMOTION_MODEL=draft_model bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 ShortPreview lite 4      # half size with stand-in maps; REMOTION_SKETCH=1 says under the opening that it is a sketch
bash scripts/cloud_render.sh $VIDEO out/<name>.mp4 Short lite 4                                                          # 1080 × 1920; ShortClean = without captions
python3 src/channels/aroundtricity/videos/11_dhanas_lake/v2/audio/sound_raaz.py <out folder>
```
**Shown so far:** `shorts/out/dhanas_raaz_draft_v1.mp4` (2 January 2027, half size, with sound): opening = sketch, maps = stand-ins, the rest = v1's 3D frames. The owner: "Hook is good".

**For the full size:** R 0–322 and L 0–91 (the plant switched off: it stands in the dark behind the houses) into a new folder `model_v2`; F 468–541, H 0–116, P 284–368, C 24–134 are v1's full-size frames; then `mist.py` makes M 0–90 from H. Then `scripts/map_track.ts` for the two exports.

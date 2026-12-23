# Shot manifest: Morni Hills ki teesri jheel (56 s, @aroundtricity)

All shots: 1080 × 1920, 30 fps, north up, straight down, no roll, the default 20° lens, and no text, pins, routes or outlines.
"In the Reel" gives frames of the 1,680-frame edit; the last number is not included.

| Order | File | Frames | In the Reel | Moves | Still | Width shown |
|---|---|---|---|---|---|---|
| 1 | `01_Tikkar_push.esp` | 180 (f0–179) | 0–6 s, 0–180 | f0–162 | f162–179 (18) | 6,600 → 1,200 m |
| 2 | `02_Find_the_third.esp` | 150 (f0–149) | 10–15 s, 300–450 | f35–132 | f0–35, then f132–149 (18) | 1,200 → 6,600 m |
| 3 | `03_Sherla_reveal.esp` | 150 (f0–149) | 15–20 s, 450–600 | f0–104 | f104–149 (46) | 6,600 → **300 m** |
| 4 | `04_Three_lakes.esp` | 150 (f0–149) | 51–56 s, 1530–1680 | f0–120 | f120–149 (30) | 300 → 6,600 m |
| | **Total** | **630** | | | | |
| spare for 3 | `03_Sherla_reveal_500m.esp` | 150 | same | f0–104 | f104–149 | 6,600 → 500 m |
| spare for 4 | `04_Three_lakes_500m.esp` | 150 | same | f0–120 | f120–149 | 500 → 6,600 m |

Use both spares or neither: 04 starts on the exact last view of 03.

## Match cuts

Each pair is the same view to the last digit.

| End of | Start of | View |
|---|---|---|
| 01 (f162–179) | 02 (f0–35) | B, the Tikkar pair |
| 02 (f132–149) | 03 (f0) | A, the wide view |
| 03 (f104–149) | 04 (f0) | C, Sherla |
| 04 (f120–149) | 01 (f0) | A, so the Reel loops |

## Where the lakes are on the screen (planned pixels, for step two)

| View | Place | x, y | Size on screen |
|---|---|---|---|
| A | Bada Tikkar, middle | 239, 1076 | 81 × 73 |
| A | Chhota Tikkar, middle | 176, 989 | 58 × 58 |
| A | **Sherla** (the pulse) | 866, 865 | about 20 × 30 |
| B | Chhota Tikkar, middle | 313, 597 | 316 × 320 |
| B | the hill between them | 513, 764 | |
| B | Bada Tikkar, middle | 661, 1078 | 447 × 404 |
| C | Sherla, the mapped pond | 530, 930 | 293 × 573 |
| C | Sherla, the pale patch in your last render | 524, 821 | about 430 × 650 |
| C500 | Sherla, the mapped pond | 534, 942 | 176 × 344 |
| C500 | Sherla, the pale patch in your last render | 530, 877 | about 260 × 390 |

Everything above is clear of the subtitles (y 1,490–1,640), the Reel buttons and the Google Earth logo (x 190–556, y 1,735–1,800).

**Beats:** Sherla comes into the picture at frame 105 of 02 (13.5 s, during "daayin taraf dekho"). In 03 the pond stands still at frame 104, one frame
before the name at 18.5 s.

**May be drawn later:** the pulse on Sherla, the lake names, the mapped lake outlines (OpenStreetMap).
**Must not be drawn:** a route between the lakes, a link underground, or a shoreline that isn't in the picture.

## Checked

- All six files have the same structure as `01_Sector16.esp`, which you imported and rendered.
- Size, frame rate, frame counts (630 in total), north up, straight down, no roll, one shared lens, no overlay inside: right in every file.
- A key on every frame, longitude and latitude in the right order, and the still frames exactly where your sheet asks.
- The four match cuts are equal to the last digit.
- The in-between widths are within 1 % of your sheet. The ground moves at most 37 pixels a frame at the measuring points near the edge (limit 40).
- No lake ever slides backwards on the screen.
- The camera is never lower than 2,597 m above sea level. The highest ground in the wide view is 1,290 m.
- I broke copies of the files in 15 ways (swapped coordinates, a cut hold, a wrong lens and so on), and the checks caught all 15.

## Not tested or not certain

Settled by your renders (23 December 2026):
- **The import works.** All six projects came back complete: 180 + 5 × 150 frames, no gaps, no duplicates; planned and real camera agree, and all four match cuts are pixel-equal.
- **Sherla is sharp enough at 300 m**, so the 500 m spares are not used.
- **Google's photo shows a full, jade-green pond** with raised banks, not the low, pale pond I had expected.

Still open:
- **The road's name.** The road beside the pond has no name on the map. It fits "near the Morni–Badyal link road", but I couldn't confirm the name.

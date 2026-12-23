# Keyframe sheet (backup, for building a shot by hand)

You only need this if an `.esp` does not import. The files themselves have a key on every frame, so Earth Studio has nothing to guess between keys.

- **On every key:** heading 0 (north up), tilt 0 (straight down), roll 0, and the **default lens** (field of view 20°). Don't change the lens.
- **Altitude is above sea level**, as Earth Studio shows it. "Height above the place" is only for understanding. **Never type it into the altitude
  field:** Sherla's ground is about 1,085 m, Tikkar's about 660 m.
- **Ease:** "ease out" and "ease in" are smooth keyframes. "Quick start" means moving from the very first frame. "Keep moving" means the
  camera passes through without slowing. At a "hold", flatten both sides so nothing drifts.

## The saved views

Copy these exactly wherever a view repeats. That is what makes the cuts invisible.

| View | What | Latitude N | Longitude E | Frame width | Altitude above sea level | Height above the place | Ground there | Altitude with a 35° horizontal lens |
|---|---|---|---|---|---|---|---|---|
| **A** | The wide view: all three lakes | 30.662983 | 77.099408 | 6,600 m | **34,122 m** | 33,272 m | 850 m | 11,316 m |
| **B** | The Tikkar pair | 30.657750 | 77.078710 | 1,200 m | **6,709 m** | 6,049 m | 660 m | 2,563 m |
| **C** | Sherla | 30.667833 | 77.120117 | 300 m | **2,597 m** | 1,512 m | 1,085 m | 1,561 m |
| **C500** | Sherla, spare | 30.667833 | 77.120117 | 500 m | **3,606 m** | 2,521 m | 1,085 m | 1,878 m |

Your sheet was drawn for a 35° horizontal lens and says to match the width first, so the widths are yours and the heights differ. The last column is
only for a project where you set that lens yourself; then use it in all four.

## Every key

| Project | Frame | Latitude N | Longitude E | Frame width | Altitude above sea level | Height above the place | Ease | Check |
|---|---|---|---|---|---|---|---|---|
| `01_Tikkar_push` | 0 **A** | 30.662983 | 77.099408 | 6,600 m | **34,122 m** | 33,272 m | quick start | Tikkar pair left of the middle, Sherla a small patch on the right, a little higher |
| `01_Tikkar_push` | 78 | 30.659000 | 77.083656 | 2,499 m | **13,259 m** | 12,599 m | keep moving | both lakes in frame, still left of the middle |
| `01_Tikkar_push` | 162 **B** | 30.657750 | 77.078710 | 1,200 m | **6,709 m** | 6,049 m | ease in | both lakes whole, hill between them |
| `01_Tikkar_push` | 179 **B** | 30.657750 | 77.078710 | 1,200 m | **6,709 m** | 6,049 m | hold (flat) | the same |
| `02_Find_the_third` | 0 **B** | 30.657750 | 77.078710 | 1,200 m | **6,709 m** | 6,049 m | hold (flat) | same picture as 01 at the end |
| `02_Find_the_third` | 35 **B** | 30.657750 | 77.078710 | 1,200 m | **6,709 m** | 6,049 m | ease out | the same |
| `02_Find_the_third` | 90 | 30.660210 | 77.088441 | 3,756 m | **19,597 m** | 18,937 m | keep moving | Tikkar pair moving left |
| `02_Find_the_third` | 132 **A** | 30.662983 | 77.099408 | 6,600 m | **34,122 m** | 33,272 m | ease in | all three lakes in frame (Sherla comes in from frame 105) |
| `02_Find_the_third` | 149 **A** | 30.662983 | 77.099408 | 6,600 m | **34,122 m** | 33,272 m | hold (flat) | the same |
| `03_Sherla_reveal` | 0 **A** | 30.662983 | 77.099408 | 6,600 m | **34,122 m** | 33,272 m | ease out | same picture as 02 at the end |
| `03_Sherla_reveal` | 47 | 30.667180 | 77.117331 | 1,615 m | **9,228 m** | 8,143 m | keep moving | pond right of the middle, road bend below it |
| `03_Sherla_reveal` | 104 **C** | 30.667833 | 77.120117 | 300 m | **2,597 m** | 1,512 m | ease in | pond in the middle, hillside all round |
| `03_Sherla_reveal` | 149 **C** | 30.667833 | 77.120117 | 300 m | **2,597 m** | 1,512 m | hold (flat) | the same |
| `04_Three_lakes` | 0 **C** | 30.667833 | 77.120117 | 300 m | **2,597 m** | 1,512 m | ease out | same picture as 03 at the end |
| `04_Three_lakes` | 48 | 30.667182 | 77.117337 | 1,613 m | **9,216 m** | 8,131 m | keep moving | pond right of the middle |
| `04_Three_lakes` | 120 **A** | 30.662983 | 77.099408 | 6,600 m | **34,122 m** | 33,272 m | ease in | same picture as 01 at frame 0 |
| `04_Three_lakes` | 149 **A** | 30.662983 | 77.099408 | 6,600 m | **34,122 m** | 33,272 m | hold (flat) | the same |

The spares end 500 m wide instead of 300 m: `03_Sherla_reveal_500m` passes 1,637 m at frame 47 (30.667274, 77.117732, 9,339 m above
sea level) and lands on view C500 at frame 104. `04_Three_lakes_500m` goes back the same way and reaches view A at frame 120.

The same numbers are in `KEYFRAMES.csv`.

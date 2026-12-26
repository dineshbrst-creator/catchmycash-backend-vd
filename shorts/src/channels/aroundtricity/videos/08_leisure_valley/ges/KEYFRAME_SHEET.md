# Keyframe sheet (backup, for building a shot by hand)

You only need this if an `.esp` does not import. The files themselves have a key on every frame, so Earth Studio has nothing to guess between keys.

- **On every key:** heading **55°**, tilt 0 (straight down), roll 0, and the **default lens** (field of view 20°). Don't change the lens.
- **Altitude is above sea level**, as Earth Studio shows it. The ground is about 371 m at the Rose Garden, 370 m at Shanti Kunj and 356 m at the Garden of Fragrance.
- **Ease:** "quick start" means moving from the very first frame. "Keep moving" means the camera passes through without slowing. At a "hold", flatten both sides so nothing drifts.
- **04, frame 0:** copy the last view of 03 exactly, every digit.

| Project | Frame | Latitude N | Longitude E | Frame width | Altitude above sea level | Height above the ground | Ease | Altitude with a 35° horizontal lens |
|---|---|---|---|---|---|---|---|---|
| `01_Rose` | 0 | 30.746070 | 76.781680 | 560 m | **3,194 m** | 2,823 m | quick start | 1,259 m |
| `01_Rose` | 40 | 30.746070 | 76.781680 | 931 m | **5,065 m** | 4,694 m | keep moving | 1,847 m |
| `01_Rose` | 78 | 30.746070 | 76.781680 | 1,290 m | **6,874 m** | 6,503 m | ease in | 2,417 m |
| `01_Rose` | 89 | 30.746070 | 76.781680 | 1,290 m | **6,874 m** | 6,503 m | hold (flat) | 2,417 m |
| `02_Shanti` | 0 | 30.743320 | 76.777270 | 435 m | **2,563 m** | 2,193 m | quick start | 1,060 m |
| `02_Shanti` | 40 | 30.743320 | 76.777270 | 770 m | **4,251 m** | 3,881 m | keep moving | 1,591 m |
| `02_Shanti` | 78 | 30.743320 | 76.777270 | 1,110 m | **5,966 m** | 5,596 m | ease in | 2,130 m |
| `02_Shanti` | 89 | 30.743320 | 76.777270 | 1,110 m | **5,966 m** | 5,596 m | hold (flat) | 2,130 m |
| `03_Fragrance` | 0 | 30.732670 | 76.757210 | 490 m | **2,826 m** | 2,470 m | quick start | 1,133 m |
| `03_Fragrance` | 40 | 30.732670 | 76.757210 | 875 m | **4,769 m** | 4,413 m | keep moving | 1,744 m |
| `03_Fragrance` | 78 | 30.732670 | 76.757210 | 1,270 m | **6,758 m** | 6,402 m | ease in | 2,370 m |
| `03_Fragrance` | 89 | 30.732670 | 76.757210 | 1,270 m | **6,758 m** | 6,402 m | hold (flat) | 2,370 m |
| `04_Valley` | 0 | 30.732670 | 76.757210 | 1,270 m | **6,758 m** | 6,402 m | ease out | 2,370 m |
| `04_Valley` | 42 | 30.735958 | 76.760167 | 3,682 m | **18,919 m** | 18,563 m | keep moving | 6,195 m |
| `04_Valley` | 89 | 30.743000 | 76.766500 | 8,850 m | **44,970 m** | 44,614 m | ease in | 14,390 m |
| `04_Valley` | 209 | 30.743000 | 76.766500 | 8,850 m | **44,970 m** | 44,614 m | hold (flat) | 14,390 m |

## What I changed in your sheet, and why

| Your sheet | Here | Why |
|---|---|---|
| Rose Garden aim 30.74671, 76.78253 | 30.74607, 76.78168 (108 m down the valley) | That is the middle of the mapped garden. With the old point the garden sat too low, and its last third started under the subtitles |
| Heights for a 35° horizontal lens | Heights for Earth Studio's default 20° lens | Your sheet says to match the footprint. All widths are within 1 % of yours. The last column is only for a project where you set the 35° lens yourself; then use it in all four |
| 04, frame 42: centre 30.7373, 76.7613 | 30.73596, 76.76017 (184 m away) | The picture now grows out of one fixed point and does not slide sideways |

Heading, all frame counts, both other garden points, the wide view's centre and every hold are as in your sheet.

# Keyframe sheet (backup, for building a shot by hand)

You only need this if an `.esp` does not import. The files themselves have a key on every frame, so Earth Studio has nothing to guess between keys.

- **On every key:** heading 0 (north up), tilt 0 (straight down), roll 0, and the **default lens** (field of view 20°). Don't change the lens.
- **Altitude is above sea level**, as Earth Studio shows it. Chandigarh's ground is about 376 m.
- **Ease:** "quick start" means moving from the very first frame. "Keep moving" means the camera passes through without slowing. At a "hold",
  flatten both sides so nothing drifts.

| Project | Frame | Latitude N | Longitude E | Frame width | Altitude above sea level | Height above the ground | Ease | Altitude with a 35° horizontal lens |
|---|---|---|---|---|---|---|---|---|
| `01_Straight` | 0 | 30.746690 | 76.785620 | 1,700 m | **8,946 m** | 8,570 m | quick start | 3,072 m |
| `01_Straight` | 40 | 30.746690 | 76.785620 | 1,329 m | **7,075 m** | 6,699 m | keep moving | 2,484 m |
| `01_Straight` | 79 | 30.746690 | 76.785620 | 1,000 m | **5,417 m** | 5,041 m | ease in | 1,962 m |
| `01_Straight` | 89 | 30.746690 | 76.785620 | 1,000 m | **5,417 m** | 5,041 m | hold (flat) | 1,962 m |
| `02_Grid` | 0 | 30.746690 | 76.785620 | 1,650 m | **8,694 m** | 8,318 m | quick start | 2,993 m |
| `02_Grid` | 75 | 30.740386 | 76.783032 | 3,400 m | **17,515 m** | 17,139 m | keep moving | 5,768 m |
| `02_Grid` | 134 | 30.733000 | 76.780000 | 5,450 m | **27,850 m** | 27,474 m | ease in | 9,019 m |
| `02_Grid` | 149 | 30.733000 | 76.780000 | 5,450 m | **27,850 m** | 27,474 m | hold (flat) | 9,019 m |

Your sheet was drawn for a 35° horizontal lens and says to match the ground footprint, so the widths are yours and the heights differ. The last column is
only for a project where you set that lens yourself; then use it in both.

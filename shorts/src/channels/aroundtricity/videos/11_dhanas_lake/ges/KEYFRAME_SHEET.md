# Keyframe sheet (backup, for building a shot by hand)

You only need this if an `.esp` does not import. The files themselves have a key on every frame.

- **On every key:** tilt 0 (straight down), roll 0, the **default lens**. Heading 0° in `01` and `02`, **304° in `03`**.
- **Altitude is above sea level**, as Earth Studio shows it. Don't add the ground again.
- **Ease:** smooth at both ends of every move, and flat where the picture stands still. Exception: `01` starts at full speed, because the 3D opening flies straight into it.
- Let the height grow evenly in proportion (logarithmic). In `03` move the middle in step with the height, so the plant and Sector 9 both stay in the picture.

| Project | Frame | Latitude N | Longitude E | Altitude above sea level | Picture width | Heading | What happens |
|---|---|---|---|---|---|---|---|
| `01_Raft_to_Space` | 0 | 30.767463 | 76.758912 | **1,981 m** | 320 m | 0° | the plant fills a quarter of the picture; already moving |
| `01_Raft_to_Space` | 42 | 30.767463 | 76.758912 | **18,516 m** | 3,600 m | 0° | the move ends, still from here |
| `01_Raft_to_Space` | 65 | 30.767463 | 76.758912 | **18,516 m** | 3,600 m | 0° | last picture, same view |
| `02_Panel_Site_v2` | 0 | 30.767463 | 76.758912 | **2,032 m** | 330 m | 0° | hold |
| `02_Panel_Site_v2` | 2 | 30.767463 | 76.758912 | **2,032 m** | 330 m | 0° | the move starts |
| `02_Panel_Site_v2` | 60 | 30.767463 | 76.758912 | **1,326 m** | 190 m | 0° | the move ends, still from here: the panel rows are easy to see |
| `02_Panel_Site_v2` | 71 | 30.767463 | 76.758912 | **1,326 m** | 190 m | 0° | last picture, same view |
| `03_Four_Km` | 0 | 30.767463 | 76.758912 | **3,494 m** | 620 m | 304° | hold on the plant |
| `03_Four_Km` | 62 | 30.767463 | 76.758912 | **3,494 m** | 620 m | 304° | the move starts |
| `03_Four_Km` | 128 | 30.753187 | 76.783419 | **28,598 m** | 5,600 m | 304° | the move ends, still from here: the plant at the top, Sector 9 at the bottom |
| `03_Four_Km` | 239 | 30.753187 | 76.783419 | **28,598 m** | 5,600 m | 304° | last picture, same view |

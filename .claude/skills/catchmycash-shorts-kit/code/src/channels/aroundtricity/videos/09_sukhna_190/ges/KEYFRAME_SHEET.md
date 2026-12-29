# Keyframe sheet (backup, for building a shot by hand)

You only need this if an `.esp` does not import. The files themselves have a key on every frame.

- **On every key:** heading 0° (north up), tilt 0 (straight down), roll 0, and the **default lens**. Don't change the lens.
- **Altitude is above sea level**, as Earth Studio shows it. Don't add the ground again. If your project shows feet, switch it to metres.
- **Ease:** smooth at both ends of every move. Where the picture stands still, flatten both sides so nothing drifts.
- **E2, frame 0:** copy the last view of E1 exactly, every digit. **E4, last view:** copy the first view of E1.
- Read the heights from this sheet, not from the kit's `Camera_keyframes.csv`: those are for a wider lens.

| Project | Frame | Latitude N | Longitude E | Altitude above sea level | Picture width | What happens |
|---|---|---|---|---|---|---|
| `E1_Lake_to_Forest_v2` | 0 | 30.741900 | 76.821400 | **19,229 m** | 3,739 m | hold |
| `E1_Lake_to_Forest_v2` | 12 | 30.741900 | 76.821400 | **19,229 m** | 3,739 m | the move starts |
| `E1_Lake_to_Forest_v2` | 164 | 30.751700 | 76.842600 | **42,990 m** | 8,450 m | the move ends; still from here |
| `E1_Lake_to_Forest_v2` | 179 | 30.751700 | 76.842600 | **42,990 m** | 8,450 m | last frame; same view |
| `E2_West_Pair_v2` | 0 | 30.751700 | 76.842600 | **42,990 m** | 8,450 m | the move starts here |
| `E2_West_Pair_v2` | 124 | 30.753500 | 76.855000 | **9,735 m** | 1,851 m | the move ends; still from here |
| `E2_West_Pair_v2` | 149 | 30.753500 | 76.855000 | **9,735 m** | 1,851 m | last frame; same view |
| `E3_East_Pair_v2` | 0 | 30.760000 | 76.866600 | **22,262 m** | 4,320 m | hold |
| `E3_East_Pair_v2` | 6 | 30.760000 | 76.866600 | **22,262 m** | 4,320 m | the move starts |
| `E3_East_Pair_v2` | 138 | 30.764500 | 76.875500 | **7,806 m** | 1,460 m | the move ends; still from here |
| `E3_East_Pair_v2` | 179 | 30.764500 | 76.875500 | **7,806 m** | 1,460 m | last frame; same view |
| `E4_Return_v2` | 0 | 30.751800 | 76.843400 | **47,406 m** | 9,326 m | hold |
| `E4_Return_v2` | 48 | 30.751800 | 76.843400 | **47,406 m** | 9,326 m | the move starts |
| `E4_Return_v2` | 218 | 30.741900 | 76.821400 | **19,229 m** | 3,739 m | the move ends; still from here |
| `E4_Return_v2` | 239 | 30.741900 | 76.821400 | **19,229 m** | 3,739 m | last frame; same view |

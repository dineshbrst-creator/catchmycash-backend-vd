# Keyframe sheet (backup, for building a shot by hand)

You only need this if an `.esp` does not import. The files themselves have a key on every frame.

- **On every key:** heading 0° (north up), tilt 0 (straight down), roll 0, and the **default lens**. Don't change the lens.
- **Altitude is above sea level**, as Earth Studio shows it. Don't add the ground again. If your project shows feet, switch it to metres.
- **Ease:** smooth at both ends of every move. Where the picture stands still, flatten both sides so nothing drifts.
- **E04 rises 25 times higher:** let the height grow evenly in proportion (logarithmic), and move the middle in step with the height, so Mohali stays in the picture.
- Read the heights from this sheet, not from the kit's `Manual_keyframes.csv`: those are 500 m lower than what the files show.

| Project | Frame | Latitude N | Longitude E | Altitude above sea level | Picture width | What happens |
|---|---|---|---|---|---|---|
| `E01_Rose_Garden_v2` | 0 | 30.746600 | 76.784000 | **6,673 m** | 1,250 m | hold |
| `E01_Rose_Garden_v2` | 7 | 30.746600 | 76.784000 | **6,673 m** | 1,250 m | the move starts |
| `E01_Rose_Garden_v2` | 137 | 30.745480 | 76.781710 | **4,405 m** | 800 m | the move ends; still from here |
| `E01_Rose_Garden_v2` | 149 | 30.745480 | 76.781710 | **4,405 m** | 800 m | last frame; same view |
| `E02_Sectors` | 0 | 30.731166 | 76.753100 | **12,000 m** | 2,309 m | hold |
| `E02_Sectors` | 6 | 30.731166 | 76.753100 | **12,000 m** | 2,309 m | the move starts |
| `E02_Sectors` | 134 | 30.723766 | 76.740200 | **13,900 m** | 2,687 m | the move ends; still from here |
| `E02_Sectors` | 149 | 30.723766 | 76.740200 | **13,900 m** | 2,687 m | last frame; same view |
| `E03_PCA_Mohali` | 0 | 30.694266 | 76.737440 | **7,800 m** | 1,480 m | hold |
| `E03_PCA_Mohali` | 4 | 30.694266 | 76.737440 | **7,800 m** | 1,480 m | the move starts |
| `E03_PCA_Mohali` | 131 | 30.690816 | 76.737430 | **3,140 m** | 555 m | the move ends; still from here |
| `E03_PCA_Mohali` | 149 | 30.690816 | 76.737430 | **3,140 m** | 555 m | last frame; same view |
| `E04_Beyond_Mohali` | 0 | 30.690816 | 76.737430 | **9,000 m** | 1,718 m | hold |
| `E04_Beyond_Mohali` | 6 | 30.690816 | 76.737430 | **9,000 m** | 1,718 m | the move starts |
| `E04_Beyond_Mohali` | 155 | 30.534766 | 76.712000 | **214,498 m** | 42,489 m | the move ends; still from here |
| `E04_Beyond_Mohali` | 179 | 30.534766 | 76.712000 | **214,498 m** | 42,489 m | last frame; same view |
| `E05_Ghaggar` | 0 | 30.310266 | 76.628000 | **16,750 m** | 3,266 m | hold |
| `E05_Ghaggar` | 5 | 30.310266 | 76.628000 | **16,750 m** | 3,266 m | the move starts |
| `E05_Ghaggar` | 98 | 30.307266 | 76.627800 | **10,900 m** | 2,106 m | the move ends; still from here |
| `E05_Ghaggar` | 119 | 30.307266 | 76.627800 | **10,900 m** | 2,106 m | last frame; same view |

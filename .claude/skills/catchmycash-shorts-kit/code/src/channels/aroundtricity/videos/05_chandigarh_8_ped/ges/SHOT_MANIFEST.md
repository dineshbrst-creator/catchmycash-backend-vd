# Shot manifest: Chandigarh ke 8 ped (86 s, @aroundtricity)

All shots: 1080 × 1920, 30 fps, north up, straight down, no roll, no text, pins or outlines. "Use" is the excerpt from
`Camera_plan.csv` (the end frame is exclusive).

| Edit order | File | In the edit | Frames | Width shown | Still hold | Use | Status |
|---|---|---|---|---|---|---|---|
| 1 | `01_Sector16` (old render) | 5.00–7.35 s | 120 | 3,571 → 1,785 m | last 12 | 50–120 | rendered |
| 1 | `01_Sector16_close.esp` | same | 120 | 1,800 → 900 m | last 12 | 50–120 | new, recommended |
| 2 | `02_Sector27` (old render) | 10.30–12.50 s | 120 | 3,571 → 1,785 m | last 12 | 54–120 | rendered; Sector 29 shows |
| 2 | `02_Sector27_close.esp` | same | 120 | 1,800 → 900 m | last 12 | 54–120 | new, recommended |
| 3 | `03_DividingRoad` (old render) | 21.10–25.10 s | 150 | 1,785 → 2,480 m | last 45 | 30–150 | rendered, keep |
| 4 | `05_Bargad_29D.esp` | 25.80–28.85 s | 120 | 1,800 → 800 m | last 12 | 28–120 | **new** |
| 5 | `06_Aam_35A.esp` | 35.80–39.30 s | 120 | 1,500 → 760 m | last 12 | 15–120 | **new** |
| 6 | `07_JanMarg.esp` | 47.35–50.25 s | 120 | 1,900 → 940 m | last 12 | 32–120 | **new** |
| 7 | `08_UdyanPath.esp` | 57.30–60.30 s | 120 | 2,000 → 940 m | last 12 | 30–120 | **new** |
| 8 | `09_Peepal_9C_v2.esp` | 66.80–70.85 s | 150 | 2,000 → 1,180 m | last 12 | 28–150 | **new** |
| 9 | `04_Chandigarh` (old render) | 79.40–82.20 s | 180 | 2,480 → 5,157 m | last 30 | 96–180 | rendered; reads as a city view |
| 9 | `04_Chandigarh_8stops_v2.esp` | same | 180 | 1,180 → 6,000 m | last 30 | 96–180 | new, recommended; starts on `09_Peepal_9C_v2`'s last view |

New frames: 630 needed, 420 recommended.

## Landmarks that can carry graphics (planned pixels on the last view)

| Shot | Landmark | Latitude, longitude | x, y | How sure |
|---|---|---|---|---|
| 01_close | Shop no. 40, 16-D, on the central street | 30.74806, 76.77461 | 392, 671 | Address on OpenStreetMap, building visible |
| 05 | Public parking at the 29-D market | 30.71211, 76.79051 | 483, 802 | On OpenStreetMap, and visible |
| 05 | 29-D market | 30.71209, 76.79019 | 442, 805 | On OpenStreetMap, and visible |
| 05 | Temples across the street, 29-A side | 30.71181, 76.79143 | 602, 847 | Sai Baba Temple is mapped; Baba Balaknath is not |
| 06 | 35-D market and its car park | 30.72665, 76.75826 | 405, 778 | Visible; no name on the map |
| 06 | Small park, 35-A side | 30.72723, 76.75945 | 567, 687 | Visible; which park the guide means is open |
| 06 | Topiary Garden, end at the street | 30.72592, 76.75974 | 607, 893 | On OpenStreetMap, and visible |
| 07 | Jan Marg × Sector 35 market road | 30.72951, 76.75738 | 233, 1048 | Road mapped as Jan Marg; junction visible |
| 07 | Jan Marg × Dakshin Marg | 30.73300, 76.76296 | 847, 603 | The same |
| 08 | Udyan Path × central street | 30.74901, 76.77438 | 406, 924 | Road mapped as Udyan Path; junction visible |
| 08 | Udyan Path, 370 m further north-east | 30.75096, 76.77747 | 746, 675 | On the mapped road |
| 09_v2 | Carmel Convent School (locator only) | 30.74625, 76.79560 | 621, 841 | On OpenStreetMap, and visible |
| 09_v2 | Park directly behind the school (9-B side) | 30.74686, 76.79732 | 771, 779 | On OpenStreetMap, and visible |
| 09_v2 | Park across the street (9-C side) | 30.74513, 76.79134 | 247, 954 | On OpenStreetMap, and visible |

**Lines that may be drawn:** Chandi Path (27/28), Jan Marg (35/36) and Udyan Path (15/16). Their names and paths come from
OpenStreetMap, and I checked them on your earlier imagery. Sector 16's central street may carry a label for the market.
**No tree positions** were found, so no graphic may point at one tree, and shot 09 must not mark one park as "the" park.

**Boundaries:** sector outlines are OpenStreetMap's, not an official survey. The lines between 29-A and 29-D, and between 35-A
and 35-D, are not mapped. The central street separates them by Chandigarh's usual lettering.

**All eight stops on `04_Chandigarh_8stops_v2`** (x, y): 16 (450, 526) · 27 (826, 1005) · 27/28 (878, 1061) · 29-D (690, 1221) ·
35-A (155, 920) · Jan Marg (167, 839) · Udyan Path (412, 485) · Sector 9 parks (767, 538).

## Checked
- All eight files parse, and have the same structure as `01_Sector16.esp`, which you imported and rendered.
- Frame counts, frame rate, size, north up, straight down, no roll, and the still holds: right in every file.
- No jerks: the ground moves at most 19 pixels a frame in the street shots and 26 in the city pull-back.
- Every landmark above sits clear of the caption band and the Google Earth logo.
- The city view is 96 % inside Chandigarh.
- `superseded/` keeps the first 09 and 04_8stops. Don't render them.

**Not tested:** importing these eight files. I can't open Earth Studio here.

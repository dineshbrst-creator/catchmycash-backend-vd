# Facts: Sukhna Lake, 190 baandh? (checked 29 December 2026)

The kit's pages (`story/Sources.md`) could not be opened from the cloud container (its network settings block those sites), so the claims were checked through web search results that quote these and other sources.

| Claim in the kit | Result | Source |
|---|---|---|
| 190 silt-retention dams, and **separately** more than 200 check dams | Confirmed, both numbers in one sentence | [Chandigarh environment newsletter (ENVIS)](https://chandigarhenvis.gov.in/sites/default/files/documents/NL04062018.pdf) |
| 8,710 acre-feet of storage in 1958 | Confirmed | [The Tribune, UT Engineering Department data](https://www.tribuneindia.com/news/archive/chandigarh/existential-threat-712823) |
| 1988: about 34 % remained, 66 % lost | Confirmed: 34.06 % and 65.94 % | [ENVIS bulletin](https://sandrp.in/wp-content/uploads/2018/01/sukhna-study.pdf) |
| 2,970 acre-feet in 1988 | Fits (34.06 % of 8,710 is 2,967). The number itself was not seen | arithmetic; the kit names the State Action Plan on Climate Change 2.0 |
| Four sampling points (K. O. Chaudhary 2024, Table 1) | The paper exists; its table was not seen. Water lies next to all four points | satellite check below |

## Wording to keep
- "190" belongs to the silt-retention dams only. "200 se zyada" belongs to the check dams. Some newspapers call the 190 "check dams"; the Forest Department's wording is the kit's.
- "Built over time", never "all working today" and never "you can count them from above".
- 34 % and 66 % are **storage capacity, 1958 to 1988**: not today's water level, not the lake's area. Later figures differ between sources (4,416 acre-feet in a 2015 survey, The Tribune), so no newer number in the Reel.
- The four points are survey examples, described as check dams. They may be named at the wall that lies at their position. Never "four of the 190". No line, stream or path between them.

## Water near the study points
Sentinel-2 satellite pictures (10 m a pixel) of 5 November 2023, 15 October 2025, 6 November 2025 and 20 October 2026. Counted: water on at least three of the four dates.

| Point | Nearest standing water | Size |
|---|---|---|
| Majla Wala 3 | 97 m to the south | 0.23 ha |
| Julahe Wala 4 | 89 m to the north-east | 0.45 ha |
| Kandalewla 2 | 55 m to the south-west | 0.47 ha |
| Kandalewla 1 | 70 m to the north-east | 0.07 ha |

The points are rounded to 0.001° (up to about 70 m off), so these are probably the sampled waters, but that is not proven. Google's picture can be from another month. A ring in the edit needs water that is visible in the owner's own frame. The same pictures show 19 such water bodies in the hills north-east of the lake; that is our own count for framing, not a figure for the Reel.

Contains modified Copernicus Sentinel data 2023, 2025, 2026. Lake outline © OpenStreetMap contributors.

## Checked in the owner's renders (29 December 2026)
All 19 water places lie on visible water in the owner's frames E2, E3 and E4. (Draft v1 put ten drops on nine of them; draft v2 marks dams instead, see below.) The number 190 stands apart, as "Poore catchment ka reported total".

## Dams that can be seen (29 December 2026, for the pins in draft v2)
A dam stands at the downhill end of its water, and there the water ends in a straight edge. Every water place was cut out of the sharpest frame (1.4 to 2.6 m a pixel) and compared with public terrain data. **13 of 19** have a clear wall, 23 to 118 m long, within 30° of the direction in which the ground falls (`places.ts`, `DAMS`).
One more straight edge was 46° off, five places showed no clear wall: they get no pin.

| Published name (K. O. Chaudhary 2024, in the kit's table) | Position to wall | After the rounding of 0.001° |
|---|---|---|
| Majla Wala Dam No. 3 | 61 m | 0 m |
| Julahe Wala Dam No. 4 | 58 m | 5 m |
| Kandalewla Dam No. 2 | 5 m | 0 m |
| Kandalewla Dam No. 1 | 52 m | 0 m |

- The other nine pins carry no name. "Ye sab baandh hain, satellite mein dikhte hain" speaks of the pins only.
- No list with the positions of all 190 was found. OpenStreetMap has no mapped dam in the sanctuary.
- Not used: a [Chandigarh environment newsletter of June 2021](https://chandigarhenvis.gov.in/sites/default/files/pdffiles/NL04062021.pdf) counts dams per stream (Kansal 63, Nathewala 42, Nepli 28, Ghareri 42 = 175, 150 of them silted). Seen only as a search result; its total differs from 190.

## The area with the 190 dams (29 December 2026, for draft v3)
- **What is shown:** the catchment of Sukhna Lake, every place from which rain runs down into the lake. Published: **4,207 ha, of it 3,312 ha in the Shivalik hills and 895 ha in villages** (e.g. [The Tribune](https://www.tribuneindia.com/news/chandigarh/chandigarh-administration-readies-5-year-plan-to-raise-sukhna-water-storage-capacity), seen as a search result). The kit: 190 silt retention dams are the reported total of the whole catchment.
- **How the line was made** (`blender/area_data.py`): public terrain tiles, 20 m grid, water runs downhill until it reaches the lake. The stream bed that reaches the lake's eastern tip is on a flat plain, where the terrain data is not fine enough: it was read from the owner's own frame of map E1. Result **43.1 sq km**, hills 32.8 sq km: 2.4 % more and 1.0 % less than published. It is a picture of the area, not a legal boundary.
- **The 190 marks** stand on small streams inside the area, at least 239 m apart. **They are a count.** No list with the places of all 190 was found, so the picture says "190 nishaan = ginti, jagah andaaze se". The dams whose walls can be seen (13) are pins on the maps, never among the marks.
- **The opening is a dramatisation** ("3D ILLUSTRATION"): silt comes with every monsoon, not as one wave, and no dam looks like a number.
- **The 3D lake** has the true outline (OpenStreetMap) and things that stand at Sukhna (promenade, stone bank, brick tower, rowing and swan boats, shikaras, geese); their size and the depth are not to scale.

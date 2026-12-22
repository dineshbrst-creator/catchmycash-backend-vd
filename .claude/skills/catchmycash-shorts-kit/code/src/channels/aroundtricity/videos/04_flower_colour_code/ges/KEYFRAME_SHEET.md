# Keyframe sheet (backup, for building the shots by hand)

The `.esp` files already contain all of this. Each shot has one move between two views, then a still hold.

- **Heading 0, tilt 0 (straight down), roll 0** on every key. **Lens:** Earth Studio's default, 20° vertical.
- **Altitude is above sea level**, as Earth Studio shows it. The ground here is about 376 m, so height above the ground =
  altitude − 376.
- **Ease:** ease out of the first key and into the second. The still hold is a third key with the same values.

| Shot | Frame | Looks down on | Latitude | Longitude | Altitude (m) | Above ground (m) | Frame covers (w × h) |
|---|---|---|---|---|---|---|---|
| 01 | 0 | Between Sectors 16 and 17 | 30.743200 | 76.780000 | 18,376 | 18,000 | 3.6 × 6.3 km |
| 01 | 108 | Sector 16 | 30.746700 | 76.777000 | 9,376 | 9,000 | 1.8 × 3.2 km |
| 01 | 120 | same as 108 | 30.746700 | 76.777000 | 9,376 | 9,000 | 1.8 × 3.2 km |
| 02 | 0 | The 27/28 boundary | 30.719220 | 76.801400 | 18,376 | 18,000 | 3.6 × 6.3 km |
| 02 | 108 | Sector 27 | 30.722720 | 76.798400 | 9,376 | 9,000 | 1.8 × 3.2 km |
| 02 | 120 | same as 108 | 30.722720 | 76.798400 | 9,376 | 9,000 | 1.8 × 3.2 km |
| 03 | 0 | **02's last view** | 30.722720 | 76.798400 | 9,376 | 9,000 | 1.8 × 3.2 km |
| 03 | 105 | Middle of Chandi Path | 30.719930 | 76.801200 | 12,876 | 12,500 | 2.5 × 4.4 km |
| 03 | 150 | same as 105 | 30.719930 | 76.801200 | 12,876 | 12,500 | 2.5 × 4.4 km |
| 04 | 0 | **03's last view** | 30.719930 | 76.801200 | 12,876 | 12,500 | 2.5 × 4.4 km |
| 04 | 150 | North of the three sectors' middle | 30.737210 | 76.790830 | 26,376 | 26,000 | 5.2 × 9.2 km |
| 04 | 180 | same as 150 | 30.737210 | 76.790830 | 26,376 | 26,000 | 5.2 × 9.2 km |

**Adjust by eye if needed:**
- **01, frame 108:** the centre, once Sector 16's market street is confirmed. If it is, you can go closer (about 6,400 m
  altitude); then lower 02's frame 108 by the same amount, and 03's frame 0 with it.
- **04, frame 150:** the altitude, if you want the three sectors larger. Below about 21,200 m they touch the frame's sides.

The same numbers are in `KEYFRAMES.csv`.

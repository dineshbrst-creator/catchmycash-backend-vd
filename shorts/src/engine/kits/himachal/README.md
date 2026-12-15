# Kit `himachal` (env.himachal) — Kullu-valley hill town (Manali-like)

CatchMyCash original design, inspired by the *style* of Himachal hill towns: kath-kuni houses (dry stone between deodar-wood
courses, slate roofs, carved balconies), modern guesthouses with coloured tin roofs, prayer flags, a glacial river, deodar forest,
apple orchards and snow peaks. **No copies** of real buildings, temples, hotels or brands: every shop and hotel name is invented, the
temple is an original pagoda design. The milestone town name is a prop setting (`useHimachalMats({town, km})`, default MANALI 2).
MAIN environment of the `himachal` area preset (everyone in a Kullu topi). Demo: `src/videos/04_himachal_showcase`.

## Files
| File | What |
|---|---|
| `himachal.tsx` | `HIM` layout, `BLDS` (buildings), `himGround(x, z)`, `useHimachalMats({town, km})`, `<Himachal m f tod />`, `<Deodar m p h v f />` |
| `himachalData.ts` | `himachalSolids()`: boxes for the checkers (keep in sync with `HIM` / `BLDS`) |

## What is in it
- **Bazaar street** (stone slabs) on a terrace above the river. 8 buildings west → east (`BLDS`): 4 kath-kuni houses (shop below,
  carved balcony with red/yellow bands and roundels, gable of slate facing the street, vertical-plank gable end, finial) and 4
  guesthouses (pastel render, framed windows, steel balconies on two floors, hotel name board, red/blue/green/teal corrugated tin roof).
  Shops: woollens, shawls (striped handloom), café, trekking gear, handicrafts, bakery, spices. Lit interiors behind glass.
- **Street life**: momo stall (gas stove + three-tier aluminium steamer with live steam, plates of momos, "HOT MOMOS" board, tarp),
  apple stall (crates of red/green apples, scale, "KULLU APPLES"), three strings of prayer flags across the street (fluttering),
  black-and-white parapet, yellow-topped milestone.
- **Valley**: 7 m retaining wall, glacial river (turquoise with scrolling foam, boulders with foam rings), a 27 m suspension
  footbridge (plank deck with sag, catenary cables, hangers, prayer flags on both cables), far slope with apple orchards, deodar
  forest and houses; houses stacked up the hill behind the bazaar; a band of hero deodars behind the roofs.
- **Temple** (west end, among giant deodars): rubble plinth with steps, kath-kuni shrine with carved bands and a red door, three
  diminishing roofs of wooden shingles with bells on every corner, cone crown with a brass finial, a red pennant, a board.
- **Peaks**: a 3D ring of mountains (r 105–345 m) from one ground function `himGround`; snow above ~74 m (± noise), rock on steep
  faces, forest and meadows lower; clouds on the flanks; the ring dips along the river axis so the valley continues to the horizon.
- **Fog**: the whole kit is fog-free (`fog = false` on every material); distant terrain, forest and houses carry a baked aerial haze
  instead, so the peaks stay readable past the engine fog (far 120 m) and near/far objects match.

## Layout (`HIM`, metres, y up, camera side +z)
| Thing | Where |
|---|---|
| street (people at y 0) | x −58..42, z −1.6..6.2 |
| buildings | front z −1.6, back z −11; ground floor 2.2 m, upper floors 2.0 m |
| parapet / retaining wall | z 6.2..6.75 (0.66 high, gap at the bridge x 14..16) / down to y −7 |
| river | water y −6.5, z 12..24, flows to +x |
| footbridge | x 15, z 6.75 → 34 (far bank y ≈ 0.35) |
| momo stall / apple stall / milestone | (−5.6, 3.3) / (10.8, 3.6) / (−40, 5.55) |
| temple | (−47, −7), plinth 6.4 m square, steps to z −2.6 |
| hill behind the bazaar | `himGround` rises 0.5 m per m behind z −11 (15.9 m at z −40) |

## Real vs model (real × 0.68; characters 1.4 m)
Typical real sizes (not a survey of a specific place).

| Item | Typical real | Model | Model ÷ 0.68 | Error |
|---|---|---|---|---|
| shop (ground floor) height | 3.0–3.3 m | 2.2 m | 3.24 m | 0 % (in range) |
| upper floor height | 2.8–3.0 m | 2.0 m | 2.94 m | 0 % (in range) |
| shop-house frontage | 6–13 m | 7–9 m | 10.3–13.2 m | 0 % (in range) |
| bazaar street width | 10–15 m | 7.8 m | 11.5 m | 0 % (in range) |
| parapet height | 0.9–1.0 m | 0.66 m | 0.97 m | 0 % |
| kath-kuni wood course / stone course | 0.15 / 0.45 m | 0.12 / 0.38 m (per 1 m tile) | 0.17 / 0.56 m | +15–25 % (reads at a distance) |
| footbridge span / deck width | 30–60 m / 1.2–2 m | 27.25 / 1.3 m | 40 / 1.9 m | in range |
| river width (upper Beas-like) | 20–40 m | 12 m | 17.6 m | −12 % vs low end (keeps both banks in a 9:16 frame) |
| village temple height / plinth | 10–15 m / 8–10 m | 8.6 / 6.4 m | 12.6 / 9.4 m | in range |
| momo steamer Ø | 0.4–0.5 m | 0.34 m | 0.50 m | 0 % |
| stall table height | 0.75 m | 0.72 m (counter rule) | 1.06 m | +40 % by the kit rule (faces must clear counters) |
| milestone (above ground) | 0.5 × 0.75 m | 0.42 × 0.82 m | 0.62 × 1.2 m | +25–60 % (hero prop, readable text) |
| hero deodar height | 30–50 m | 11–17 m | 16–25 m | −50 % (kept lower so crowns fit in frame) |
| far forest deodars | 30–50 m | 9–18 m | 13–26 m | −50 % (same reason) |
| snow peaks: angle above the street | ~15–20° (3 km relief at 10 km) | mean ridge 118 m at r ≈ 250 m (max 159 m) | ~25° | +5–10° (stylised, more dramatic) |

## Use
```tsx
import {useHimachalMats, Himachal, type HimMats} from '../../engine/kits/himachal/himachal';
export const useSetData = () => useHimachalMats({town: 'MANALI', km: 2});
export const SetBefore = ({d, f, tod}) => <Himachal m={d} f={f} tod={tod} />;   // rendered instead of the town
// solids.ts
import {himachalSolids} from '../../engine/kits/himachal/himachalData';
export const SOLIDS = himachalSolids(); export const LOGIC_SOLIDS = SOLIDS.filter((b) => b[2] < 1.0 && b[3] > 0.05);
```
`f` animates the river, steam, flags, temple bells and a slight tree sway. Use it with a video whose `channel.ts` applies a
Himachal channel (or the `himachal` preset) so the cast wears the Kullu topi.

## Camera tips
- The street is only 7.8 m deep: shoot people **along the street** (az 55–90 or −55…−90). At az 0–40 an MS puts the camera over
  the parapet with the wall filling the bottom of the frame.
- The terrain is not in `SOLIDS`: a wide that looks +z (across the valley) from far away lands the camera in the far-bank forest.
  For the valley use a `pt:` subject down the river: `K(t, 'pt:-10,6,18,10', 'FS', 86, 3, 50)` puts the camera over the water
  downstream of the bridge (bridge + flags foreground, river, wall, the bazaar, the temple, the peaks).
- Temple wides: `pt:-47,4,-3.8,4.5` at az ~70 (the prop centre must sit in front of the roof box, or OCCL fires).
- Stall people: the vendor stands behind the table (z −0.4 from the stall centre), customers on the street side.

## Measurements (v1.0, Preview 540×960, Lite light)
| Check | Result |
|---|---|
| gates `04_himachal_showcase` | hard 0, warnings 22 (2 kinds: worker face at the frame edge in the steamer close-up, parson in the temple wide) |
| cloud render v1 | 360 frames, 0 glitch frames |
| motion report v1 | 3 planned cuts (3.4, 6.4, 9.4 s) + 1 POP at 4.7 s (2.3 % of the frame: the vendor's pose change present → talk) |
| sharpness (Laplacian var) / contrast (luma std) | street wide 692 / 46.1 · momo 407 / 53.4 · valley 128 / 37.5 (haze + depth of field) · temple 577 / 40.5 |

## Known limits (v1.0)
- Signs in Latin text only (no Devanagari font in the sandbox).
- No vehicles yet (taxis, buses, bikes would be future objects); no snow on the town (winter variant is a possible v2).
- The river is a straight channel; the far bank and peaks are stylised low-poly.

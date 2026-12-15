# Kit `chandigarh` (env.chandigarh) — Chandigarh sector market, chowk and avenue

CatchMyCash original design, inspired by the *style* of a planned modernist Indian city (board-form concrete, brise-soleil, brick
jali, arcades, roundabouts, flowering avenue trees, the Shivalik hills). **No copies** of real buildings, monuments, shop names,
logos or brands: every shop name is generic and invented, the chowk sculpture is an original design.
Main kit of the `aroundtricity` channel (area: plains / Chandigarh). Demo: `src/channels/aroundtricity/videos/90_chandigarh_showcase`.

## Files
| File | What |
|---|---|
| `chandigarh.tsx` | `CHD` layout, `SHOPS`, `useChandigarhMats({sector})`, `<Chandigarh m f tod />`, `<ChdTree m p kind s v f />` |
| `chandigarhData.ts` | `chandigarhSolids()`: boxes for the checkers (keep in sync with `CHD`) |

## What is in it
- **Market row ("SCO" = shop-cum-office)**: 10 bays × 5.92 m, three storeys, exposed board-form concrete (plank lines, tie holes,
  rain streaks). Upper-floor styles per bay (`SHOPS[i][5]`): 0 deep brise-soleil grid over office windows, 1 honeycomb brick jali,
  2 painted render with windows, chhajja sunshades and an AC unit. Ground floor: arcade on square piers, kota-stone floor, ceiling fans
  (turning), shop glass with lit interiors by kind (sweets, books, tailor, chemist, café, jeweller, phones, bakery), two rolling shutters
  half down, fascia with signboards ("SCO nn" plates). Roof: parapet, black water tanks on stands, mumties, a dish.
- **Plaza**: terracotta/sand paving, square fountain with animated jets, chai cart (thela) with striped umbrella, kettle on a stove with
  steam, glasses of chai, rusk jars; two raised planters with marigolds and a jacaranda / gulmohar; concrete benches; street lights;
  bollards; bins; green sector sign (`sector` prop, default 17). Black-and-yellow painted kerbs.
- **Streets**: market road (edge lines, dashed centre, zebra crossing), far footpath with a hedge and bougainvillea, roundabout (chowk)
  with kerbed island, two marigold rings, an abstract concrete sculpture (three leaning fins + brass sun disc), direction sign;
  the avenue crossing it, lined with **amaltas** (golden shower) both ways; **gulmohar** on the main-road verges; a park with
  **jacaranda**, neem and gulmohar; big neem trees above the roofline; government-style brick houses; painted sky with three bands of
  Shivalik ridges (day and golden).

## Layout (`CHD`, metres, y up, camera side +z)
| Thing | Where |
|---|---|
| market row | x −29.6..29.6, back z −12.5, shop glass z −3.4, piers centred z −1.05, upper facade z −1.0, roof 8.5, parapet 9.2 |
| plaza (people stand at y 0) | x −32..34, z −3.4..9.0 (arcade floor z −3.4..−0.8) |
| market road | z 9.15..15.15 at y −0.14; far footpath z 15.15..17.5; hedge z 19 |
| chowk | centre (46, 12.15), island r 5 (top y 0), ring road r 5..11 |
| avenue | x 43..49, both ways from the chowk |
| furniture | fountain (−12, 4.6), chai cart (9, 3.6), planters x ±22.5 z 5.6, benches, lamps x −27 −15.5 16.5 28 |

## Real vs model (real × 0.68; characters 1.4 m)
Typical real sizes for this kind of building and street (not a survey of a specific place).

| Item | Typical real | Model | Model ÷ 0.68 | Error |
|---|---|---|---|---|
| shop bay width | 8.5–9 m | 5.92 m | 8.71 m | 0 % (in range) |
| ground floor height (with mezzanine) | 4.4 m | 3.0 m | 4.41 m | 0 % |
| upper floor-to-floor | 3.6 m | 2.45 m | 3.60 m | 0 % |
| building height to parapet | 13.5 m | 9.2 m | 13.5 m | 0 % |
| arcade depth | 3.5 m | 2.35 m | 3.46 m | −1 % |
| arcade pier | 0.6–0.7 m square | 0.46 m | 0.68 m | 0 % (in range) |
| two-lane road + shoulders | 9 m | 6.0 m | 8.8 m | −2 % |
| kerb height above road | 0.15–0.25 m | 0.14 m | 0.21 m | 0 % (in range) |
| roundabout island radius | 7–8 m | 5.0 m | 7.35 m | 0 % (in range) |
| chai cart length | 1.8–2.4 m | 1.8 m | 2.65 m | +10 % (reads better in 9:16) |
| kettle diameter | 0.25 m | 0.21 m | 0.31 m | +24 % (hero prop, read at MCU) |
| water tank (1000 L) Ø | 1.1 m | 0.9 m | 1.32 m | +20 % (reads on the skyline) |
| amaltas height (scale 1; avenue uses 1.05–1.25) | 10–12 m | 7.5 m (7.9–9.4) | 11.0 m (11.6–13.8) | 0 % (avenue +5…+15 %) |
| gulmohar height / crown spread | 8–12 m / 10–15 m | 4.65 m / 7.5–8.0 m | 6.8 m / 11–11.7 m | −15 % height (kept low so the umbrella crown is in frame) / in range |
| neem height | 10–15 m | 7.8–7.9 m (×1.45–1.85 behind the block) | 11.5 m | in range |

## Use
```tsx
import {useChandigarhMats, Chandigarh, type ChdMats} from '../../../../engine/kits/chandigarh/chandigarh';
export const useSetData = () => useChandigarhMats({sector: 17});
export const SetBefore = ({d, f, tod}) => <Chandigarh m={d} f={f} tod={tod} />;   // rendered instead of the town
// solids.ts
import {chandigarhSolids} from '../../../../engine/kits/chandigarh/chandigarhData';
export const SOLIDS = chandigarhSolids(); export const LOGIC_SOLIDS = SOLIDS.filter((b) => b[2] < 1.0 && b[3] > 0.05);
```
`f` animates the fans, fountain jets, chai steam and a slight tree sway. `tod` 'day' | 'golden' switches the painted sky.

## Camera tips
- Arcade shots: walk people **between** piers (pier x = −29.6 + k·5.92) and keep the camera on the side they walk toward, else OCCL.
- Wide establishing: camera on the far side of the road (z ≈ 25) at el ≈ 6, the hedge becomes a soft foreground layer.
- Chowk: stand people on the island between the plinth and the marigolds (r 2.5–3.3) and look away from the sculpture.
- The road is at y −0.14: people stand on the plaza, footpaths or island (y 0), not on the road (FLOOR gate).

## Known limits (v1.0)
- Signs are Latin text only (the sandbox has no Gurmukhi/Devanagari font).
- No moving traffic yet (auto-rickshaw / scooter / car objects are future assets).
- Interior of the shops is a painted backdrop, not walkable.

## Measurements (v1.0, Preview 540×960, Lite light)
| Check | Result |
|---|---|
| gates `aroundtricity/90_chandigarh_showcase` | hard 0, warnings 0 |
| cloud render v1 / v2 | 360 frames, 0 glitch frames each (v1 → v2: the chowk pull-back no longer passes through the sculpture) |
| motion report v2 | 3 notes = the 3 planned cuts (3.2 s, 6.2 s, 9.0 s), no POP |
| sharpness (Laplacian variance) / contrast (luma std) | establishing 452 / 45.3 · chai 474 / 53.7 · avenue end 192 / 40.9 (soft: haze + depth of field) |

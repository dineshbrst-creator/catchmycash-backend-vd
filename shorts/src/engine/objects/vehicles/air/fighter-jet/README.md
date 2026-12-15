# obj.fighter-jet — the "Kestrel" (v1.2)

An **original** single-seat, single-engine light multirole jet (CatchMyCash design). No real aircraft is copied. The emblem
(hexagon badge, kestrel-wing chevron), the fin flash, the side number and the name are invented. There are no national insignia,
real liveries or third-party marks. The "RESCUE" arrow is a generic safety stencil.

Files: `fighterJet.tsx` (component + `useFighterJetMats`), `fighterJetData.ts` (numbers, pose maths, checker solids; no React, so
`stage.ts` can import it). Demo: `src/channels/widecreators/videos/90_fighter_jet_showcase`.

## Use
```tsx
import {useFighterJetMats, FighterJet} from '.../objects/vehicles/air/fighter-jet/fighterJet';
import {jetWorld, fighterJetSolids, JET} from '.../objects/vehicles/air/fighter-jet/fighterJetData';
const m = useFighterJetMats({num: '07'});            // side number / tail code
<FighterJet m={m} j={{p: [2, 0, 4], f, gear: 1, ab: 0, canopy: 1, ladder: true, pilot: {wave: 1}}} />
```
| prop | meaning |
|---|---|
| `p`, `yaw`, `pitch`, `roll` | pose. `p` = ground point under the main wheels; yaw 0 = nose to −x; pitch + = nose up about the main wheels; roll + = port (+z) wing down |
| `f` | frame: flame flicker, beacon flash, wave |
| `gear` | 1 down … 0 up. Legs fold **forward** into the belly; the doors open first and shut last |
| `ab` | 0 off · 0.05–0.35 hot nozzle glow (military power) · 0.35–1 afterburner (flame, blue-violet halo, white core, 4 shock diamonds), growing with `ab` |
| `canopy` | 0 closed … 1 open (one-piece bubble, hinged at the rear, 48°) |
| `roll_m` | metres rolled (wheel spin) |
| `flap`, `ctl {pitch, roll, yaw}` | flaperons down; tailplanes / flaperons / rudder −1…1 |
| `missiles` | wing-tip + under-wing missiles (default on) |
| `ladder` | yellow boarding ladder on the port side (parked only) |
| `pilot {look, wave, on}` | head yaw (rad), raised waving arm 0…1 (needs an open canopy), pilot on/off |
| `burnLight` | 0…1 scale of the orange afterburner point light on the ground and on nearby objects (default 1; use 0 for a second, parked jet) |
| `lights` | red port / green starboard / white tail lights + belly beacon (default on) |

**Vapour trails (v1.1):** `<VapourTrail m={m} pts={[...]} w={0.16} o={0.8} />` draws a tapered, fading tube through world points
(newest first). Feed it `jetWorld(jetAt(f - k * 1.4), JET.tips[side])` for k = 0…25 to get wing-tip trails (see `tipTrail` in the demo's `stage.ts`).

Helpers: `jetWorld(pose, localPoint)` gives a world point of a posed jet (for camera props and gazes), e.g. `JET.cockpit` and `JET.nozzle`.
`fighterJetSolids(p, yaw 0|π, ladder)` gives the checker boxes of a **parked** jet. A moving jet is a story concern: keep the camera off its path.

**Camera on a moving jet:** the engine supports *moving props*. A stage can return `props: {name: [centre, half-size]}`, and that
name overrides `PROPS` frame by frame. Put the centre just outside the parked solids, e.g. `jetWorld(jet, [-1, 1.5, 0.95])`, or
OCCL fails.

## Real vs model (real × 0.68)
Reference class: a light single-engine fighter, 15.0 m long, 9.6 m span (with tip missiles), 4.9 m tall.

| measure | real | × 0.68 | model | diff |
|---|---|---|---|---|
| length (nose tip → nozzle exit; pitot +0.3) | 15.0 m | 10.20 | 10.26 | +0.6 % |
| span over wing-tip rails / over tip missiles | 9.6 m (missiles) | 6.53 | 6.63 / 6.84 | +1.5 % / +4.7 % |
| height (ground → fin tip, gear down) | 4.9 m | 3.33 | 3.33 | 0 % |
| main wheel diameter | 0.69 m | 0.47 | 0.47 | 0 % |
| nose wheel diameter | 0.46 m | 0.31 | 0.32 | +3 % |
| wheelbase / main track | 5.4 / 3.1 m | 3.67 / 2.11 | 3.70 / 2.10 | +1 % / −0.5 % |
| canopy length | 2.9 m | 1.97 | 1.96 | −0.5 % |
| missile length | 2.9 m | 1.97 | 1.97 | 0 % |
| fuselage centre line above the ground | 1.85 m | 1.26 | 1.25 | −1 % |

Ground clearance at the take-off attitude: the ventral fins touch at about 10°, so keep `pitch` ≤ `JET.maxPitch` (0.16 rad) on the ground.

## Build notes
- **Hull:** lofted superellipse sections (cubic-resampled, so there are no kinks). The skin is one 4096 × 1024 canvas (≈ 400 px/m):
  - counter-shaded greys;
  - anti-glare panel and radome;
  - panel lines, hatches and rivets;
  - side number on both sides (the starboard one is painted rotated, so it reads from −z).
- **Glass and flame** don't write depth, so they get no ink outline. The canopy sill and rear bow give the canopy its outline.
- **No internal state and no `Math.random()`:** flicker and beacon come from `f`.
- **Particles:** the flame grows with `ab` (no pop). Ramp `ab` over 10 frames or more.
- **Known limits:**
  - one livery (grey);
  - wing-tip vapour trails only (no engine smoke; the demo adds runway dust itself);
  - the pilot's face is hidden by the dark visor (by design);
  - the stowed main wheels can show slightly under the intakes in a close belly view.

## Changes
- **v1.1 (jet demo v2):**
  - cooler, deeper counter-shading (`#b4c2d2` belly → `#68788e` spine) with 90 random panel-tone patches; skin gloss 1.0;
  - a longer afterburner (5 shock diamonds), an additive glow sprite and an always-mounted orange point light (`burnLight`);
  - `VapourTrail` component and `JET.tips` (local wing-tip points).
- **v1.0:** first release.
- **v1.2 (widecreators/01_jet_landed_itself):** additive, defaults unchanged (other videos render the same).
  - `canopyOff: true` stops drawing the canopy (it was jettisoned).
  - `seat: false` removes the ejection seat, and the pilot with it (the jet is empty).
  - `<JetCanopy m={m} />` draws the canopy alone for a flying, jettisoned canopy. Its centre is at the group origin, in the
    jet's body axes; place it at `jetWorld(pose, JET_CANOPY)` and tumble it.

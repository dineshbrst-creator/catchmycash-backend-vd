# Environment & prop bank — CatchMyCash edition
Reference code: `code/src/engine/kits/`. All sets are low-poly 3D with flat toon materials, procedural canvas textures (`code/src/engine/look/draw.ts`) and dark ink outlines.

## 1 · Corner market, 1930s (`kits/grocery/store.tsx`)
- Interior: striped wallpaper, wooden shelves full of cans/boxes/jars with labels, checkerboard tile floor (teal/cream), counter with cash register, pendant lamps, wall calendar ("DAY 1/2/3"), price tags, chalkboard, sacks (burlap), barrels, display window with the street behind.
- Front: deep-teal frontage, striped awning, big "MARKET · FRESH · FAIR · FRIENDLY" sign, valance, door, display windows, "MAIN STREET · EST. 1921" board.
- Ads: COFFEE dark roast, HOT BREAD, CASH ONLY, ICE COLD POP 5¢, OATS · BEANS, TEA.
- Props: **shopping cart** (`Cart`), wicker baskets with fruit, coins, light bulb ("idea"), workshop pegboard with tools, folding chair → cart build sequence, clock.

## 2 · 1930s downtown street (`kits/downtown/town.tsx`, `townData.ts`, `street.tsx`)
- A full block, both sides: 28 shop fronts with generic names — bakery, hardware, barber, five & dime, BIJOU cinema, tailor, HOTEL GRAND / HOTEL ROYAL, CITIZENS BANK, THE DAILY HERALD, drug store, shoes, cafe, diner, laundry, books, music, toys, florist, insurance, garage… A story can rename any sign before the first render (see `02_ritty_register/set.tsx`, which turns the block into 1879).
- Street: asphalt lanes, sidewalks, curbs, parking lanes, cross streets, end towers. Street furniture: lamp posts, fire hydrants, mailbox, bins, a street clock (`StreetClock`).
- **Cars** (`Car`) and **parking meters** (`Meter`) + extras.

## 3 · Saloon kit, 1870s–1900s (`kits/saloon/saloon.tsx`, layout data `saloonData.ts`) — built for CatchMyCash
- **Saloon interior** (x −4..4, z −10..4): wood floor, wallpaper, pressed-tin ceiling, green pendant lamps, back bar with mirror and bottle shelves, "RITTY'S" sign, long bar (0.72 m) with brass foot rail and taps, round tables + chairs, night windows, wall clock, DAYTON plaque, calendar.
- **Street front** (`Front`, at z 4.12): brick facade, bat-wing doors, lanterns, "RITTY'S SALOON" sign; `ncr` variant = stone show-room front with a big company sign.
- **Workshop** (x 12, z −12): pegboard, bench, work table, prototype states (falls apart / smokes / works).
- **Steamship engine room** (x −12, z −12): riveted walls, turning propeller shaft, boiler glow, pipes, gauges, the **revolution counter** (needle + live digit drums).
- **Steamship deck at sea** (x −11, z 12; rendered instead of the town): deck, rails, deckhouse, funnel with smoke, lifeboat, sea + golden sky.
- **Hero prop: the Incorruptible Cashier** (`Cashier`): wooden cabinet, 5 brass keys that press, a big customer dial with a needle, pop-up amount tabs (5¢ 10¢ 25¢ 50¢ $1), bell that rings, name plate.
- Small props: cigar-box till, coins, papers, idea bulb, smoke puffs.

## 4 · Rail kit — steam train + countryside station (`kits/rail/rail.tsx`, solids `railData.ts`) — built for CatchMyCash
Demo: `src/videos/03_rail_showcase` (10.5 s; v1 golden hour, v2 day = crisper). Rendered **instead of** the town (own sky, grass, hills).
- **Train** `<Train m t={{x, f, xAt, coaches, bell, bob}} />` — front at `x`, faces −x, runs on the track at `RAIL.z` (3.0), rail top `RAIL.y` (−0.3).
  4-4-0 style loco: balloon stack with live smoke (`xAt(frame)` = the train's x over time, so the smoke trails right), box headlamp with
  number plates, brass bell (swings when `bell`), brass steam dome + sand dome + whistle + bands + handrails, smokebox door with number,
  red spoked drivers under red splashers, live crank pins, side rods, main rods + crossheads (all follow `x`), leading truck, fanned red cowcatcher,
  cab with gold-lined number panels and round spectacle windows; coal tender with lettering; N clerestory coaches (lettered letterboard,
  10 arched windows lit from inside with passenger silhouettes, end platforms with brass rails, trucks, truss rods, red tail lamps on the last).
  Lengths: loco 6.2 m (+0.6 m pilot), tender 6.45..10.45, coach 10.2 m + 0.5 gap → `trainLength(n)`, `coachX(i)`, `LOCO`.
  **v2 = real proportions**: a real 1870s American 4-4-0 scaled ×0.68 (characters 1.4 m). Error vs real, v1 → v2:
  gauge +64% → 0%, boiler Ø +35% → +1%, body width +34% → +4%, coach length −32% → −1%, tender −28% → −4%,
  driver spacing −23% → −1%, driver Ø +6% → +1%, stack top +7% → 0%. Splashers are thin fenders (v1 bug: full red half-discs).
  Rails with head/web/foot + tie plates, 1.8 m ties every 0.42 m; 2× texture resolution (wheels 512, coach sides 2048).
- `<Steam m f f0 at dir />` white bursts (drain cocks, whistle). `useRailMats({name, num, station})` sets the lettering.
- **Station** `<Station m f tod signal />`: low near platform x −22..22, z 4.45..10.5 (people stand at y 0); canopy with scalloped valance,
  hanging double clock, benches, flower barrels, gas lamps, baggage cart with trunks, milk churns, nameboard (layout in `PLAT`);
  far platform + depot (board-and-batten, bay window, TICKETS, hip roof with deep eaves, lantern, chimney); water tower with spout;
  semaphore signal (`signal` = arm angle, −0.7 = clear); telegraph line; barn, wind pump, fence; ~90 trees; rolling hills; painted sky + mountains.
- Scale: loco is ~2.2× a character's height (stack top y 2.82); the platform edge hides the lower third of the wheels (low 19th-century platform).
- Camera tips: the parked train is not in `SOLIDS` (props sit inside it); frame it with `prop:` boxes at its stop position; keep the camera
  on the platform side (z > 4.5); long trains need a 3/4 angle in 9:16 (a side-on full train pushes the camera 60 m out).

## 5 · Chandigarh kit — sector market, chowk + amaltas avenue (`kits/chandigarh/chandigarh.tsx`, solids `chandigarhData.ts`) — built for CatchMyCash
MAIN kit of `aroundtricity` (plains). Demo: `src/channels/aroundtricity/videos/90_chandigarh_showcase` (12 s). Rendered **instead of** the town
(own sky with Shivalik ridges, grass, trees). Full details + real-vs-model table: `code/src/engine/kits/chandigarh/README.md`.
- **Market row** (`CHD`, `SHOPS`): 10 "SCO" bays × 5.92 m, three storeys of board-form concrete; upper floors in 3 styles (brise-soleil grid,
  brick jali, painted with chhajjas + AC); arcade on piers (z −1.05) with turning ceiling fans and kota floor; lit shop interiors by kind;
  invented shop signboards (MOTI SWEETS, CITY BOOK DEPOT, … `SHOPS`); roof tanks, mumties, a dish.
- **Plaza** (people at y 0, x −32..34, z −3.4..9): fountain with jets, chai cart + striped umbrella + steaming kettle, planters with marigolds,
  benches, lamps, bollards, bins, green `SECTOR nn` sign (`useChandigarhMats({sector})`), black-yellow kerbs.
- **Streets**: market road z 9.15..15.15 (y −0.14, zebra at x ≈ 3), far footpath + hedge with bougainvillea; chowk at (46, 12.15) island r 5 with
  marigold rings + original fin sculpture with a brass sun disc; amaltas avenue x 43..49; gulmohar verges; jacaranda park west; brick houses.
- `<ChdTree m p kind='amaltas'|'gulmohar'|'jacaranda'|'neem' s v f />` reusable flowering trees (merged geometry, slight sway).
- Camera tips: walk people between piers in the arcade (else OCCL); establishing from z ≈ 25, el ≈ 6; chowk people at r 2.5–3.3 on the island.

## 6 · Himachal kit — Kullu-valley hill town, river + footbridge, pagoda temple, 3D snow peaks (`kits/himachal/himachal.tsx`, solids `himachalData.ts`) — built for CatchMyCash
MAIN environment of the `himachal` area (Kullu topi cast). Demo: `src/videos/04_himachal_showcase` (12 s). Rendered **instead of** the town.
Full details + real-vs-model table: `code/src/engine/kits/himachal/README.md`.
- **Bazaar** (`HIM`, `BLDS`): stone-slab street x −58..42, z −1.6..6.2 (people at y 0); 4 kath-kuni houses (stone + deodar courses, carved
  balconies, slate gables) and 4 guesthouses (pastel render, steel balconies, coloured tin roofs, invented hotel names); lit shops.
- **Street life**: momo stall with a steaming 3-tier steamer, apple stall, prayer flags across the street, parapet + milestone (`useHimachalMats({town, km})`).
- **Valley**: retaining wall, glacial river with rapids + boulders, 27 m suspension footbridge with prayer flags, orchards, forest, hill houses.
- **Temple** at (−47, −7): original 3-roof pagoda with bells, among hero deodars (`<Deodar m p h v f />` is reusable).
- **Peaks**: 3D mountain ring from `himGround(x, z)` with snow, rock, forest and baked aerial haze; the whole kit is fog-free.
- Camera tips: shoot people along the street (az 55–90); valley = `pt:-10,6,18,10` FS az 86 el 3; the terrain is not a solid.

## 7 · Objects: fighter jet "Kestrel" (`objects/vehicles/air/fighter-jet/fighterJet.tsx`, numbers + solids `fighterJetData.ts`), built for CatchMyCash
Global object (MAIN in widecreators). Demo: `src/channels/widecreators/videos/90_fighter_jet_showcase` (v4: 13.4 s, natural daylight, procedural sky + lit hill ridges in `backdrop.tsx` with day and golden palettes, mown grass with stripes), with a small original
airbase set inside the video folder (`airfield.tsx`: apron, arched hangar, tower, runway, windsock, farmland, hills). Promote that set
to `kits/airbase` when a second video needs it. Full props + real-vs-model table: `code/src/engine/objects/vehicles/air/fighter-jet/README.md`.
- 10.3 × 6.6 × 3.3 m (real 15 × 9.6 × 4.9 m × 0.68); nose to −x; origin = ground under the main wheels.
- Animated props:
  - `gear` (folds forward, doors follow);
  - `ab` (nozzle glow, then afterburner flame + shock diamonds, glow sprite and an orange ground light; `burnLight` 0 for a parked jet);
  - `canopy` (opens 48°);
  - `pilot {look, wave}`;
  - `ctl`, `flap`;
  - `roll_m` (wheel spin);
  - `missiles`, `ladder`, `lights`.
- v1.1: `<VapourTrail m pts w o />` draws wing-tip trails through `jetWorld(pastPose, JET.tips[side])` points (newest first).
- Poses: `jetWorld(pose, local)` for camera props; `fighterJetSolids(p, yaw, ladder)` for a parked jet. Moving jet = moving prop in `stage.props`.

## Palette (base, flat — not the premium light/grade)
| use | colours |
|---|---|
| ink (all outlines) | `#241726` |
| faces | `#fdf9f6` |
| warm oranges / reds | `#d0532f` `#c8432a` `#b2391f` `#f2992a` `#f2b234` `#e0a030` |
| teals / blues | `#2f6f73` `#3f9a8c` `#28505e` `#2a5f9a` `#3f7a9a` `#2f4f6a` |
| creams / neutrals | `#f4ead6` `#f2e3c0` `#fbf3e0` `#e8d8b0` `#efe0c0` |
| browns / wood | `#7a3b22` `#8a5a32` `#6b5240` `#4a2418` |
Rule: orange/warm vs teal/blue complementary scheme; medium brightness; never crushed blacks; the main story object is the most detailed and brightest thing.

## Make your own (new sets / objects)
Build a new kit in `code/src/engine/kits/<name>/` in the same style (flat `lookToon` materials, canvas textures, chunky shapes, ink outlines
come for free), give it its own place in the world (no two sets overlap; keep at least ~10 m in front of an interior free for the camera),
and list its walls/furniture as boxes in a `<name>Data.ts` so the checkers know them (see `saloonData.ts`).

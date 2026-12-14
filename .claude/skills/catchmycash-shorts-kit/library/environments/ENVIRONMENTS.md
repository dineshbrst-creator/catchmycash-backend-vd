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

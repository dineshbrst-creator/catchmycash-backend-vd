# Map-based geography shorts: research (2026-12-16, C2.1; refreshed 2026-12-19, C3.3)

The owner asked: how do we make map videos like the channel `thetopquest` (Instagram; also YouTube @theTopQuest,
"videos about Geography, Geopolitics and Maps"), at the same quality.

**Sources:**
- 3 of their Reels that the owner uploaded (A 85.7 s, B 70.7 s, C 108.7 s), measured with `shorts/src/engine/tools/sheet.py`
  and ffmpeg (ebur128);
- the cover image and 4 auto-frames of each of 16 of their latest YouTube Shorts.

Instagram is blocked from the sandbox. YouTube video pages ask for sign-in, so only the public thumbnails were read. **No
frames of theirs are stored in this repo**, because it is public.

## 1. What they make (measured)

| Item | Measured |
|---|---|
| Delivered file (Instagram) | 720×1280, 30 fps, H.264 1.8–2.5 Mbps, AAC 48 kHz. Instagram re-encodes, so the master is probably 1080×1920. |
| Length | 70.7 / 85.7 / 108.7 s (titles of the form "60 Seconds of…" also exist) |
| Loudness | −14.3 LUFS on all three, LRA 2.0–2.5 LU: voice and music bed, heavily compressed. Our `mix.py` target is −14 LUFS. |
| Hard cuts | A: **0** in 86 s (one continuous satellite camera). B: 13 cut frames in 4 clusters (whip transitions to a flat map and back). C: 4. |
| Hook | 0.0 s wide view (continent or state) → zoom to the place by about 1.0 s, with a pin drop → stacked 3-colour title at about 2.0 s ("Richest / Island in / The U.S."). |
| Captions | 1–3 words at a time, white bold rounded sans with a soft shadow, fixed at about 70 % of the height, word-synced to the voice. |

**The visual grammar** (from the frames):
1. **Base:** Google-Earth-style satellite imagery, sharp down to houses, with a blue bathymetry ocean at world scale. The camera
   pans and zooms continuously, sometimes with a low tilt over 3D terrain and buildings.
2. **Region highlight:** a polygon traced along real boundaries, filled with saturated red, purple, blue, yellow or green at
   about 60–70 % opacity. It has a thin lighter stroke, a soft outer glow, a slight drop shadow, and the map dims outside it.
   It animates in by a wipe or trace.
3. **Sub-features:** each gets its own colour and a small white label (a beach as a yellow line, a golf course in green, a
   marina in yellow, tennis courts in blue).
4. **Big titles:** 2–3 stacked lines, very heavy font, mixed colours (red / white / yellow-orange gradient), a drop shadow,
   and a pop-scale entrance. A red strike-through marks negations ("not in ~~Las Vegas~~").
5. **Numbers:** a yellow price tag chip ("$9.5 Million"), counting numbers ("89 Ac." counts up to "203 Ac."), and a 3D year
   ("2025", "1849").
6. **Icons:** flat white pictograms (people, CEO, building), 3D-style objects (golf cart, sports car, money stacks, gold bars),
   a 3D cartoon explorer character, old photos as tilted print cards, portrait bubbles with leader lines, and map shapes with
   eyes.
7. **Map-style switches:** satellite ↔ a flat colour map (an orange California, a purple California), whip transitions, state
   mosaics, dotted routes, globe insets, and 2–3 stacked split panels.
8. **Topics:** "richest / largest / strangest place in the U.S.", border oddities, "X vs Y: what's the difference?", and "why
   is…" geopolitics.

How they make it is **inferred, not confirmed**: most likely Google Earth Studio (camera + imagery) with After Effects
overlays (the GEOlayers plugin or hand-traced masks).

## 2. Can we match it "without losing 1 % quality"?

- **The format:** yes. Every element above can be built in our stack (Remotion + code), and our renders are 1080×1920, sharper
  than their 720p delivery.
- **Copying their videos one-for-one** (their scripts, voice, character or graphics): no. That is copyright infringement, it
  trips Instagram and YouTube "unoriginal / reused content" rules, and the project rule is original designs only. We make the
  **same format with our own stories**.
- **The one limit is imagery sharpness.** Their block-level crispness comes from Google's high-resolution imagery.
  - **Free open data:** Sentinel-2 is 10 m/px, which is too soft for a street-level zoom. NASA Blue Marble works only for
    world views.
  - **Google Earth Studio:** free, the same imagery. Online video for education or entertainment needs no permission, but on-screen
    "Google Earth" plus provider attribution is mandatory (stamped on every frame); promotional videos need approval; there is
    no licence without attribution. It is a browser app that needs a Google sign-in, so it runs on the owner's computer, not
    in the cloud sandbox.
  - **Satellite tiles inside Remotion** (Mapbox Satellite, or MapLibre with an imagery provider): fully automated in the
    cloud render. It needs an account, an API key (network secret), the host added to the environment, and attribution per the
    provider's terms.

## 3. Proposed build: a `map` kit (global)

1. **Map layer:** a Remotion composition renders satellite tiles with MapLibre/Mapbox GL. The camera (centre, zoom, bearing,
   pitch) is driven by the frame number, and rendering waits until every tile is loaded (`delayRender`), so there is no grey frame.
2. **Boundaries:** Natural Earth (public domain) for countries and states, US Census TIGER (public domain) for US places, and
   OpenStreetMap (ODbL, attribution) for islands, parks, malls and the like. Turf.js handles trace, area and centroid.
3. **Overlay layer:** glow fill, stroke, outer dim, trace-in, pins, labels and dotted routes, all projected with the same camera.
4. **Text:** word captions from the ElevenLabs timestamps we already use (`words.json`), plus title-slam, strike-through,
   counter and price-chip components.
5. **Icons:** our own original icon set (no Apple or other emoji art, no third-party logos).
6. **Sound:** the existing `mix.py` at −14 LUFS (matches their −14.3).
7. **Checks:** a tile-loaded gate, a caption-safe zone, and same-moment numbers against a reference.

**Owner decision needed first:** the imagery source (Google Earth Studio on the owner's computer, or a tile provider with an
API key for full automation in the cloud).

## 4. What goes viral for them (C2.3, 48 latest YouTube Shorts, views on 2026-12-16)

The median is about 78k views. Only 4 of 48 passed 1M views:

| Views | Title | Pattern |
|---|---|---|
| 10M | New York, NYC, Manhattan & Long Island: What's the Difference? | **"A, B & C: what's the difference?"** |
| 2.8M | The World's Longest Continuous Bridge Over Water | **Record-breaking structure** |
| 2.7M | Inside One of America's Largest Private Mansions | **Wealth seen from above** |
| 1.4M | The Mansion Where Airplanes Taxi to the Front Door | Wealth seen from above |
| 326k | Why Are There Two Congos? | **"Why are there two / why is X weird?"** |
| 307k | The Deepest Lake in the United States | Record |
| 285k | 114 Days Around the World for Around $18,400? | **A surprising money number** |
| 203k | The Shortest State Borders in the U.S. | Border oddity |
| 171k | 5 U.S. Towns Where You Can Still Get Free Land | Money |

The weakest were person stories (micronation 4.3k), attraction lists (aquariums 12k), malls (14k–26k) and "why is the West
empty" (14k).

## 5. Topic shortlist (ours, original; facts to be checked before scripting)

| # | Topic | Pattern | Channel fit |
|---|---|---|---|
| 1 | Chandigarh, Mohali, Panchkula & "Tricity": what's the difference? | difference | aroundtricity |
| 2 | Delhi, New Delhi & NCR: what's the difference? | difference | global / India |
| 3 | Chenab Bridge: the world's highest railway bridge | record | widecreators |
| 4 | Atal Tunnel: the tunnel that saves hours on the way to Lahaul | record | Himachal |
| 5 | The country inside a country inside a country (the Cooch Behar enclaves, exchanged in 2015) | why weird | widecreators |
| 6 | Why does Puducherry have pieces in 3 different states? | why weird | widecreators |
| 7 | India's "Chicken's Neck": the ~20 km strip that holds the North-East | geopolitics | widecreators |
| 8 | Madhapar: the village called the richest in Asia | wealth | widecreators |
| 9 | Why does Chandigarh belong to no state, yet is the capital of two? | why weird | aroundtricity |
| 10 | Why outsiders can't simply buy land in Himachal (Section 118) | money | Himachal |

## 6. Workflow with Google Earth Studio

1. **Claude** fact-checks, writes the script (`PSYCH.md` beats), makes the ElevenLabs voice (`words.json`) and plans the camera
   path. Claude then writes a Google Earth Studio project file (`.esp`) with every camera key timed to the words.
2. **Owner** (Chrome on a computer, about 10 minutes):
   - open earth.google.com/studio with a Google account;
   - File → Import the `.esp`;
   - Render at 1080×1920, 30 fps, attribution on, with **3D tracking data** exported;
   - upload the zip (to the chat, or to Google Drive for the Drive connector; or connect the computer through Remote Control).
3. **Claude** lays the overlays on the frames, locked to the tracking data (polygons, pins, titles, captions, icons). It
   renders with `cloud_render.sh`, mixes at −14 LUFS and delivers `_v1`.

## 7. USA topic shortlist (C2.4; ours, chosen not to repeat their 48 titles; facts to be checked before scripting)

| # | Topic | Pattern (their best) |
|---|---|---|
| 1 | Washington, Washington D.C. & Washington State: what's the difference? | difference (10M) |
| 2 | Las Vegas, the Strip & "Paradise": the Strip is mostly not in Las Vegas city | difference (10M) |
| 3 | Kansas City, Missouri vs Kansas City, Kansas: two cities, one name, one state line | difference (10M) |
| 4 | Los Angeles, LA County & Hollywood: what's the difference? | difference (10M) |
| 5 | Indian Creek Island: the "billionaire bunker" with a few dozen homes and its own police | wealth (2.7M) |
| 6 | The Overseas Highway: 113 miles of road over the ocean to Key West | record (2.8M) |
| 7 | Chesapeake Bay Bridge-Tunnel: the highway that dives under the sea | record (2.8M) |
| 8 | Why does Delaware have a perfect circle for a border? (Twelve-Mile Circle) | border (203k) |
| 9 | The Kentucky Bend: the piece of Kentucky you can't drive to from Kentucky | why weird (326k) |
| 10 | Big & Little Diomede: the US and Russia about 2.4 miles apart, a day apart in time | why weird (326k) |
| 11 | Whittier, Alaska: the town where almost everyone lives in one building | weird place |
| 12 | The Oklahoma Panhandle: why it was once "No Man's Land" | why weird (326k) |

## 8. Chandigarh / Tricity topic shortlist (C2.7, channel aroundtricity; ours, original)

Patterns are those of their best Shorts (§4). Fact status: ✓ checked in C2.7 · ✱ to check before scripting.

| # | Topic | Pattern | Facts |
|---|---|---|---|
| 1 | **Chandigarh, Mohali, Panchkula & "Tricity": what's the difference?** Three cities, three governments: a Union Territory, Punjab and Haryana, with borders you can see from above | difference (10M) | ✱ borders to trace on the footage |
| 2 | The airport on an Air Force base: runway in Chandigarh, terminal in Punjab (Jhiurheri, Mohali) | why weird | ✱ sources disagree on where the runway is (Wikipedia: the whole site in Mohali) |
| 3 | Why Chandigarh had no Sector 13 for over 50 years, and how it finally got one (Manimajra, 2020) | why weird | ✓ Tribune / Daily Pioneer; the "unlucky 13" reason is disputed, so say "the story goes" |
| 4 | The city named after a temple in another state: Chandi Mandir, Panchkula (Haryana) | why weird | ✓ Wikipedia (Chandi Mandir, Chandigarh) |
| 5 | Why does Chandigarh belong to no state, yet is the capital of two? | why weird (326k) | ✱ |
| 6 | A city drawn as a human body: the Capitol Complex is the head, Sector 17 the heart, the parks the lungs, the V-roads the arteries | seen from above | ✱ |
| 7 | The grid you can see from space: sectors of about 800 × 1,200 m, numbered, not named | record / seen from above | ✱ sector size |
| 8 | Sukhna Lake: a lake that did not exist before 1958 (a dammed seasonal stream) | record | ✱ |
| 9 | The Capitol Complex: a UNESCO World Heritage site (2016) in the middle of the city | record | ✱ |
| 10 | Planned for 5 lakh people, home to over 10 lakh: why the city spilled into Mohali, Panchkula, Zirakpur and New Chandigarh | money / growth | ✱ census numbers |

Recommended first: **#1** (their 10M pattern, and it is the channel's own name). One Earth Studio project covers all three
cities; the overlays are three coloured regions on the real borders.

## 9. Refresh: all 143 of their Shorts ranked by views (C3.3, 2026-12-19)

**Method.** YouTube's "Popular" sort on `@theTopQuest/shorts`, read through the public browse endpoint (no sign-in). That gave
143 Shorts with view counts on 2026-12-19. §4 had only the latest 48.

**Overall.** Median 47k views; 8 Shorts passed 1M; 48 passed 100k.

| Views | Title (theirs) | Pattern |
|---|---|---|
| 10M | New York, NYC, Manhattan & Long Island: What's the Difference? | difference |
| **4.1M** | **The Land That Nobody Owns** | **land nobody owns** (new in this refresh) |
| 3.0M | The World's Longest Continuous Bridge Over Water | record |
| 2.7M | Inside One of America's Largest Private Mansions | wealth |
| 1.7M | Longest Continuous Bridge Over Water (a second cut) | record |
| 1.4M | The Mansion Where Airplanes Taxi to the Front Door | wealth |
| 1.3M | America's Richest Beach Town | wealth |
| 1.2M | The Richest Place in America | wealth |
| 988k | The Largest Outlet Mall in America | record |
| 798k | Country Where word "War" is Banned | country fact |
| 781k | The Loneliest City in the World | record |
| 563k | Why Australia's North Is Almost Empty | why |
| 556k | The USA & Russia are Closer than Most People Think | border |
| 417k | Shortest Borders Between U.S. States | border |
| 401k | A Man Created His Own Country in His Backyard | land nobody owns |
| 359k | How U.S. Interstate Numbers Really Work | how it works |

**Median by pattern** (keyword match on the titles; a title can count in two patterns):

| Pattern | n | Median | Best |
|---|---|---|---|
| Borders | 5 | **178k** | 556k |
| Record (longest / largest / deepest…) | 18 | **147k** | 3.0M |
| Land nobody owns / own country / free land | 7 | **147k** | 4.1M |
| Route / walk / cruise | 12 | 142k | 356k |
| Wealth seen from above | 11 | 83k | 2.7M |
| Why / strange | 25 | 47k | 563k |
| Countries lists | 18 | 39k | 798k |
| Difference / explained | 5 | 35k | 10M |

**What the numbers say:**
1. "What's the difference?" is a lottery. It has one 10M hit, but its median is 35k (UAE 58k, Netherlands/Holland 35k).
2. The most reliable patterns are borders, records and land that nobody owns (medians 147k–178k).
3. Country lists and broad "why is…" titles are the weakest (39k–47k).
4. Topics they have made since our earlier lists (don't make these):
   - Big & Little Diomede (§7 #10): "The USA & Russia are Closer than Most People Think", 556k.
   - Bir Tawil: "The Land That Nobody Owns", 4.1M, and "The Man Who Claimed Desert Land for His Daughter", 51k.
   - Point Roberts: "This U.S. Town Is Trapped Behind Canada", 8.1k.
   - Possibly the Overseas Highway (§7 #6): "The Bridge That Feels Like Driving Over the Ocean", 22k.

## 10. New topic shortlist (C3.3; ours, not among their 143 titles)

Fact status: ✓ checked in C3.3 (sources below) · ✱ to check before scripting.

| # | Topic | Pattern (their median / best) | Channel · voice | Facts |
|---|---|---|---|---|
| 1 | **Pheasant Island: the island that changes country every 6 months.** Spain runs it from 1 Feb to 31 Jul, France the rest of the year, under the Treaty of the Pyrenees (1659). It is a tiny island in the Bidasoa river between Hendaye and Irun, closed to visitors. | land nobody owns 147k / 4.1M + border 178k | widecreators · English (Brian, Whittier's voice) | ✓ dates and treaty (Wikipedia, Euronews 2024-07-30, idealista 2025-05-21); area: sources disagree (Wikipedia 0.682 ha; others 3,000–8,400 m²), so say "smaller than a football pitch" ✱ |
| 2 | **Marie Byrd Land: the biggest land on Earth that no country claims.** About 1.61 million km², more than twice the size of Texas. | land nobody owns 147k / 4.1M | widecreators · English | ✓ area (Wikipedia). Earth Studio imagery of Antarctica is soft, so this one needs world-scale shots and flat-map graphics |
| 3 | **Baarle: the town where the border runs through front doors.** Belgian enclaves inside the Netherlands, with Dutch enclaves inside some of those; one house has two house numbers. | borders 178k | widecreators · English | ✓ border through houses (Wikipedia, Atlas Obscura); enclave count differs by source (22 Belgian + 8 Dutch is the most common) ✱ |
| 4 | **The bridge that dives under the sea: Hong Kong–Zhuhai–Macau, 55 km.** It sinks into a 6.7 km undersea tunnel between two man-made islands. | record 147k / 3.0M | widecreators · English | ✓ 55 km and 6.7 km (Guinness, China Daily); the main-bridge length differs by source (29.6 vs 35.5 km), so leave it out |
| 5 | **UK, Great Britain & England: what's the difference?** | difference 35k / 10M | widecreators · English | ✱ well known; check the wording on Northern Ireland and the Crown Dependencies |
| 6 | **Atal Setu: India's longest sea bridge.** 21.8 km in total, 16.5 km of it over the sea, opened 12 Jan 2024. | record 147k / 3.0M | widecreators · English, or Hinglish | ✓ PIB (Prime Minister's Office) |
| 7 | **Tricity PIN codes: why Mohali (Punjab) has a "160" code like Chandigarh, and Panchkula has "134".** The first two digits follow the postal circle (12–13 Haryana, 14–16 Punjab), not the city. | how it works 359k + Local Recognition | aroundtricity · Hinglish (Rudra, Morni's voice) | ✓ 12–13 / 14–16 (Wikipedia "Postal Index Number"); ✓ Mohali Phase 7 = 160062; ✱ Panchkula 134xxx and Chandigarh 160xxx (check with the India Post locator) |
| 8 | Chandigarh, Mohali, Panchkula & "Tricity": what's the difference? (§8 #1, still not made) | difference 35k / 10M | aroundtricity · Hinglish | ✱ borders to trace |
| 9 | Washington, Washington D.C. & Washington State (§7 #1, still not made) | difference 35k / 10M | widecreators · English | ✱ |
| 10 | The Kentucky Bend: the part of Kentucky you can't drive to from Kentucky (§7 #9, still not made) | borders 178k | widecreators · English | ✱ |

**Recommended first: #1 Pheasant Island.**
- It fits two of their most reliable patterns at once: land nobody owns (median 147k, best 4.1M) and borders (median 178k).
- The hook is one sentence, and it is not among their 143 titles.
- Earth Studio shows the island between two towns, with a short zoom from the France–Spain border (to be confirmed in Earth Studio).

**Sources (C3.3):**
- Pheasant Island: [Wikipedia](https://en.wikipedia.org/wiki/Pheasant_Island), [Euronews](https://www.euronews.com/2024/07/30/spanish-or-french-pheasant-island-is-about-to-swap-nationalities-again), [idealista](https://www.idealista.com/en/news/lifestyle-in-spain/2025/05/21/843905-the-island-between-spain-and-france-that-changes-countries-every-six-months).
- Marie Byrd Land: [Wikipedia](https://en.wikipedia.org/wiki/Marie_Byrd_Land).
- Baarle: [Wikipedia](https://www.wikipedia.org/wiki/Baarle_Hertog), [Atlas Obscura](https://atlasobscura.com/places/house-with-two-numbers).
- Hong Kong–Zhuhai–Macau Bridge: [Guinness](https://www.guinnessworldrecords.com/world-records/68953-longest-bridge-tunnel), [China Daily](https://www.chinadaily.com.cn/a/201810/23/WS5bceca56a310eff3032840c0_5.html).
- Atal Setu: [PIB](https://pib.gov.in/PressReleasePage.aspx?PRID=1995650).
- PIN codes: [Wikipedia](https://en.wikipedia.com/wiki/Postal_Index_Code), [pincode.net.in (Mohali Phase 7)](https://pincode.net.in/community-centre-ph-7-mhl-chandigarh-sector-62-s-a-nagar-mohali-rupnagar-punjab-160062).

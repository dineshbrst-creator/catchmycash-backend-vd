// "Chandigarh ke nal ka paani kahan se aata hai?" (aroundtricity 03, Hinglish): camera path + overlays. Every time comes
// from a word of the real voice (timeline.ts), so a new voice take re-times the whole video. Places are [lon, lat]; the
// outlines come from OpenStreetMap (places.ts), the rest is noted in facts.md. Points marked EST are first guesses, to be
// re-traced on the owner's Earth Studio frames (scripts/map_trace.ts) when the footage arrives.
import {aim, wordAt, offset, metres, type CamKey, type LonLat} from '../../../../engine/map/geo';
import type {Item, MapSpec} from '../../../../engine/map/spec';
import {WORDS, SHOT_REAL as B, END_REAL} from './timeline';
import {BHAKRA_DAM, GOBIND_SAGAR, CANAL, SECTOR_39, SUKHNA_LAKE, UT_BOUNDARY, SECTORS} from './places';

const w = wordAt(WORDS);

// ---- the city frame of aroundtricity/01: origin Sector 17, "up" = the grid's 56° ----
const HEAD = 56;
const O: LonLat = [76.7826, 30.7401];
const toC = (p: LonLat): [number, number] => {
  const e = (p[0] - O[0]) * 111320 * Math.cos(O[1] * Math.PI / 180), n = (p[1] - O[1]) * 110540, b = HEAD * Math.PI / 180;
  return [e * Math.cos(b) - n * Math.sin(b), e * Math.sin(b) + n * Math.cos(b)];
};
const mid = (r: LonLat[]): LonLat => [r.reduce((s, p) => s + p[0], 0) / r.length, r.reduce((s, p) => s + p[1], 0) / r.length];
const lerpP = (a: LonLat, b: LonLat, u: number): LonLat => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u];
const near = (path: LonLat[], p: LonLat) => path.reduce((bi, q, i) => (Math.hypot(q[0] - p[0], q[1] - p[1]) < Math.hypot(path[bi][0] - p[0], path[bi][1] - p[1]) ? i : bi), 0);

// ---- places ----
const SUKHNA: LonLat = mid(SUKHNA_LAKE);
const DAM: LonLat = [76.43264, 31.41159];                      // Bhakra Dam's middle (OSM way 120587569)
const UPSTREAM = 66;                                           // the dam's crest runs at 156°: the reservoir lies at 66°
const NANGAL: LonLat = [76.36592, 31.38039];                   // Nangal Dam (OSM way 120587466), where the canal begins
// the Sutlej from the dam's foot down to Nangal Dam: EST (no OSM line fetched; re-trace on the footage)
const SUTLEJ: LonLat[] = [offset(DAM, UPSTREAM + 180, 250), [76.4180, 31.4045], [76.3990, 31.3950], [76.3800, 31.3860], NANGAL];
const KAJAULI_VILLAGE: LonLat = [76.44766, 30.78791];          // OSM node 1836823665
const KI = near(CANAL, KAJAULI_VILLAGE);
const KAJAULI: LonLat = CANAL[KI];                             // the waterworks on the canal by the village: EST (trace on footage)
const CANAL_K = CANAL.slice(0, KI + 1);                        // Nangal → Kajauli, 86 km along the water
const ROPAR = CANAL[near(CANAL, [76.5358, 30.9712])];          // where the canal passes Ropar (Rupnagar)
const S39: LonLat = mid(SECTOR_39);
const PLANT: LonLat = S39;                                     // the Sector 39 water works inside the sector: EST (trace on footage)
const HOME: LonLat = offset(mid(SECTORS[40]), HEAD + 90, 120); // a home in Sector 40 (any home; the house is a symbol): EST
const HOOK_C: LonLat = offset(SUKHNA, HEAD + 180, 1000);       // Sukhna in the upper middle, the sectors below it
const CITY_PT: LonLat = mid(SECTORS[5]);                       // the homes in the hook's question (Sector 5, beside the lake)
const CITY_C: LonLat = offset(O, HEAD + 180, 1500);            // the whole city
const JOURNEY: LonLat[] = [DAM, ...SUTLEJ.slice(1), ...CANAL_K, PLANT];
const PUNJAB_LBL: LonLat = lerpP(ROPAR, KAJAULI, 0.5);
const GS_LBL = offset(DAM, UPSTREAM, 650);                     // on the reservoir, just above the wall (under the counter)

// ---- the ground (m above sea level), for the camera keys and the overlays (D59). EST until fitted on the footage:
// Chandigarh = aroundtricity/01's fit (376 m at Sector 17, rising 5 m per km up the grid); Bhakra (guesses): the crest
// ~515 m, the reservoir ~500 m (its level changes through the year), the valley below the dam ~340 m; the plains ~285 m ----
const ground = (lon: number, lat: number): number => {
  if (lat > 31.33) {
    const e = (lon - DAM[0]) * 95300, n = (lat - DAM[1]) * 110540, u = UPSTREAM * Math.PI / 180, up = e * Math.sin(u) + n * Math.cos(u);
    return up > 120 ? 500 : up > -60 ? 515 : 340;
  }
  return lon > 76.62 ? 376 + 0.005 * toC([lon, lat])[1] : 285;
};
const G = (p: LonLat) => ground(p[0], p[1]);
// a look-at key over the terrain: the camera sits `range` metres from the ground point, not from sea level
const aimG = (t: number, at: LonLat, range: number, head = 0, tilt = 0, ease?: CamKey['ease']): CamKey => {
  const k = aim(t, at, range, head, tilt, ease); return {...k, alt: k.alt + G(at)};
};

// ---- camera (heading 0 = north up; plan with Earth Studio's lens, fovV 20). Headings stay inside 0–360 without crossing
// north, so Earth Studio never spins the long way round ----
// the whole journey (dam → Kajauli → Sector 39, 74 km north–south): seen from 420 km, nearly north up, tilted 38° so the
// dam sits under the titles and the city above the captions (y ≈ 490 / 1150)
const JOURNEY_C: LonLat = [76.55, 30.90];
const DAM_C = offset(DAM, UPSTREAM, 250);                      // the wall in the lower half, Gobind Sagar behind it
const NANGAL_C = lerpP(DAM, NANGAL, 0.5);
const KCHD_C: LonLat = [76.54, 30.775];                        // Kajauli low in the frame, Chandigarh high (27 km apart)
const CANAL_PB: LonLat = lerpP(ROPAR, KAJAULI, 0.5);            // the canal between Ropar and Kajauli
const NET_C = lerpP(PLANT, HOME, 0.5);
const PIPE_C = offset(KAJAULI, 98, 600);                       // Kajauli low in the frame, the pipeline running away east
const CITY_ALL = mid(Object.values(SECTORS).flat());
const keys: CamKey[] = [
  aimG(0, HOOK_C, 15_000, HEAD, 25),                                                 // Sukhna Lake and the sectors beside it
  aimG(w('asli') + 1.0, HOOK_C, 12_900, HEAD, 30),                                   // slow push through the hook
  aimG(w('hota') + 0.15, JOURNEY_C, 420_000, 6, 38),                                 // rise: the whole way, plains to hills
  aimG(w('dam') + 0.25, DAM_C, 5600, UPSTREAM, 48),                                  // down onto Bhakra Dam, looking upstream
  aimG(B.canal - 0.3, DAM_C, 3900, UPSTREAM + 10, 56),                               // a slow orbit along the wall
  aimG(w('nangal') + 0.3, NANGAL_C, 55_000, 160, 40),                                // pull back: the dam and Nangal, the canal ahead
  aimG(w('main') + 0.2, ROPAR, 50_000, 172, 42),                                     // along the canal, south into Punjab
  aimG(B.kajauli + 0.1, CANAL_PB, 40_000, 140, 42),
  aimG(w('door') + 0.1, KCHD_C, 140_000, 98, 35),                                    // Kajauli below, Chandigarh above: 27 km
  aimG(w('kajauli') + 0.05, KAJAULI, 30_000, 98, 38),                                // dive: Kajauli stays in the middle
  aimG(w('waterworks') + 0.3, KAJAULI, 3300, 98, 40),                                // Kajauli Waterworks
  aimG(B.pipeline + 0.1, KAJAULI, 2800, 104, 44),
  aimG(w('pump') - 0.2, PIPE_C, 11_000, 98, 50),                                     // rise and look east along the pipeline
  aimG(w('bheja') + 0.05, lerpP(KAJAULI, S39, 0.6), 30_000, 98, 50),                  // fly it at height, the city ahead
  aimG(B.plant - 0.05, S39, 9500, 90, 30),                                           // into the city, over Sector 39
  aimG(w('plant') + 0.1, S39, 4300, HEAD, 32),                                       // Sector 39's treatment plant
  aimG(B.home - 0.1, S39, 3800, HEAD + 10, 36),
  aimG(w('network') + 0.3, NET_C, 11_000, HEAD, 20),                                   // the pipes spread through the sectors
  aimG(w('nal') + 0.1, HOME, 1500, HEAD, 50),                                        // down to one home's tap
  aimG(w('saath') - 0.05, HOME, 1350, HEAD + 6, 52),
  aimG(w('dete') + 0.1, HOME, 8000, HEAD, 25),                                       // tube wells: the city around the home
  aimG(w('chandigarh', B.network) + 0.5, CITY_ALL, 44_000, HEAD, 0),                 // the whole city: the network
  aimG(B.loop - 0.2, CITY_ALL, 41_800, HEAD, 0),
  aimG(w('100') + 0.1, JOURNEY_C, 420_000, 6, 38),                                   // the whole journey again
  aimG(w('comment') + 0.2, JOURNEY_C, 403_000, 6, 38),
  aimG(END_REAL, HOOK_C, 15_000, HEAD, 25),                                          // back to Sukhna Lake (loop)
];

// ---- overlays ----
const sectorLines = (ns: number[], from: number, to: number, flow?: number): Item[] =>
  ns.filter((n) => SECTORS[n]).map((n) => ({k: 'route', path: [...SECTORS[n], SECTORS[n][0]], color: 'blue', width: 4, from, to, flow}) as Item);
const ALL_SECTORS = Object.keys(SECTORS).map(Number);
const NEAR_39 = ALL_SECTORS.filter((n) => metres(mid(SECTORS[n]), NET_C) < 1600);   // the sectors around the plant and the home
const items: Item[] = [
  // hook: Sukhna Lake? the question, struck out
  {k: 'region', ring: SUKHNA_LAKE, color: 'blue', from: w('sukhna') - 0.15, to: w('asli') + 1.2, label: 'Sukhna Lake', labelAt: offset(SUKHNA, HEAD + 180, 900), pulse: 0.8},
  {k: 'route', path: [offset(SUKHNA, HEAD + 180, 500), CITY_PT], color: 'white', width: 8, dash: true, from: w('paani') - 0.1, to: w('asli') + 0.7},
  {k: 'icon', name: 'question', at: lerpP(offset(SUKHNA, HEAD + 180, 500), CITY_PT, 0.5), from: w('aata') - 0.05, to: w('asli') + 0.7, size: 110, color: 'gold'},
  {k: 'icon', name: 'house', at: CITY_PT, from: w('gharon') - 0.05, to: w('asli') + 0.7, size: 110, color: 'white'},
  {k: 'title', from: 0.15, to: w('jawab') + 0.05, y: 250, size: 92, lines: [{t: 'GHAR KA PAANI', c: 'white'}, {t: 'SUKHNA SE?', c: 'cyan', strikeAt: w('asli')}]},
  {k: 'title', from: w('jawab') - 0.05, to: w('hota') - 0.2, y: 250, size: 92, lines: [{t: 'ASLI JAWAB:', c: 'gold'}, {t: 'KUCH AUR!', c: 'white'}]},
  // dam: Himachal, the Sutlej, 226 m
  {k: 'title', from: w('himachal') - 0.15, to: w('sutlej') - 0.1, y: 250, size: 104, lines: [{t: 'BHAKRA DAM', c: 'gold'}, {t: 'HIMACHAL', c: 'white'}]},
  {k: 'region', ring: GOBIND_SAGAR, color: 'cyan', opacity: 0.22, from: w('dam') - 0.05, to: B.canal + 0.3, label: 'Sutlej · Gobind Sagar', labelAt: GS_LBL},
  {k: 'region', ring: BHAKRA_DAM, color: 'gold', opacity: 0.6, from: w('dam') + 0.1, to: B.canal + 0.6, label: 'Bhakra Dam', labelAt: DAM},
  {k: 'route', path: SUTLEJ, color: 'blue', width: 9, flow: 3, from: w('nangal') - 0.4, to: w('nangal') + 1.0},
  {k: 'counter', a: 0, b: 226, suffix: 'METRE OONCHA', from: w('226') - 0.15, to: B.canal - 0.05, y: 250, run: 0.9},
  {k: 'tag', text: '≈ 3 Qutub Minar jitna', from: w('ooncha') - 0.1, to: B.canal - 0.05, y: 470},
  // canal: Nangal, the Bhakra Main Line, into Punjab
  {k: 'label', at: NANGAL, text: 'Nangal', from: w('nangal') - 0.1, to: w('nangal') + 1.1},
  {k: 'route', path: CANAL_K, color: 'cyan', width: 9, flow: 4, from: w('nehar') - 0.2, to: B.pipeline + 0.4},
  {k: 'title', from: w('bhakra', B.canal) - 0.1, to: B.kajauli - 0.05, y: 250, size: 104, lines: [{t: 'BHAKRA', c: 'gold'}, {t: 'MAIN LINE', c: 'cyan'}]},
  {k: 'label', at: PUNJAB_LBL, text: 'PUNJAB', from: w('punjab') - 0.1, to: B.kajauli + 0.4},
  {k: 'tag', text: 'Nangal → Kajauli: 86 km', from: w('seedha') - 0.05, to: B.kajauli - 0.05, y: 560},
  // Kajauli: 27 km from the city; the water is lifted out of the canal
  {k: 'route', path: [KAJAULI, PLANT], color: 'white', width: 7, dash: true, caps: true, from: w('27') - 0.1, to: w('kajauli') + 0.1},
  {k: 'label', at: PLANT, text: 'Chandigarh', from: w('27'), to: w('door') + 0.3},
  {k: 'counter', a: 0, b: 27, suffix: 'KM DOOR', from: w('27') - 0.15, to: w('kajauli') - 0.05, y: 640, run: 0.6},   // on the ruler, like a dimension
  {k: 'pin', at: KAJAULI, from: w('kajauli') - 0.05, to: w('pump') + 0.3},
  {k: 'title', from: w('kajauli') - 0.05, to: B.pipeline - 0.05, y: 250, size: 100, lines: [{t: 'KAJAULI', c: 'gold'}, {t: 'WATERWORKS', c: 'white'}]},
  {k: 'ripple', at: KAJAULI, r: 120, from: w('nehar', B.kajauli) - 0.1, to: B.pipeline + 0.5, color: 'cyan'},
  {k: 'icon', name: 'pump', at: KAJAULI, from: w('uthaya') - 0.1, to: w('pump') + 0.4, size: 120, dy: -150, pulse: 1.5, color: 'cyan'},
  // pipeline: underground to Chandigarh
  {k: 'route', path: [KAJAULI, PLANT], color: 'cyan', width: 10, arc: -180, flow: 5, from: w('underground') - 0.15, to: B.plant + 0.6},
  {k: 'title', from: w('underground') - 0.1, to: w('chandigarh', B.pipeline) + 0.2, y: 250, size: 100, lines: [{t: 'UNDERGROUND', c: 'white'}, {t: 'PIPELINE', c: 'cyan'}]},
  // plant: Sector 39 cleans the water
  {k: 'region', ring: SECTOR_39, color: 'blue', from: w('sector') - 0.1, to: B.home + 0.5, label: 'Sector 39', labelAt: offset(S39, HEAD + 180, 380)},
  {k: 'icon', name: 'filter', at: PLANT, from: w('plant') - 0.1, to: B.home + 0.4, size: 120, dy: -140, color: 'cyan'},
  {k: 'note', icon: 'filter', text: 'Water Treatment Plant', sub: 'Sector 39 · yahan paani saaf hota hai', from: w('water', B.plant) - 0.05, to: B.home - 0.05, y: 250, tone: 'cyan'},
  {k: 'chips', icons: ['drop', 'filter', 'tap'], labels: ['Nehar', 'Plant', 'Saaf'], at: PLANT, dy: 150,
    times: [w('is', B.plant), w('ko', B.plant), w('saaf')], from: w('is', B.plant) - 0.05, to: B.home + 0.2},
  {k: 'ripple', at: PLANT, r: 160, from: w('saaf') - 0.1, to: B.home + 0.4, color: 'cyan'},
  // home: the pipe network to one tap; the tube wells
  ...sectorLines(NEAR_39, w('pipe') - 0.1, w('paani', B.home + 2), 2),
  {k: 'route', path: [PLANT, offset(PLANT, HEAD + 90, 900), HOME], color: 'cyan', width: 9, flow: 4, from: w('yeh', B.home) - 0.15, to: B.network - 0.2,
    movers: [{icon: 'drop', from: w('paani', B.home + 2), to: w('nal') + 0.1}]},
  {k: 'icon', name: 'house', at: HOME, from: w('ghar') - 0.1, to: w('dete') + 0.2, size: 130, dy: -80, color: 'white'},
  {k: 'icon', name: 'tap', at: HOME, from: w('nal') - 0.05, to: w('dete') + 0.2, size: 110, dx: 120, dy: -200, pulse: 1.2, color: 'cyan'},
  {k: 'ripple', at: HOME, r: 40, from: w('pahunchta') - 0.05, to: w('dete'), color: 'cyan'},
  {k: 'title', from: w('aapke', B.home) - 0.1, to: w('saath') - 0.1, y: 250, size: 100, lines: [{t: 'AAPKE GHAR', c: 'white'}, {t: 'KE NAL TAK', c: 'cyan'}]},
  {k: 'note', icon: 'well', text: 'Tube wells bhi', sub: 'zameen ke neeche ka paani', from: w('tube') - 0.2, to: B.network - 0.05, y: 250, tone: 'gold'},
  // network: more than 1,000 km of pipes under the city
  {k: 'title', from: B.network - 0.05, to: w('chandigarh', B.network) - 0.05, y: 280, size: 116, lines: [{t: 'INTERESTING', c: 'gold'}, {t: 'BAAT?', c: 'white'}]},
  {k: 'region', ring: UT_BOUNDARY, color: 'white', opacity: 0.08, from: w('chandigarh', B.network) - 0.1, to: B.loop + 0.2},
  ...sectorLines(ALL_SECTORS, w('pipeline', B.network) - 0.2, B.loop + 0.4),
  ...sectorLines(ALL_SECTORS.filter((_, i) => i % 3 === 0), w('pipeline', B.network), B.loop + 0.4, 3),
  {k: 'counter', a: 0, b: 1000, suffix: 'KM SE ZYADA', from: w('1,000') - 0.15, to: B.loop - 0.05, y: 250, run: 1.1},
  {k: 'tag', text: 'sab zameen ke neeche', from: w('lamba') - 0.1, to: B.loop - 0.05, y: 470},
  // loop: the whole journey, 100+ km; comment, follow
  {k: 'route', path: JOURNEY, color: 'gold', width: 9, flow: 6, from: w('kya', B.loop) + 0.6, to: w('batao') + 0.2},
  // the dam's label goes under its pin: above it, it would sit behind the 100 km counter
  {k: 'pin', at: DAM, from: w('paani', B.loop) - 0.1, to: w('batao') + 0.2},
  {k: 'label', at: DAM, text: 'Bhakra Dam', dy: 60, from: w('paani', B.loop) + 0.15, to: w('batao') + 0.2},
  {k: 'pin', at: KAJAULI, label: 'Kajauli', from: w('paani', B.loop), to: w('batao') + 0.2},
  {k: 'pin', at: PLANT, label: 'Chandigarh', from: w('paani', B.loop) + 0.1, to: w('batao') + 0.2},
  {k: 'counter', a: 0, b: 100, suffix: 'KM SE ZYADA', from: w('100') - 0.15, to: w('comment') - 0.05, y: 190, size: 120, run: 0.8},
  {k: 'note', icon: 'chat', text: 'Comment mein batao', sub: 'aapko pata tha? haan ya na', from: w('comment') - 0.05, to: END_REAL + 1, y: 230, tone: 'gold'},
  {k: 'note', icon: 'heart', text: 'Follow karo', sub: 'Tricity ki aisi aur kahaniyan', from: w('follow') - 0.1, to: END_REAL + 1, y: 400, tone: 'red'},
  {k: 'region', ring: SUKHNA_LAKE, color: 'blue', from: END_REAL - 0.9, to: END_REAL + 1, pulse: 0.8},
];

// Before the footage: a stand-in map (Natural Earth land, the reservoir, Sukhna Lake, the canal and the sectors from OSM).
export const MAP: MapSpec = {fovV: 20, keys, items, title: 'chandigarh_water_journey_v1', look: 'clean', ground,
  standin: {box: [74, 29, 79, 33], lines: [CANAL, ...ALL_SECTORS.map((n) => [...SECTORS[n], SECTORS[n][0]])],
    areas: [{ring: GOBIND_SAGAR, color: '#2f86a8'}, {ring: SUKHNA_LAKE, color: '#2f86a8'}]}};

// "Chandigarh: a city drawn as a human body" (Hinglish): camera path + overlays. Every time comes from a word of the real
// voice (timeline.ts), so a new voice take re-times the whole video. Places are [lon, lat] from OpenStreetMap (places.ts,
// ODbL: credited in the video); see facts.md.
//
// The city frame: Chandigarh's sector grid runs at bearing 56° (towards the Capitol) and 146° (across). Every shot looks
// with heading 56, so the city stands upright like a body: the Capitol (head) at the top, Sector 17 (heart) in the chest.
// `C(x, y)` is the point x metres right and y metres up of Sector 17's middle in that frame.
import {aim, contentClock, offset, wordAt, type CamKey, type LonLat, type Track} from '../../../../engine/map/geo';
import TRACK from './ges/track.json';   // Earth Studio's camera for every frame (scripts/map_track.ts), C2.9
import OLD_WORDS from './audio/words_viraj_v2.json';
import MOTION from './ges/motion.json';   // v3: per-frame change of the footage (engine/tools/ges_motion.py)   // v3: the take the Earth Studio camera was planned on (Viraj v2)
import type {Item, MapSpec} from '../../../../engine/map/spec';
import {WORDS, SHOT_REAL as B, END_REAL} from './timeline';
import {ASSEMBLY, CAPITOL_SECTOR, HIGH_COURT, LEISURE_VALLEY, ROADS, ROSE_GARDEN, SECRETARIAT, SECTORS, SHANTI_KUNJ, SUKHNA_LAKE, ROCK_GARDEN} from './places';

const w = wordAt(WORDS);
// v3 (C2.10): the new voice (Rudra) runs 63.2 s, the footage 57.73 s (planned on Viraj v2). The footage clock maps each
// camera-key word of the new take to the same word in the old one, so every move still lands on its word.
const OW: [string, number, number][] = (OLD_WORDS as {w: string; s: number; e: number}[]).map((o) => [o.w, o.s, o.e]);
const ow = wordAt(OW);
const norm = (x: string) => x.toLowerCase().replace(/[^a-z0-9]/g, '');
const anchor = (word: string, after = 0): [number, number] => {
  const i = OW.findIndex((x) => x[1] >= after - 1e-6 && norm(x[0]) === norm(word)); if (i < 0) throw new Error(`anchor ${word}`);
  return [WORDS[i][1], OW[i][1]];
};
const CLOCK: [number, number][] = [[0, 0], ...(['upar', 'insaan', '1951', 'sabse', 'capitol', 'vidhan', 'dimaag', '2016', 'aur@23', 'open', 'ghoomta',
  'beech', 'sector@28', 'market', 'phir', 'leisure', 'parks', 'rose@39', 'aur@43', 'sadkein', 'v1', 'tak', 'tez', 'toh@52', 'sector@53', 'ho@56']
  .map((a) => { const [x, y] = a.split('@'); return anchor(x, +(y ?? 0)); })), [END_REAL, OW[OW.length - 1][2] + 0.75]];
const HEAD = 56;                                              // the grid's "up"
const O: LonLat = [76.7826, 30.7401];                         // Sector 17's middle (OSM)
const C = (x: number, y: number): LonLat => offset(offset(O, HEAD, y), HEAD + 90, x);
const toC = (p: LonLat): [number, number] => {                // the inverse (flat, fine across 12 km)
  const e = (p[0] - O[0]) * 111320 * Math.cos(O[1] * Math.PI / 180), n = (p[1] - O[1]) * 110540, b = HEAD * Math.PI / 180;
  return [e * Math.cos(b) - n * Math.sin(b), e * Math.sin(b) + n * Math.cos(b)];
};
const mid = (r: LonLat[]): LonLat => [r.reduce((s, p) => s + p[0], 0) / r.length, r.reduce((s, p) => s + p[1], 0) / r.length];
// a sector's corners in the city frame: top-left, top-right, bottom-right, bottom-left
const corner = (n: number, which: 'tl' | 'tr' | 'br' | 'bl'): LonLat => {
  const r = SECTORS[n], score = (p: LonLat) => { const [x, y] = toC(p); return which === 'tl' ? y - x : which === 'tr' ? x + y : which === 'br' ? x - y : -x - y; };
  return r.reduce((a, p) => (score(p) > score(a) ? p : a), r[0]);
};
const close = (r: LonLat[]): LonLat[] => [...r, r[0]];

// ---- places (OSM) ----
const S17 = SECTORS[17], S17_C = mid(S17);
const CAPITOL_C = C(-640, 2810);                              // between the three Capitol buildings (x -1000…-261 m, y 2603…3018 m)
const OPEN_HAND: LonLat = [76.80740, 30.75909];               // OSM node 1431104888
// v2: traced on frame 1230 (map_trace 560,760): the middle of the close-up, under the counters
const ROSE_MID: LonLat = [76.780869, 30.746249];
const ROSE_C = mid(ROSE_GARDEN), LV_C = mid(LEISURE_VALLEY), SHANTI_C = mid(SHANTI_KUNJ);
const LUNGS_C = C(-690, 1060);                                // frames Leisure Valley (y 1256…1960) down to Shanti Kunj (y -373) under the title
void SHANTI_C;
const S22 = SECTORS[22], S22_C = mid(S22);
// the arteries (V2 roads) along the sector edges, and the veins (every sector's boundary road, V3)
const edge = (ns: number[], a: 'tl' | 'bl', b: 'tr' | 'br' | 'tl' | 'bl') => ns.flatMap((n) => [corner(n, a), corner(n, b)]);
const MADHYA = edge([14, 15, 16, 17, 18, 19, 27, 28], 'tl', 'tr');        // Madhya Marg: the top edge of the row 14-28
const DAKSHIN = edge([38, 37, 36, 35, 34, 33, 32, 31], 'tl', 'tr');       // Dakshin Marg: the top edge of the row 38-31
const UTTAR = edge([2, 3, 4, 5, 6], 'tl', 'tr');                           // the road below the Capitol (row 2-6)
const JAN = edge([9, 17, 22, 35, 43, 52], 'tl', 'bl');                     // Jan Marg: west edge of the column 9-52
const EAST_V2 = edge([7, 19, 20, 33, 46], 'tr', 'br');                     // the east V2 (east edge of the column 7-46)
const VEINS = Object.entries(SECTORS).filter(([n]) => n !== '1').map(([, r]) => close(r));
void ROADS;   // OSM road pieces are kept in places.ts for the record; the arteries above follow the sector edges instead

// ---- the body: an original figure outline drawn over the city (figure frame: head centre (0, 800), radius 700) ----
const FIG_R: [number, number][] = [[300, -60], [1300, -230], [2000, -650], [2550, -2000], [2850, -3300], [2950, -3800], [2700, -3980], [2420, -3450],
  [2050, -2300], [1700, -1350], [1600, -2100], [1350, -2900], [1600, -3700], [1550, -5000], [1250, -6700], [1600, -7050], [1450, -7250], [650, -7200],
  [600, -6700], [300, -5000]];
const FIG_HEAD: [number, number][] = Array.from({length: 21}, (_, i) => { const a = (-65 + i * 15) * Math.PI / 180; return [700 * Math.cos(a), 800 + 700 * Math.sin(a)]; });
const FIG_PTS: [number, number][] = [...FIG_HEAD, ...FIG_R.map(([u, v]) => [-u, v] as [number, number]), [0, -4300], ...[...FIG_R].reverse()];
const catmull = (p: [number, number][], n = 5): [number, number][] => p.flatMap((_, i) => {
  const N = p.length, a = p[(i - 1 + N) % N], b = p[i], c = p[(i + 1) % N], d = p[(i + 2) % N];
  return Array.from({length: n}, (_, k) => { const t = k / n, t2 = t * t, t3 = t2 * t;
    return [0, 1].map((j) => 0.5 * (2 * b[j] + (-a[j] + c[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t3)) as [number, number]; });
});
// placed so the head circle sits on the Capitol and the feet on the southern sectors, leaning 8.4° (the head is west of the
// heart's column), 1.12 m of city per figure unit
const FIG_AT = [-950, 2750], FIG_TILT = 8.4 * Math.PI / 180, FIG_S = 1.12;
const BODY: LonLat[] = close(catmull(FIG_PTS).map(([u, v]) => {
  const x = u * FIG_S, y = (v - 800) * FIG_S;
  return C(FIG_AT[0] + x * Math.cos(FIG_TILT) - y * Math.sin(FIG_TILT), FIG_AT[1] + x * Math.sin(FIG_TILT) + y * Math.cos(FIG_TILT));
}));
const WIDE = C(0, 380);                                       // the whole body, head under the titles, feet above the bottom

// ---- camera (look-at keys; heading 56 = the Capitol up) ----
const H = HEAD;
const keys: CamKey[] = [
  aim(0, S17_C, 5200, H, 0),                                                      // over the heart (the loop's last frame)
  aim(w('upar') - 0.1, S17_C, 5600, H, 0),
  aim(w('insaan') - 0.15, WIDE, 46000, H, 0, 'io'),                               // "upar se dekho": pull up, the body appears
  aim(B.who + 0.2, WIDE, 45000, H, 0),
  aim(w('sabse') - 0.05, WIDE, 43000, H, 0),
  aim(w('capitol') + 0.25, CAPITOL_C, 5800, H, 32, 'io'),                         // dive onto the head (all three buildings in the narrow frame)
  aim(w('vidhan') - 0.1, CAPITOL_C, 5400, H, 34),
  aim(w('dimaag') + 0.4, CAPITOL_C, 5100, H + 6, 38),
  aim(B.unesco + 0.3, CAPITOL_C, 5000, H + 10, 38),
  aim(B.hand - 0.05, CAPITOL_C, 4700, H + 16, 40),                                // slow orbit for UNESCO
  aim(w('open') + 0.45, OPEN_HAND, 750, H + 30, 52, 'io'),                         // the Open Hand
  aim(w('ghoomta') - 0.1, OPEN_HAND, 640, H + 70, 54),
  aim(B.heart + 0.15, OPEN_HAND, 600, H + 92, 54),                                // orbit while it "turns with the wind"
  aim(w('sector', B.heart) + 0.1, S17_C, 4600, H, 22, 'io'),                       // fly to the heart
  aim(w('market') - 0.1, S17_C, 4100, H, 26),
  aim(B.lungs - 0.05, S17_C, 3800, H, 26),
  aim(w('leisure') - 0.05, LUNGS_C, 10000, H, 0, 'io'),                            // the lungs: the green parks
  aim(w('parks') + 0.3, LUNGS_C, 9400, H, 0),
  aim(w('rose', B.lungs + 4) + 0.5, ROSE_C, 1900, H, 28, 'io'),                    // the Rose Garden
  aim(B.veins - 0.05, ROSE_C, 1700, H + 10, 32),
  aim(w('sadkein') + 0.1, WIDE, 45000, H, 0, 'io'),                               // the veins: the whole grid
  aim(w('v1') - 0.1, WIDE, 43500, H, 0),
  aim(w('tak') + 0.05, WIDE, 42500, H, 0),
  aim(w('tez') + 0.35, S22_C, 4700, H, 0, 'io'),                                  // one sector: fast roads outside, paths inside
  aim(B.loop + 0.1, S22_C, 4300, H, 0),
  aim(w('sector', B.loop) + 0.6, S17_C, 5600, H, 0, 'io'),                         // back to the heart (loops to the first frame)
  aim(END_REAL, S17_C, 5200, H, 0),
];

// ---- overlays ----
const BEAT = 1.25;                                            // the heart: 75 beats a minute
const items: Item[] = [
  // hook
  {k: 'region', ring: S17, color: 'red', from: 0, to: w('upar') + 0.6, pulse: BEAT, dim: 0.25},   // same as the last frame
  {k: 'label', at: S17_C, text: 'Chandigarh', from: w('chandigarh') - 0.05, to: w('upar') + 0.5, size: 64, dy: -40},
  {k: 'title', from: w('toh') - 0.05, to: w('insaan') - 0.1, y: 260, size: 104, lines: [{t: 'YEH CITY', c: 'white', strikeAt: w('nahi') + 0.3}]},
  {k: 'route', path: BODY, color: 'white', width: 9, from: w('insaan') - 0.35, to: w('sir') + 0.1, labelAt: C(-600, 1500)},
  {k: 'title', from: w('insaan') - 0.05, to: B.who - 0.05, y: 230, size: 120, lines: [{t: 'EK INSAAN', c: 'gold'}]},
  // who
  {k: 'year', text: '1951', from: w('1951') - 0.1, to: w('le') - 0.1, y: 150},
  {k: 'title', from: w('le') - 0.05, to: w('human') - 0.1, y: 210, size: 96, lines: [{t: 'LE CORBUSIER', c: 'white'}, {t: 'FRENCH ARCHITECT', c: 'gold'}]},
  {k: 'title', from: w('human') - 0.05, to: B.head - 0.05, y: 230, size: 110, lines: [{t: 'HUMAN BODY', c: 'gold'}]},
  {k: 'region', ring: CAPITOL_SECTOR, color: 'red', from: w('sir') - 0.2, to: w('vidhan') - 0.1, dim: 0.3, labelAt: CAPITOL_C},
  {k: 'region', ring: S17, color: 'red', from: w('body') - 0.1, to: B.head + 0.4, pulse: BEAT},
  {k: 'region', ring: LEISURE_VALLEY, color: 'green', from: w('body') + 0.1, to: B.head + 0.4},
  {k: 'region', ring: SHANTI_KUNJ, color: 'green', from: w('body') + 0.15, to: B.head + 0.4},
  {k: 'region', ring: ROSE_GARDEN, color: 'green', from: w('body') + 0.2, to: B.head + 0.4},
  // head
  {k: 'title', from: w('sir') - 0.05, to: w('punjab') - 0.1, y: 230, size: 130, lines: [{t: 'SIR', c: 'red'}]},
  {k: 'label', at: CAPITOL_C, text: 'Capitol Complex', from: w('capitol') + 0.1, to: w('vidhan') - 0.1, size: 56},
  {k: 'title', from: w('punjab') - 0.05, to: w('vidhan') - 0.1, y: 230, size: 96, lines: [{t: 'PUNJAB', c: 'white'}, {t: '+ HARYANA', c: 'gold'}]},
  {k: 'region', ring: ASSEMBLY, color: 'gold', from: w('vidhan') - 0.1, to: B.unesco + 0.2, label: 'Vidhan Sabha', labelAt: C(-815, 3110)},
  {k: 'region', ring: SECRETARIAT, color: 'blue', from: w('secretariat') - 0.1, to: B.unesco + 0.2, label: 'Secretariat', labelAt: C(-960, 2540)},
  {k: 'region', ring: HIGH_COURT, color: 'purple', from: w('high') - 0.1, to: B.unesco + 0.2, label: 'High Court', labelAt: C(-380, 2780)},
  {k: 'icon', name: 'brain', at: CAPITOL_C, from: w('dimaag') - 0.1, to: B.hand - 0.05, size: 170, dy: -120, color: 'white'},
  {k: 'title', from: w('dimaag') - 0.05, to: B.unesco - 0.05, y: 230, size: 120, lines: [{t: 'DIMAAG', c: 'gold'}]},
  // unesco
  {k: 'year', text: '2016', from: w('2016') - 0.1, to: w('unesco') - 0.1, y: 150},
  {k: 'title', from: w('unesco') - 0.05, to: B.hand - 0.05, y: 210, size: 92, lines: [{t: 'UNESCO', c: 'gold'}, {t: 'WORLD HERITAGE', c: 'white'}]},
  // hand
  {k: 'pin', at: OPEN_HAND, from: w('open') - 0.1, to: B.heart - 0.02, label: 'Open Hand'},   // v2: on the held, pushed-in frame 718
  {k: 'counter', a: 0, b: 26, suffix: 'meter', from: w('26') - 0.1, to: w('ghoomta') - 0.1, y: 1480, run: 0.7},   // v2: low, the pin is at the top
  {k: 'title', from: w('ghoomta') - 0.05, to: B.heart - 0.05, y: 1460, size: 92, lines: [{t: 'HAWA KE SAATH', c: 'white'}, {t: 'GHOOMTA HAI', c: 'gold'}]},
  // heart
  {k: 'region', ring: S17, color: 'red', from: w('dil', B.heart) - 0.15, to: B.lungs + 0.3, pulse: BEAT, dim: 0.3, label: 'Sector 17', labelAt: offset(S17_C, HEAD + 180, 130)},
  {k: 'icon', name: 'heart', at: S17_C, from: w('dil', B.heart) - 0.05, to: w('market') - 0.15, size: 190, pulse: BEAT, color: 'red'},
  {k: 'title', from: w('dil', B.heart) - 0.05, to: w('market') - 0.15, y: 230, size: 140, lines: [{t: 'DIL', c: 'red'}]},
  {k: 'chips', at: S17_C, from: w('market') - 0.15, to: B.lungs - 0.05, dy: -420, icons: ['cart', 'tower', 'person'], labels: ['Market', 'Offices', 'Plaza'],
    times: [w('market'), w('offices'), w('plaza')].map((x) => x - 0.12)},
  // lungs
  {k: 'title', from: w('phephde') - 0.05, to: w('rose', B.lungs + 4) - 0.1, y: 230, size: 120, lines: [{t: 'PHEPHDE', c: 'green'}]},
  {k: 'region', ring: LEISURE_VALLEY, color: 'green', from: w('leisure') - 0.1, to: w('parks') + 0.6, label: 'Leisure Valley', labelAt: offset(LV_C, HEAD + 90, 450)},
  {k: 'region', ring: ROSE_GARDEN, color: 'green', from: w('rose') - 0.1, to: w('parks') + 0.6, label: 'Rose Garden', labelAt: offset(ROSE_C, HEAD, 430)},
  {k: 'region', ring: ROSE_GARDEN, color: 'green', from: w('parks') + 0.5, to: B.veins + 0.2, label: 'Rose Garden', labelAt: ROSE_MID},   // the close-up: traced again
  {k: 'region', ring: SHANTI_KUNJ, color: 'green', from: w('parks') - 0.25, to: w('parks') + 0.6},
  {k: 'icon', name: 'lungs', at: LUNGS_C, from: w('parks') - 0.1, to: w('parks') + 0.6, size: 180, color: 'green', dx: 330},
  {k: 'counter', a: 0, b: 30, suffix: 'acre', from: w('30') - 0.1, to: w('1500') - 0.1, y: 230, run: 0.6},
  {k: 'counter', a: 0, b: 1500, suffix: '+ gulab', from: w('1500') - 0.05, to: B.veins - 0.05, y: 230, run: 1.0},
  {k: 'icon', name: 'flower', at: ROSE_MID, from: w('gulab') - 0.1, to: B.veins - 0.05, size: 150, color: 'red', dy: -115},
  // veins
  {k: 'title', from: w('nasein') - 0.05, to: w('saat') - 0.1, y: 230, size: 120, lines: [{t: 'NASEIN', c: 'blue'}]},
  ...VEINS.map((r, i): Item => ({k: 'route', path: r, color: 'blue', width: 4, from: w('sadkein') - 0.2 + (i % 9) * 0.05, to: w('tak') + 0.15})),   // v3: +0.15 (was +0.35): the zoom starts sooner
  ...[MADHYA, DAKSHIN, UTTAR, JAN, EAST_V2].map((p, i): Item => ({k: 'route', path: p, color: 'red', width: 9, from: w('sadkein') + 0.3 + i * 0.12, to: w('tak') + 0.15})),
  {k: 'title', from: w('saat') - 0.05, to: w('v1') - 0.1, y: 230, size: 110, lines: [{t: '7 LEVELS', c: 'gold'}]},
  {k: 'title', from: w('v1') - 0.05, to: w('tez') - 0.1, y: 230, size: 120, lines: [{t: 'V1 → V7', c: 'gold'}]},
  {k: 'route', path: close(S22), color: 'red', width: 12, from: w('tez') - 0.1, to: B.loop + 0.3, label: 'Tez traffic', labelAt: offset(S22_C, HEAD, 520),
    movers: [{icon: 'car', from: w('traffic'), to: w('andar') + 0.4}]},
  // EST: the sector's inner walking path is drawn straight through the green belt; trace the real V7 on the Earth Studio frames
  {k: 'route', path: [offset(S22_C, HEAD, 520), offset(S22_C, HEAD + 180, 520)], color: 'green', dash: true, width: 12, from: w('andar') - 0.1, to: B.loop + 0.3,
    label: 'Paidal raaste', labelAt: offset(S22_C, HEAD + 90, 230), movers: [{icon: 'person', from: w('paidal'), to: B.loop + 0.2}]},
  // loop
  {k: 'region', ring: S17, color: 'red', from: w('sector', B.loop) - 0.1, to: END_REAL + 1, pulse: BEAT, dim: 0.25},
  {k: 'label', at: S17_C, text: 'Sector 17', from: w('sector', B.loop) + 0.1, to: w('dil', B.loop) - 0.1, size: 60, dy: -40},
  {k: 'icon', name: 'heart', at: S17_C, from: w('dil', B.loop) - 0.1, to: END_REAL + 1, size: 170, pulse: BEAT, color: 'red'},
  {k: 'title', from: w('dil', B.loop) - 0.05, to: END_REAL + 1, y: 230, size: 110, lines: [{t: 'DIL MEIN', c: 'red'}]},
];
void SUKHNA_LAKE; void ROCK_GARDEN;

// the footage re-timed (footage time, C2.9): v1's keys aimed at sea level, ~380 m under Chandigarh's ground: the Open Hand
// dive centred ~500 m short, went down to treetops (from frame 738) and under the terrain (frames 794-860 are black). So:
// hold frame 718 (3.1 km up, the Open Hand's sunken square in view) and push in on it; then cut to frames 891 -> 897
// (already over Sector 17), which run into the live footage at frame 897 with no jump
const RETIME = [
  {from: 23.85, to: ow('beech'), frames: [715, 718] as [number, number], settle: 0.4, zoom: [1, 1.12] as [number, number], focus: OPEN_HAND, dst: [640, 344] as [number, number]},   // ≤ 1.12 keeps the Google Earth logo in frame
  {from: ow('beech'), to: 29.9, frames: [891, 897] as [number, number], settle: 29.9 - ow('beech')},   // v3: from 891 (882-890 fly too fast: 20-45/255 change per frame)
];

// The stand-in (before the footage): the sector grid, the lake and the parks from OSM, so the preview reads as Chandigarh.
export const MAP: MapSpec = {fovV: 20, keys, items, title: 'chandigarh_city_human_body_v1',
  standin: {box: [74, 28, 80, 33], lines: VEINS, areas: [
    {ring: SUKHNA_LAKE, color: '#3e7fa8'}, {ring: LEISURE_VALLEY, color: '#5d8a4a'}, {ring: ROSE_GARDEN, color: '#5d8a4a'}, {ring: SHANTI_KUNJ, color: '#5d8a4a'},
    {ring: ROCK_GARDEN, color: '#6f7d52'}]},
  // v2 (C2.9): the owner's Earth Studio render of chandigarh_city_human_body_v1.esp, 1,733 JPEG frames in
  // public/ges/chandigarh_v1/ (gitignored: 3.1 GB); lens 20.0° vertical, as planned
  // the ground under the overlays (C2.9): Earth Studio's terrain, fitted on roundabouts in tilted frames (Sector 16/17
  // corner 375 m at frame 900, the Capitol road 388 m at frame 510), rising 5 m per km towards the hills
  ground: (lon, lat) => 376 + 0.005 * toC([lon, lat])[1],
  look: 'clean',   // v3 (C2.10)
  bed: {file: 'music_v2.mp3', gain: -10},   // v3: Eleven Music, 7 sections on the beats (audio/music_v2_plan.json)
  ges: {dir: 'ges/chandigarh_v1', prefix: 'chandigarh_city_human_body_v1_', digits: 4, ext: 'jpeg', track: TRACK as Track,
    retime: RETIME,   // see RETIME above   // (in footage time: the v2 voice's clock)
    // v3: the content-aware clock: fast flies play at 1x with whole frames, the stretch goes to slow and held moments
    clock: contentClock(CLOCK, MOTION as number[], 30, RETIME.map((r) => [r.from, r.to] as [number, number])), motion: MOTION as number[]}};

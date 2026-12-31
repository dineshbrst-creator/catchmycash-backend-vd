// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps). The story is 1,500 frames (50 s: 48 s of the kit + the new line about the 200 fish); the follow card (150 frames) stands before its last 12 frames, in which the first picture comes back, so the reel loops.
// The files of the 3D frames carry the reel frame, only the fish scene counts from 160: PUBLIC_DIR/<model>/<letter><frame>.jpg; icons: PUBLIC_DIR/icons/k1-9.webp (blender/build_icons.py).
export type Seg = {id: string; a: number; b: number; kind: 'model' | 'map'; src: string; zero?: number; back?: boolean};      // zero = the reel frame of the first picture; back = played backwards, zero = the reel frame of picture 0
export const STORY = 1500, CARD = 1488, CARD_LEN = 150;
export const SEGS: Seg[] = [
  {id: 'H01', a: 0, b: 116, kind: 'model', src: 'h'},                       // a misty morning: what floats there? Then the camera shoots up until it looks straight down
  {id: 'E01', a: 116, b: 163, kind: 'map', src: '01_Raft_to_Space', zero: 114},      // the real satellite picture takes over at the same size and speed: still visible from 3.6 km of picture width
  {id: 'M01', a: 163, b: 244, kind: 'model', src: 'm', zero: 160},          // the hint: under the plant, a rohu comes out of the dark
  {id: 'E01r', a: 244, b: 284, kind: 'map', src: '01_Raft_to_Space', zero: 286, back: true},      // the same shot backwards: the dive to Dhanas Lake
  {id: 'P01', a: 284, b: 442, kind: 'model', src: 'p'},                     // the answer in daylight: rows of solar panels; "500 kilowatt"
  {id: 'F01', a: 442, b: 536, kind: 'model', src: 'f'},                     // late afternoon: light runs through the panels, the three fountains rise
  {id: 'O01', a: 536, b: 772, kind: 'model', src: 'o'},                     // under water: 200 fish at the surface, the last bubble of oxygen; then the drops of the fountains bring air
  {id: 'E03', a: 772, b: 998, kind: 'map', src: '03_Four_Km', zero: 772},   // the second question: made here, paid there, no cable between
  {id: 'E02', a: 998, b: 1045, kind: 'map', src: '02_Panel_Site_v2', zero: 996},      // the panels are here ...
  {id: 'B01', a: 1045, b: 1360, kind: 'model', src: 'b'},                   // ... but the credit is in the bill: the big bill, 14 + 1 buildings, one lake
  {id: 'H02', a: 1360, b: 1488, kind: 'model', src: 'e'},                   // back in the mist: "UFO? Ya helipad?"
  {id: 'H03', a: 1488, b: 1500, kind: 'model', src: 'e'},                   // the picture before frame 0
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
export const LAST: Record<string, [number, number]> = {h: [0, 124], m: [0, 92], p: [281, 441], f: [436, 541], o: [530, 776], b: [1040, 1364], e: [1354, 1499]};       // the frames each 3D scene has
/** file number of a 3D picture; under a soft change a scene goes on as long as it has pictures */
export const modelFrame = (id: string, f: number) => { const s = SEGS.find((q) => q.id === id)!, [lo, hi] = LAST[s.src] ?? [0, 0]; return Math.min(hi, Math.max(lo, f - (s.zero ?? 0))); };
export const LEN: Record<string, number> = {'01_Raft_to_Space': 66, '02_Panel_Site_v2': 72, '03_Four_Km': 240};
/** picture number of a map shot */
export const mapFrame = (id: string, f: number) => { const s = SEGS.find((q) => q.id === id)!; return Math.min(LEN[s.src] - 1, Math.max(0, s.back ? s.zero! - f : f - s.zero!)); };
/** soft changes: first and last frame of the blend */
export const FADES: [number, number][] = [[114, 118], [282, 286], [1356, 1362]];
/** hard cuts under a burst of bubbles: into the water, out of the water */
export const BURSTS = [163, 244, 536, 772] as const;

// ------------------------------------------------------------------ hook 1: what floats there? Seen from space. The hint: fish
export const HOOK = {ask: [-9, 88], small: 'Chandigarh ki ek jheel par', big: ['YE KYA TAIR', 'RAHA HAI?'],
  guess: [{a: 57, b: 90, t: 'UFO?', x: 262, y: 1236, to: [330, 1080]}, {a: 68, b: 90, t: 'Helipad?', x: 770, y: 1256, to: [700, 1066]}],
  hint: [170, 240], sign: 'HINT', lamp: 207} as const;
export const SIZE = {a: 97, b: 128, t: '≈ 75 m'} as const;                 // the size across, on the 3D picture and on over the change to the real one
export const RING = {a: 124, b: 163, a2: 244, b2: 283} as const;           // the ring stays when the plant gets small
export const SAT = {a: 119, b: 166, label: 'Satellite ki asli tasveer', say: [118, 163]} as const;
export const HERE = {a: 139, b: 163, t: 'Ye raha!'} as const;
/** the three marks at the top right: what this reel still owes the viewer. at = the frame when it is solved */
export const MARKS = {a: 232, b: 1376, list: [{n: 1, at: 330}, {n: 2, at: 758}, {n: 3, at: 1348}]} as const;

// ------------------------------------------------------------------ hook 2, on the real map: the power is made here, the bill gets smaller 4 km away, and there is no cable. How?
export const TWIST = {a: 780, b: 809, slam: 785, t: 'ASLI TWIST!'} as const;
export const BOLT = {a: 809, hit: 818, tag: [824, 852], b: 998} as const;
export const BILL = {a: 849, go: 858, there: 910, b: 998} as const;       // it leaves the plant at "bill" and stands in Sector 9 at "door!"
export const FAR = {a: 866, km: 888, b: 926, t: '≈ 4 km', sub: 'seedhi line mein', area: [896, 998], tag: [912, 972]} as const;
export const CABLE = {a: 924, full: 940, cut: 957, b: 975, ask: 932, q: 'ALAG TAAR?', t: 'NAHI!'} as const;      // the cable is there only to be cut: there is none
export const HOW = {a: 972, b: 998, t: 'KAISE?'} as const;

// ------------------------------------------------------------------ the middle: the power, fountains, fish, oxygen
/** an electricity meter with three drums that spin while the voice says "peak capacity" and stop on 5, 0, 0 */
export const METER = {a: 366, b: 442, spin: 374, stop: [405, 410, 415], digits: [5, 0, 0], t: 'KILOWATT', sub: 'peak capacity'} as const;
/** heights that count up with the water: [when the jet starts, when it is up, metres, side of the measuring line] (blender/fountain_points.json) */
export const JETS = {a: 478, b: 534, list: [{k: 'tall', t0: 470, t1: 512, m: 25, dx: 74}, {k: 'left', t0: 476, t1: 506, m: 13, dx: -128}, {k: 'right', t0: 482, t1: 512, m: 13, dx: 92}]} as const;
/** the tube with oxygen: it empties while the voice names the cause and fills while the fountains mix air in. A drawing, no measured value */
export const AIR = {a: 664, low: 700, up: [714, 764], b: 768} as const;
// ------------------------------------------------------------------ the answer to "KAISE?": the panels are here, the credit is in the bill
export const SITE = {a: 999, b: 1045, t: 'Panel yahaan', say: 1004} as const;
/** the buildings pop up between first and last (blender/build_credit.py has the same frames); the golden one is number 15 */
export const COUNT = {a: 1147, first: 1147, last: 1194, n: 14, b: 1213, sub: 'Forest Department ki buildings'} as const;
export const PLUS = {a: 1217, b: 1284, t: '+1', sub: 'UT Secretariat ki building', say: 1236} as const;
export const SUM = {a: 1292, two: 1324, b: 1357, one: '1 JHEEL', all: '15 BUILDINGS KE BILL'} as const;
// ------------------------------------------------------------------ the end: what did you think it was?
export const END = {ask: [1374, 1412], text: 'Maine socha tha…', ufo: [1413, 1444], pad: [1447, 1482]} as const;

export const CHIPS: [number, number, string][] = [[0, 116, 'AI + 3D VISUAL'], [116, 163, 'MAP VIEW'], [163, 244, 'AI + 3D VISUAL'], [244, 284, 'MAP VIEW'], [284, 772, 'AI + 3D VISUAL'], [772, 1045, 'MAP VIEW'], [1045, 1140, 'AI + 3D VISUAL'], [1140, 1360, 'AI + 3D VISUAL · symbolic'], [1360, 1500, 'AI + 3D VISUAL']];
/** one title at a time, y 296-500: a big name and a small line under it */
export const TITLES: {a: number; b: number; t: string; sub?: string; col?: 'gold'; size?: number}[] = [
  {a: 250, b: 300, t: 'DHANAS LAKE', sub: 'Chandigarh', col: 'gold', size: 118}, {a: 324, b: 356, t: 'SOLAR PANEL!', col: 'gold', size: 112},
  {a: 480, b: 534, t: '3 FAVVAARE', sub: 'isi plant ki bijli se', col: 'gold', size: 118},
  {a: 556, b: 610, t: 'AUGUST 2019', col: 'gold', size: 112}, {a: 613, b: 660, t: '≈ 200 MACHHLIYAN', sub: 'mar gayi thi', size: 92}, {a: 673, b: 707, t: 'OXYGEN KI KAMI', sub: 'lab report, 2019', col: 'gold', size: 100}, {a: 728, b: 770, t: 'HAWA + PAANI', sub: 'favvaare ka kaam', col: 'gold', size: 112},
  {a: 1084, b: 1138, t: 'CREDIT SE!', col: 'gold', size: 118},
];
// the two hooks cut out of the reel: [first frame, frames]
export const HOOK1 = [0, 346] as const, HOOK2 = [772, 226] as const;

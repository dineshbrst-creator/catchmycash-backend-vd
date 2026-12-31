// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps). The story is 1,640 frames (54.7 s: 48 s of the kit, the line about the 200 fish, and the second secret of 140 frames, which the owner asked for on 2026-12-31); the follow scene (160 frames) stands before its
// last 12 frames, in which the first picture comes back, so the reel loops. Together exactly 60 s.
// The files of the 3D frames: PUBLIC_DIR/<model>/<letter><frame>.jpg. The opening carries the reel frame, the fish scene counts from 160; every scene behind the second secret carries the reel frame of the first draft = the reel frame - LATER. Icons: PUBLIC_DIR/icons/k1-11.webp (blender/build_icons.py; 10 and 11 = the padlock, shut and open).
export type Seg = {id: string; a: number; b: number; kind: 'model' | 'map'; src: string; zero?: number; back?: boolean};      // zero = the reel frame of the first picture; back = played backwards, zero = the reel frame of picture 0
export const LATER = 140, STORY = 1640, CARD = 1628, CARD_LEN = 160;
export const SEGS: Seg[] = [
  {id: 'H01', a: 0, b: 116, kind: 'model', src: 'h'},                       // a misty morning: what floats there? Then the camera shoots up until it looks straight down
  {id: 'E01', a: 116, b: 163, kind: 'map', src: '01_Raft_to_Space', zero: 114},      // the real satellite picture takes over at the same size and speed: still visible from 3.6 km of picture width
  {id: 'M01', a: 163, b: 384, kind: 'model', src: 'm', zero: 160},          // the hint: under the plant, a rohu comes out of the dark. The second secret: it leads us to 15 small houses on the bed of the lake; two chains, a padlock, the lights go out
  {id: 'E01r', a: 384, b: 424, kind: 'map', src: '01_Raft_to_Space', zero: 426, back: true},      // the same shot backwards: the dive to Dhanas Lake
  {id: 'P01', a: 424, b: 582, kind: 'model', src: 'p', zero: LATER},        // the answer in daylight: rows of solar panels; "500 kilowatt"
  {id: 'F01', a: 582, b: 676, kind: 'model', src: 'f', zero: LATER},        // late afternoon: light runs through the panels, the three fountains rise
  {id: 'O01', a: 676, b: 912, kind: 'model', src: 'o', zero: LATER},        // under water: 200 fish at the surface, the last bubble of oxygen; then the drops of the fountains bring air
  {id: 'E03', a: 912, b: 1138, kind: 'map', src: '03_Four_Km', zero: 912},  // the twist: made here, paid there, no cable between
  {id: 'E02', a: 1138, b: 1185, kind: 'map', src: '02_Panel_Site_v2', zero: 1136},    // the panels are here ...
  {id: 'B01', a: 1185, b: 1500, kind: 'model', src: 'b', zero: LATER},      // ... but the credit is in the bill: the big bill, 14 + 1 buildings, one lake. The second secret is out
  {id: 'H02', a: 1500, b: 1628, kind: 'model', src: 'e', zero: LATER},      // back in the mist: "UFO? Ya helipad?"
  {id: 'H03', a: 1628, b: 1640, kind: 'model', src: 'e', zero: LATER},      // the picture before frame 0
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
export const LAST: Record<string, [number, number]> = {h: [0, 124], m: [0, 228], p: [281, 441], f: [436, 541], o: [530, 776], b: [1040, 1364], e: [1354, 1499], c: [0, 160]};       // the frames each 3D scene has; c = the follow scene
/** file number of a 3D picture; under a soft change a scene goes on as long as it has pictures */
export const modelFrame = (id: string, f: number) => { const s = SEGS.find((q) => q.id === id)!, [lo, hi] = LAST[s.src] ?? [0, 0]; return Math.min(hi, Math.max(lo, f - (s.zero ?? 0))); };
export const LEN: Record<string, number> = {'01_Raft_to_Space': 66, '02_Panel_Site_v2': 72, '03_Four_Km': 240};
/** picture number of a map shot */
export const mapFrame = (id: string, f: number) => { const s = SEGS.find((q) => q.id === id)!; return Math.min(LEN[s.src] - 1, Math.max(0, s.back ? s.zero! - f : f - s.zero!)); };
/** soft changes: first and last frame of the blend */
export const FADES: [number, number][] = [[114, 118], [422, 426], [1496, 1502]];
/** hard cuts under a burst of bubbles: into the water, out of the water */
export const BURSTS = [163, 384, 676, 912] as const;

// ------------------------------------------------------------------ hook 1: what floats there? Seen from space. The hint: fish
export const HOOK = {ask: [-9, 88], small: 'Chandigarh ki ek jheel par', big: ['YE KYA TAIR', 'RAHA HAI?'],
  guess: [{a: 57, b: 90, t: 'UFO?', x: 262, y: 1236, to: [330, 1080]}, {a: 68, b: 90, t: 'Helipad?', x: 770, y: 1256, to: [700, 1066]}],
  hint: [170, 240], sign: 'HINT', lamp: 207} as const;
export const SIZE = {a: 97, b: 128, t: '≈ 75 m'} as const;                 // the size across, on the 3D picture and on over the change to the real one
export const RING = {a: 124, b: 163, a2: 384, b2: 423} as const;           // the ring stays when the plant gets small
export const SAT = {a: 119, b: 166, label: 'Satellite ki asli tasveer', say: [118, 163]} as const;
export const HERE = {a: 139, b: 163, t: 'Ye raha!'} as const;
/** the second secret (blender/build_fish.py has the same beats, 160 frames earlier): the words, the frame in which the lock snaps shut, and when a small copy of it flies up to the marks (its way: blender/secret_points.json) */
export const SECRET = {ask: [256, 312], t: 'DOOSRA RAAZ?', snap: 334, when: [347, 383], big: 'KHULEGA…', sub: 'sabse aakhir mein!', fly: [342, 360]} as const;
/** the three marks at the top right: what this reel still owes the viewer. at = the frame when it is solved. The third is the padlock: it arrives when it has snapped shut and opens, big, when the voice names building number 15 */
export const MARKS = {a: 232, b: 1516, list: [{n: 1, at: 470}, {n: 2, at: 898}, {n: 3, at: 1376}], open: {a: 1362, b: 1424, x: 900, y: 890, t: 'KHULA!', sub: 'doosra raaz'}} as const;

// ------------------------------------------------------------------ hook 2, on the real map: the power is made here, the bill gets smaller 4 km away, and there is no cable. How?
export const TWIST = {a: 920, b: 949, slam: 925, t: 'ASLI TWIST!'} as const;
export const BOLT = {a: 949, hit: 958, tag: [964, 992], b: 1138} as const;
export const BILL = {a: 989, go: 998, there: 1050, b: 1138} as const;       // it leaves the plant at "bill" and stands in Sector 9 at "door!"
export const FAR = {a: 1006, km: 1028, b: 1066, t: '≈ 4 km', sub: 'seedhi line mein', area: [1036, 1138], tag: [1052, 1112]} as const;
export const CABLE = {a: 1064, full: 1080, cut: 1097, b: 1115, ask: 1072, q: 'ALAG TAAR?', t: 'NAHI!'} as const;      // the cable is there only to be cut: there is none
export const HOW = {a: 1112, b: 1138, t: 'KAISE?'} as const;

// ------------------------------------------------------------------ the middle: the power, fountains, fish, oxygen
/** an electricity meter with three drums that spin while the voice says "peak capacity" and stop on 5, 0, 0 */
export const METER = {a: 506, b: 582, spin: 514, stop: [545, 550, 555], digits: [5, 0, 0], t: 'KILOWATT', sub: 'peak capacity'} as const;
/** heights that count up with the water: [when the jet starts, when it is up, metres, side of the measuring line] (blender/fountain_points.json) */
export const JETS = {a: 618, b: 674, list: [{k: 'tall', t0: 610, t1: 652, m: 25, dx: 74}, {k: 'left', t0: 616, t1: 646, m: 13, dx: -128}, {k: 'right', t0: 622, t1: 652, m: 13, dx: 92}]} as const;
/** the tube with oxygen: it empties while the voice names the cause and fills while the fountains mix air in. A drawing, no measured value */
export const AIR = {a: 804, low: 840, up: [854, 904], b: 908} as const;
// ------------------------------------------------------------------ the answer to "KAISE?": the panels are here, the credit is in the bill
export const SITE = {a: 1139, b: 1185, t: 'Panel yahaan', say: 1144} as const;
/** the buildings pop up between first and last (blender/build_credit.py has the same frames); the golden one is number 15 */
export const COUNT = {a: 1287, first: 1287, last: 1334, n: 14, b: 1353, sub: 'Forest Department ki buildings'} as const;
export const PLUS = {a: 1357, b: 1424, t: '+1', sub: 'UT Secretariat ki building', say: 1376} as const;
export const SUM = {a: 1432, two: 1464, b: 1497, one: '1 JHEEL', all: '15 BUILDINGS KE BILL'} as const;
// ------------------------------------------------------------------ the end: what did you think it was?
export const END = {ask: [1514, 1552], text: 'Maine socha tha…', ufo: [1553, 1584], pad: [1587, 1622]} as const;

// ------------------------------------------------------------------ follow and subscribe: a scene of its own (blender/build_follow.py has the same beats). All numbers count from CARD
/** lead: picture t of the scene is file t + lead; from `cut` on the files 0 to lead-1 fly back into the picture that comes after the card. hit: a rohu's tail strikes "+ FOLLOW" and "SUBSCRIBE"; ding: the bell; back: the buttons turn round again, "ab aapki baari!"; arrow: it points to the place where both apps have the real button */
export const CALL = {lead: 14, up: 8, hit: [40, 70], ding: 90, back: 105, arrow: [107, 141], down: 137, cut: 146} as const;

export const CHIPS: [number, number, string][] = [[0, 116, 'AI + 3D VISUAL'], [116, 163, 'MAP VIEW'], [163, 264, 'AI + 3D VISUAL'], [264, 384, 'AI + 3D VISUAL · symbolic'], [384, 424, 'MAP VIEW'], [424, 912, 'AI + 3D VISUAL'], [912, 1185, 'MAP VIEW'], [1185, 1280, 'AI + 3D VISUAL'], [1280, 1500, 'AI + 3D VISUAL · symbolic'], [1500, 1640, 'AI + 3D VISUAL']];
/** one title at a time, y 296-500: a big name and a small line under it */
export const TITLES: {a: number; b: number; t: string; sub?: string; col?: 'gold'; size?: number}[] = [
  {a: SECRET.ask[0], b: SECRET.ask[1], t: SECRET.t, col: 'gold', size: 108}, {a: SECRET.when[0], b: SECRET.when[1], t: SECRET.big, sub: SECRET.sub, col: 'gold', size: 112},
  {a: 390, b: 440, t: 'DHANAS LAKE', sub: 'Chandigarh', col: 'gold', size: 118}, {a: 464, b: 496, t: 'SOLAR PANEL!', col: 'gold', size: 112},
  {a: 620, b: 674, t: '3 FAVVAARE', sub: 'isi plant ki bijli se', col: 'gold', size: 118},
  {a: 696, b: 750, t: 'AUGUST 2019', col: 'gold', size: 112}, {a: 753, b: 800, t: '≈ 200 MACHHLIYAN', sub: 'mar gayi thi', size: 92}, {a: 813, b: 847, t: 'OXYGEN KI KAMI', sub: 'lab report, 2019', col: 'gold', size: 100}, {a: 868, b: 910, t: 'HAWA + PAANI', sub: 'favvaare ka kaam', col: 'gold', size: 112},
  {a: 1224, b: 1278, t: 'CREDIT SE!', col: 'gold', size: 118},
];
// the two hooks cut out of the reel: [first frame, frames]
export const HOOK1 = [0, 486] as const, HOOK2 = [912, 226] as const;

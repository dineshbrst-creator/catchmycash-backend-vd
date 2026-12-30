// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps); the story is the kit's 1,860 frames (62 s, story/, compared in check.ts).
// The version with the follow card puts the card (150 frames) before the last 18 frames, in which the camera begins to fall towards the opening picture, so both versions loop.
// Blender's scene frame IS the reel frame (only the hook's files, letter h, count 100 more). 3D frames: PUBLIC_DIR/<model>/<letter><frame>.jpg; the title model n and the icons k have a transparent ground (.webp).
export type Seg = {id: string; a: number; b: number; kind: 'photo' | 'art' | 'model' | 'map' | 'card'; src: string; zero?: number};      // zero = the reel frame of the footage's first picture, if the shot opens later than its footage
export const STORY = 1860, CARD = 1842, CARD_LEN = 150;
export const LIFT = 100, modelFrame = (src: string, f: number) => src === 'h' ? (f >= CARD - 8 ? Math.max(f, CARD) - STORY : f) + LIFT : f;
export const SEGS: Seg[] = [
  {id: 'H01', a: 0, b: 142, kind: 'model', src: 'h'},           // a flood of mud runs down a green valley to the lake (its name floats on it) and begins to turn it brown; the number 190 drops in as a dam: brown behind it, blue in front, SUKHNA turns over to BAANDH?; all of it sinks away while the camera rises into the moving camera of map E1
  {id: 'E1', a: 142, b: 240, kind: 'map', src: 'E1_Lake_to_Forest', zero: 60},
  {id: 'E2', a: 240, b: 390, kind: 'map', src: 'E2_West_Pair'},
  {id: 'A1', a: 390, b: 510, kind: 'art', src: 'runoff'},
  {id: 'L01', a: 510, b: 750, kind: 'model', src: 'l'},         // the kit's Capacity clip as a new 3D view: the lake cut open, 1958 to 1988
  {id: 'P1', a: 750, b: 840, kind: 'photo', src: 'boats'},
  {id: 'T01', a: 840, b: 1200, kind: 'model', src: 't'},        // the kit's Trap clip as a new 3D view: a small dam cut open
  {id: 'G01', a: 1200, b: 1338, kind: 'model', src: 'a'},       // the real land behind the lake in 3D: from Sukhna the camera rises until its whole catchment is seen, 190 marks as a count
  {id: 'E3', a: 1338, b: 1380, kind: 'map', src: 'E3_East_Pair', zero: 1200},
  {id: 'A2', a: 1380, b: 1560, kind: 'art', src: 'wildlife'},
  {id: 'P2', a: 1560, b: 1620, kind: 'photo', src: 'birds'},
  {id: 'E4', a: 1620, b: 1842, kind: 'map', src: 'E4_Return'},
  {id: 'H02', a: 1842, b: 1860, kind: 'model', src: 'h'},       // the same place as a model from the same height, the camera starts to fall: frame 0 follows
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
/** soft changes from one picture to the next: first and last frame of the blend. All other cuts are hard, or hidden by the mud (840). */
export const FADES: [number, number][] = [[136, 143], [385, 394], [505, 513], [746, 753], [1194, 1203], [1332, 1339], [1375, 1384], [1555, 1562], [1615, 1623], [1836, 1843]];
export const MUD = {in: 797, half: 818, up: 834, full: 841, gone: 854} as const;      // "jami mitti": mud rises over the photo, and when it has passed, the small dam stands there

// what the picture is, always on screen, also in the clean version; the kit's own words
export const CHIPS: [number, number, string][] = [
  [0, 140, '3D ILLUSTRATION'], [140, 390, 'SATELLITE MAP / CHANDIGARH'], [390, 510, 'AI ILLUSTRATION'], [510, 750, '3D MODEL / SCALE BADLA HAI'], [750, 846, 'PHOTO / 2012'], [846, 1200, '3D MODEL / SCALE BADLA HAI'],
  [1200, 1336, '3D MAP / OONCHAAI 2.6x KI HAI'], [1336, 1380, 'SATELLITE MAP / SUKHNA CATCHMENT'], [1380, 1560, 'AI ILLUSTRATION'], [1560, 1620, 'PHOTO / SUKHNA LAKE / 2016'], [1620, 1842, 'SATELLITE MAP / CHANDIGARH'], [1842, 1860, '3D ILLUSTRATION'],
];
export const HANDLE = [1762, 1842] as const;
// one headline at a time, y 290-398
export const HEADS: {a: number; b: number; t: string; col?: 'gold' | 'blue' | 'mud'; big?: boolean}[] = [
  {a: -6, b: 80, t: 'Ye mitti kaun rokega?', col: 'mud'}, {a: 178, b: 236, t: 'Kahaan?'}, {a: 284, b: 328, t: 'Is ilaake mein 190!', col: 'gold'}, {a: 330, b: 386, t: 'Ye rahe baandh!', col: 'gold'}, {a: 424, b: 504, t: 'Shivalik ki mitti', col: 'mud'},
  {a: 754, b: 796, t: 'Wajah?'}, {a: 1040, b: 1126, t: 'Mitti yahin baithi', col: 'mud'}, {a: 1136, b: 1194, t: 'Aage kam mitti', col: 'blue'}, {a: 1408, b: 1452, t: 'Ek aur faayda!', col: 'gold'}, {a: 1504, b: 1554, t: 'Jaanwaron ka paani', col: 'blue'}, {a: 1672, b: 1756, t: 'Peeche bhi dekhna!', col: 'gold'},
];
// 1958 -> 1988: the same curve as in blender/build_lake.py (LOST, share), so the number and the mud always agree. Source: Chandigarh State Action Plan on Climate Change 2.0
export const CAP = {y0: 1958, y1: 1988, v0: 8710, v1: 2970, show: 512, roll: [583, 668], big: 674, end: 746} as const;
// small labels at points of the 3D models (blender/*_points.json): from, to, scene, point, side, text
export const TAGS: {a: number; b: number; s: 'lake' | 'trap' | 'area'; p: string; side: 1 | -1 | 0; t: string; sub: string; col: string; r: number}[] = [
  {a: 690, b: 746, s: 'lake', p: 'waterR', side: -1, t: '34% bachi', sub: 'paani ki jagah', col: '#7CF0E6', r: 0}, {a: 698, b: 746, s: 'lake', p: 'mudR', side: -1, t: '66% ghati', sub: 'mitti jam gayi', col: '#FFC36B', r: 0},
  {a: 864, b: 926, s: 'trap', p: 'dam', side: -1, t: 'Chhota baandh', sub: 'jungle ki dhaara par', col: '#FFD98A', r: 50}, {a: 1060, b: 1128, s: 'trap', p: 'mud', side: -1, t: 'Mitti', sub: 'kuch hissa yahin', col: '#FFC36B', r: 0}, {a: 1158, b: 1196, s: 'trap', p: 'lake', side: 1, t: 'Sukhna Lake', sub: 'kam mitti', col: '#7CF0E6', r: -270},
  {a: 1210, b: 1262, s: 'area', p: 'lake', side: 0, t: 'Sukhna Lake', sub: 'yahin se shuru', col: '#8BF3EA', r: 0}, {a: 1282, b: 1334, s: 'area', p: 'note', side: 0, t: '190 nishaan = ginti', sub: 'jagah andaaze se', col: '#FFD98A', r: 0},
];
// the lake's catchment on the owner's maps (places.ts, CATCHMENT): the line starts at the lake and runs round it, the area lights up from the lake outwards
export const AREA: {shot: string; a: number; b: number; out: number}[] = [{shot: 'E2_West_Pair', a: 278, b: 322, out: 392}, {shot: 'E4_Return', a: 1626, b: 1668, out: 1760}];
export const SPEED = {a: 928, b: 1032, drop: [950, 992]} as const;                      // the speed dial over the small dam: "raftaar kam hoti hai" (962-1000)
// the title on map E3: the number comes from blender/build_190.py (n1206-n1380)
// from "small" on it steps back a little and leaves the place below it to the real dams
export const TITLE = {small: [1256, 1276], k: .72, a: 1206, plate: 1244, sub: 1290, b: 1374, t: 'SILT RETENTION DAMS', s: 'Poore catchment ka reported total'} as const;

// the icons on the maps (blender/build_toys.py, build_pin.py): 0 swan boat = Sukhna Lake, 1 small dam, 2 drop (1 and 2 only on the follow card), 3 eyes, 4 pin = the wall of a real dam. Points are real places (places.ts)
export const BOAT: {shot: string; a: number; b: number; w: [number, number]}[] = [{shot: 'E1_Lake_to_Forest', a: 146, b: 240, w: [330, 230]}, {shot: 'E2_West_Pair', a: 240, b: 296, w: [230, 230]}, {shot: 'E4_Return', a: 1634, b: 1842, w: [220, 330]}];
export const LAKE_TAG: [number, number][] = [[150, 200], [1650, 1758]];
export const LENS = {a: 146, b: 242} as const;                                          // the magnifying glass searches the forest while the voice asks "kahaan?"; it enlarges the real picture
export const EYES: {a: number; b: number; look: number; x: number; y: number; w: number}[] = [{a: 246, b: 326, look: 292, x: 640, y: 700, w: 330}, {a: 1660, b: 1712, look: 1674, x: 250, y: 590, w: 260}];
// real dams (dam = key in DAMS): first the wall lights up, then the pin lands on it. From WALLS on, every known wall in the picture is drawn, also those without a pin (their pins would cover each other)
export const PINS: {shot: string; dam: number; at: number}[] = [
  {shot: 'E2_West_Pair', dam: 18, at: 326}, {shot: 'E2_West_Pair', dam: 11, at: 332}, {shot: 'E2_West_Pair', dam: 13, at: 338}, {shot: 'E2_West_Pair', dam: 15, at: 344},
  {shot: 'E3_East_Pair', dam: 5, at: 1344}, {shot: 'E3_East_Pair', dam: 6, at: 1346}, {shot: 'E3_East_Pair', dam: 7, at: 1348},
  {shot: 'E4_Return', dam: 10, at: 1676}, {shot: 'E4_Return', dam: 6, at: 1680}, {shot: 'E4_Return', dam: 0, at: 1684}, {shot: 'E4_Return', dam: 1, at: 1688}, {shot: 'E4_Return', dam: 4, at: 1692}, {shot: 'E4_Return', dam: 15, at: 1696}, {shot: 'E4_Return', dam: 11, at: 1700}, {shot: 'E4_Return', dam: 18, at: 1704}, {shot: 'E4_Return', dam: 16, at: 1708},      // from the far hills to the lake: the eastern ones leave the picture first
];
export const PIN_W: Record<string, number> = {E2_West_Pair: 180, E3_East_Pair: 156, E4_Return: 92}, WALLS: Record<string, number> = {E2_West_Pair: 320, E3_East_Pair: 1339, E4_Return: 1670};
export const PINS_OUT: Record<string, [number, number]> = {E4_Return: [1748, 1758]};         // before the lake fills the picture
// names from the published table (places.ts, "sampled"); they are examples, never "some of the 190"
export const DAM_TAGS: {a: number; b: number; shot: string; dams: number[]; dx: number; dy: number; t: string; sub: string}[] = [
  {a: 334, b: 385, shot: 'E2_West_Pair', dams: [18], dx: 0, dy: 70, t: 'Majla Wala', sub: 'Dam No. 3'}, {a: 350, b: 385, shot: 'E2_West_Pair', dams: [15], dx: 60, dy: 70, t: 'Julahe Wala', sub: 'Dam No. 4'},
  {a: 1350, b: 1378, shot: 'E3_East_Pair', dams: [6, 7], dx: 0, dy: 150, t: 'Kandalewla', sub: 'Dam No. 1 aur No. 2'}, {a: 1708, b: 1747, shot: 'E4_Return', dams: [18, 15], dx: 60, dy: 120, t: 'Ye sab baandh hain', sub: 'satellite mein dikhte hain'},
];
export const BAR = {a: 1762, b: 1842, t: 'Kabhi ye baandh dekhe hain?'} as const;
export const BEAT = {tap: CARD + 113, out: CARD + 136} as const;

// the kit's own timeline (02_CLAUDE_AFTER_RENDER.txt), in frames
export const KIT: [number, number][] = [[0, 60], [60, 240], [240, 390], [390, 510], [510, 750], [750, 840], [840, 1200], [1200, 1380], [1380, 1560], [1560, 1620], [1620, 1860]];

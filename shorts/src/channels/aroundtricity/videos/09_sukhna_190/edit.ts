// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps); the story is the kit's 1,860 frames (62 s, story/, compared in check.ts).
// The version with the follow card puts the card (150 frames) before the last 18 frames, in which the camera begins to fall towards the opening picture, so both versions loop.
// Blender's scene frame IS the reel frame (only the hook's files, letter h, count 100 more). 3D frames: PUBLIC_DIR/<model>/<letter><frame>.jpg; the title model n and the icons k have a transparent ground (.webp).
export type Seg = {id: string; a: number; b: number; kind: 'photo' | 'art' | 'model' | 'map' | 'card'; src: string};
export const STORY = 1860, CARD = 1842, CARD_LEN = 150;
export const LIFT = 100, modelFrame = (src: string, f: number) => src === 'h' ? (f >= CARD - 8 ? Math.max(f, CARD) - STORY : f) + LIFT : f;
export const SEGS: Seg[] = [
  {id: 'H01', a: 0, b: 60, kind: 'model', src: 'h'},            // the number 190 as a dam behind the lake; the dam sinks, the forest closes, the camera stands over the lake exactly like map E1
  {id: 'E1', a: 60, b: 240, kind: 'map', src: 'E1_Lake_to_Forest'},
  {id: 'E2', a: 240, b: 390, kind: 'map', src: 'E2_West_Pair'},
  {id: 'A1', a: 390, b: 510, kind: 'art', src: 'runoff'},
  {id: 'L01', a: 510, b: 750, kind: 'model', src: 'l'},         // the kit's Capacity clip as a new 3D view: the lake cut open, 1958 to 1988
  {id: 'P1', a: 750, b: 840, kind: 'photo', src: 'boats'},
  {id: 'T01', a: 840, b: 1200, kind: 'model', src: 't'},        // the kit's Trap clip as a new 3D view: a small dam cut open
  {id: 'E3', a: 1200, b: 1380, kind: 'map', src: 'E3_East_Pair'},
  {id: 'A2', a: 1380, b: 1560, kind: 'art', src: 'wildlife'},
  {id: 'P2', a: 1560, b: 1620, kind: 'photo', src: 'birds'},
  {id: 'E4', a: 1620, b: 1842, kind: 'map', src: 'E4_Return'},
  {id: 'H02', a: 1842, b: 1860, kind: 'model', src: 'h'},       // the same place as a model from the same height, the camera starts to fall: frame 0 follows
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
/** soft changes from one picture to the next: first and last frame of the blend. All other cuts are hard, or hidden by the mud (840). */
export const FADES: [number, number][] = [[54, 60], [385, 394], [505, 513], [746, 753], [1194, 1203], [1375, 1384], [1555, 1562], [1615, 1623], [1836, 1843]];
export const MUD = {in: 797, half: 818, up: 834, full: 841, gone: 854} as const;      // "jami mitti": mud rises over the photo, and when it has passed, the small dam stands there

// what the picture is, always on screen, also in the clean version; the kit's own words
export const CHIPS: [number, number, string][] = [
  [0, 58, '3D ILLUSTRATION'], [58, 390, 'SATELLITE MAP / CHANDIGARH'], [390, 510, 'AI ILLUSTRATION'], [510, 750, '3D MODEL / SCALE BADLA HAI'], [750, 846, 'PHOTO / 2012'], [846, 1200, '3D MODEL / SCALE BADLA HAI'],
  [1200, 1380, 'SATELLITE MAP / SUKHNA CATCHMENT'], [1380, 1560, 'AI ILLUSTRATION'], [1560, 1620, 'PHOTO / SUKHNA LAKE / 2016'], [1620, 1842, 'SATELLITE MAP / CHANDIGARH'], [1842, 1860, '3D ILLUSTRATION'],
];
export const HANDLE = [1762, 1842] as const;
// one headline at a time, y 290-398
export const HEADS: {a: number; b: number; t: string; col?: 'gold' | 'blue' | 'mud'; big?: boolean}[] = [
  {a: 84, b: 142, t: '190 BAANDH?', col: 'gold', big: true}, {a: 178, b: 236, t: 'Kahaan?'}, {a: 330, b: 386, t: 'Jungle mein paani!', col: 'blue'}, {a: 424, b: 504, t: 'Shivalik ki mitti', col: 'mud'},
  {a: 754, b: 796, t: 'Wajah?'}, {a: 1040, b: 1126, t: 'Mitti yahin baithi', col: 'mud'}, {a: 1136, b: 1194, t: 'Aage kam mitti', col: 'blue'}, {a: 1408, b: 1452, t: 'Ek aur faayda!', col: 'gold'}, {a: 1504, b: 1554, t: 'Jaanwaron ka paani', col: 'blue'}, {a: 1672, b: 1756, t: 'Peeche bhi dekhna!', col: 'gold'},
];
// 1958 -> 1988: the same curve as in blender/build_lake.py (LOST, share), so the number and the mud always agree. Source: Chandigarh State Action Plan on Climate Change 2.0
export const CAP = {y0: 1958, y1: 1988, v0: 8710, v1: 2970, show: 512, roll: [583, 668], big: 674, end: 746} as const;
// small labels at points of the 3D models (blender/*_points.json): from, to, scene, point, side, text
export const TAGS: {a: number; b: number; s: 'lake' | 'trap'; p: string; side: 1 | -1; t: string; sub: string; col: string; r: number}[] = [
  {a: 690, b: 746, s: 'lake', p: 'waterR', side: -1, t: '34% bachi', sub: 'paani ki jagah', col: '#7CF0E6', r: 0}, {a: 698, b: 746, s: 'lake', p: 'mudR', side: -1, t: '66% ghati', sub: 'mitti jam gayi', col: '#FFC36B', r: 0},
  {a: 864, b: 926, s: 'trap', p: 'dam', side: -1, t: 'Chhota baandh', sub: 'jungle ki dhaara par', col: '#FFD98A', r: 50}, {a: 1060, b: 1128, s: 'trap', p: 'mud', side: -1, t: 'Mitti', sub: 'kuch hissa yahin', col: '#FFC36B', r: 0}, {a: 1158, b: 1196, s: 'trap', p: 'lake', side: 1, t: 'Sukhna Lake', sub: 'kam mitti', col: '#7CF0E6', r: -270},
];
export const SPEED = {a: 928, b: 1032, drop: [950, 992]} as const;                      // the speed dial over the small dam: "raftaar kam hoti hai" (962-1000)
// the title on map E3: the number comes from blender/build_190.py (n1206-n1380)
export const TITLE = {a: 1206, plate: 1244, sub: 1290, b: 1374, t: 'SILT RETENTION DAMS', s: 'Poore catchment ka reported total'} as const;

// the icons on the maps (blender/build_toys.py): 0 swan boat = Sukhna Lake, 1 small dam, 2 drop = water you can see, 3 eyes. Points are real places (places.ts); pond = index in PONDS
export const BOAT: {shot: string; a: number; b: number; w: [number, number]}[] = [{shot: 'E1_Lake_to_Forest', a: 62, b: 240, w: [330, 230]}, {shot: 'E2_West_Pair', a: 240, b: 296, w: [230, 230]}, {shot: 'E4_Return', a: 1634, b: 1842, w: [220, 330]}];
export const LAKE_TAG: [number, number][] = [[68, 172], [1650, 1758]];
export const LENS = {a: 146, b: 242} as const;                                          // the magnifying glass searches the forest while the voice asks "kahaan?"; it enlarges the real picture
export const EYES: {a: number; b: number; look: number; x: number; y: number; w: number}[] = [{a: 246, b: 330, look: 292, x: 640, y: 700, w: 330}, {a: 1660, b: 1706, look: 1674, x: 700, y: 700, w: 300}];
export const DROPS: {shot: string; pond: number; at: number}[] = [
  {shot: 'E2_West_Pair', pond: 15, at: 334}, {shot: 'E2_West_Pair', pond: 13, at: 340}, {shot: 'E2_West_Pair', pond: 11, at: 346}, {shot: 'E2_West_Pair', pond: 18, at: 351},
  {shot: 'E3_East_Pair', pond: 6, at: 1318}, {shot: 'E3_East_Pair', pond: 7, at: 1324}, {shot: 'E3_East_Pair', pond: 9, at: 1336},
  {shot: 'E4_Return', pond: 4, at: 1704}, {shot: 'E4_Return', pond: 16, at: 1712}, {shot: 'E4_Return', pond: 15, at: 1716},
];
export const DROP_W: Record<string, number> = {E2_West_Pair: 158, E3_East_Pair: 140, E4_Return: 116};
export const DROPS_OUT: Record<string, [number, number]> = {E4_Return: [1748, 1758]};       // before the lake fills the picture
export const WATER_TAG: {a: number; b: number; shot: string; pond: number; dy: number}[] = [{a: 1338, b: 1376, shot: 'E3_East_Pair', pond: 6, dy: 62}];
export const BAR = {a: 1762, b: 1842, t: 'Kabhi ye baandh dekhe hain?'} as const;
export const BEAT = {tap: CARD + 113, out: CARD + 136} as const;

// the kit's own timeline (02_CLAUDE_AFTER_RENDER.txt), in frames
export const KIT: [number, number][] = [[0, 60], [60, 240], [240, 390], [390, 510], [510, 750], [750, 840], [840, 1200], [1200, 1380], [1380, 1560], [1560, 1620], [1620, 1860]];

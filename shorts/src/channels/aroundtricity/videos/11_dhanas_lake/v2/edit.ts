// "Raaz", the short version of the Dhanas Lake reel (35.2 s). One question, asked at the end of the hook, answered only at frame 828: where does the electricity come from?
// Until then no word and no picture names or shows the solar panels: the 3D scenes before it are built without them, and on the two Google Earth flights a golden "?" stands on the plant (a drawn sign on the map, like a pin; it never comes near Google's logo or the provider's name).
// Every number is a frame of the reel (30 fps). Word times: audio/words.json (audio/place_raaz.py).
export type Seg = {id: string; a: number; b: number; kind: 'model' | 'map'; src: string; zero: number};      // picture number = reel frame - zero
export const LEN = 1056;
export const SEGS: Seg[] = [
  {id: 'R', a: 0, b: 322, kind: 'model', src: 'r', zero: 0},                 // the sign, the power cut, lightning out of the lake, no dam, no power house, the golden "?" (blender/build_raaz.py)
  {id: 'E1', a: 322, b: 452, kind: 'map', src: '01_Lake_Dive', zero: 322},   // from high above the city down to the lake
  {id: 'F', a: 452, b: 526, kind: 'model', src: 'f', zero: -16},             // the three fountains (v1's pictures; from 468 on there is no panel in them)
  {id: 'L', a: 526, b: 618, kind: 'model', src: 'l', zero: 526},             // the lightning switches on fifteen houses (blender/build_bolt.py)
  {id: 'E2', a: 618, b: 743, kind: 'map', src: '02_Lake_to_Sector9', zero: 610},      // to Sector 9
  {id: 'M', a: 743, b: 833, kind: 'model', src: 'm', zero: 743},             // the lake at dawn: a floating path leads into a bank of mist that hides the plant until "poora" (v2/mist.py on v1's pictures)
  {id: 'H', a: 833, b: 860, kind: 'model', src: 'h', zero: 743},             // the camera shoots up: the floating solar plant
  {id: 'P', a: 860, b: 945, kind: 'model', src: 'p', zero: 576},             // down to the panels: 500 kilowatt
  {id: 'C', a: 945, b: LEN, kind: 'model', src: 'c', zero: 921},             // follow and subscribe
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
export const HAVE: Record<string, [number, number]> = {r: [0, 322], f: [468, 541], l: [0, 168], m: [0, 90], h: [0, 124], p: [282, 441], c: [0, 160], '01_Lake_Dive': [0, 129], '02_Lake_to_Sector9': [0, 199]};
export const picture = (s: Seg, f: number) => { const [lo, hi] = HAVE[s.src]; return Math.min(hi, Math.max(lo, f - s.zero)); };
/** soft changes: first and last frame */
export const BLENDS: [number, number][] = [[740, 747], [858, 862]];
/** flashes that hide a cut: [frame, strength, colour] */
export const FLASHES: [number, number, 'warm' | 'blue'][] = [[322, 1, 'warm'], [452, .55, 'warm'], [526, .8, 'blue'], [618, .7, 'blue'], [945, .6, 'warm']];
export const ANSWER = 828;
export const CHIPS: [number, number, string][] = [[0, 322, 'AI + 3D VISUAL · symbolic'], [322, 452, 'MAP VIEW'], [452, 526, 'AI + 3D VISUAL'], [526, 618, 'AI + 3D VISUAL · symbolic'], [618, 743, 'MAP VIEW'], [743, LEN, 'AI + 3D VISUAL']];
export const TITLES: {a: number; b: number; t: string; sub?: string; col?: 'gold'; size?: number}[] = [
  {a: -9, b: 47, t: '1 JHEEL. 1 RAAZ.', col: 'gold', size: 96},
  {a: 192, b: 214, t: 'DAM SE?', size: 150}, {a: 238, b: 258, t: 'POWER HOUSE SE?', size: 94}, {a: 297, b: 322, t: 'KAHAN SE?', sub: 'jawab end mein!', col: 'gold', size: 140},
  {a: 455, b: 524, t: '3 FAVVAARE', sub: 'isi bijli se chale', col: 'gold', size: 124},
  {a: 748, b: 783, t: 'RAAZ KYA HAI?', size: 104}, {a: ANSWER, b: 864, t: 'SOLAR PLANT!', sub: 'paani par tairta hua', col: 'gold', size: 110},
];
/** the red word, on the frame in which the red cross hits (build_raaz.py DAMX, POWX) */
export const NO = [[214, 234], [258, 278]] as const;
/** the name of the lake as a riddle: six empty tiles; on the map they turn over, one letter a time */
export const NAME = {word: 'DHANAS', lake: 'LAKE', a: 56, b: 121, again: 325, end: 384, flip: [334, 337, 340, 343, 346, 349]} as const;
/** the three clues at the top right: no dam, no power house, "?" . at = it leaves the place where it was struck out; the last one lights up in its place and is solved with the answer */
export const CLUES = {list: [{k: 'dam', at: 224, from: [540, 1120]}, {k: 'power', at: 268, from: [540, 1100]}, {k: 'ask', at: 306, from: [966, 242]}], fly: 13, solved: ANSWER + 6, b: 868} as const;
/** the "?" on the map: it covers the plant (r = times the plant's half width) */
export const TOKEN = {r: 1.62, least: 62, hide: [412, 448], t: 'Yahin chhupa hai!'} as const;
export const HITS = [...Array.from({length: 14}, (_, n) => 526 + Math.round(28 + (44 * n) / 13)), 526 + 80];       // houses 1 to 15 get light (build_bolt.py)
export const COUNT = {b: 616, t: 'BUILDINGS', sub: 'ke bijli bill ghate'} as const;
export const FAR = {a: 627, b: 742, go: 8, steps: 112, km: 4.0, t: '≈ 4 km', sub: 'seedhi line mein', area: 716, tag: 720} as const;
export const METER = {a: 864, b: 945, spin: 868, stop: [901, 906, 911], digits: [5, 0, 0], t: 'KILOWATT', sub: 'peak capacity'};
/** the follow scene (blender/build_follow.py counts from its picture 14): tail on FOLLOW, tail on SUBSCRIBE, bell; the arrow shows where the real button is */
export const CALL = {hit: [975, 1005], ding: 1025, arrow: [1004, 1052], out: 1049} as const;

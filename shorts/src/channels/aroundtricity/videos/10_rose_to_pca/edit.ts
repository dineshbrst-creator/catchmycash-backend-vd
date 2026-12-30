// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps); the story is the kit's 1,500 frames (50 s, story/02_AFTER_EARTH.txt).
// The follow card (150 frames) stands before the last 12 frames, in which the first picture comes back, so the reel loops.
// Blender's scene frame IS the reel frame (only the hook's files, letter o, count 100 more, because the loop needs frames before 0). 3D frames: PUBLIC_DIR/<model>/<letter><frame>.jpg; the drop icons: PUBLIC_DIR/icons/k0001-8.webp.
export type Seg = {id: string; a: number; b: number; kind: 'model' | 'map'; src: string; zero?: number};      // zero = the reel frame of the footage's first picture
export const STORY = 1500, CARD = 1488, CARD_LEN = 150, OFF = 100;
export const SEGS: Seg[] = [
  {id: 'O01', a: 0, b: 234, kind: 'model', src: 'o'},           // one shot: a drop falls from a rose; "Ruko!", time stands still; the hint: a stadium lights up inside the drop, then only a question mark is left
  {id: 'E01', a: 234, b: 378, kind: 'map', src: 'E01_Rose_Garden_v2', zero: 231},
  {id: 'G01', a: 378, b: 480, kind: 'model', src: 'g'},         // the drop rolls off a leaf and falls into the stream (451)
  {id: 'E02', a: 480, b: 624, kind: 'map', src: 'E02_Sectors', zero: 475},
  {id: 'E03', a: 624, b: 774, kind: 'map', src: 'E03_PCA_Mohali', zero: 624},
  {id: 'S01', a: 774, b: 894, kind: 'model', src: 's'},         // begins as E03's last picture, evening comes, the stream passes beside the ground and runs on to the horizon
  {id: 'E04', a: 894, b: 1068, kind: 'map', src: 'E04_Beyond_Mohali', zero: 889},
  {id: 'E05', a: 1068, b: 1185, kind: 'map', src: 'E05_Ghaggar', zero: 1065},
  {id: 'R01', a: 1185, b: 1488, kind: 'model', src: 'r'},       // the whole way: from the Ghaggar back to the rose, then all of it with the number
  {id: 'O02', a: 1488, b: 1500, kind: 'model', src: 'o'},       // the frames before 0
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
/** file number of a 3D picture; under a soft change a scene stands still on its first or last picture */
export const modelFrame = (id: string, f: number) => { const s = SEGS.find((q) => q.id === id)!; return s.src === 'o' ? (id === 'O02' ? Math.max(f, CARD) - STORY : Math.min(f, s.b - 1)) + OFF : Math.min(s.b - 1, Math.max(s.a, f)); };
/** soft changes: first and last frame of the blend */
export const FADES: [number, number][] = [[224, 234], [373, 381], [475, 482], [620, 627], [769, 780], [889, 896], [1063, 1070], [1180, 1187]];

// ------------------------------------------------------------------ the hook (the owner's wish: a hint at the start that is paid off at the end)
export const HOOK = {small: 'Rose Garden ki ye boond', big: ['KAHAN TAK', 'JAAYEGI?'], ask: [-9, 86], stop: [87, 116], word: 'RUKO!', slam: 88, hint: [120, 222], sign: 'HINT', lamp: 143,
  vo: 'Rose Garden ki ye boond kahan tak ja sakti hai? Ruko! Ek hint: raaste mein cricket stadium hai, par manzil kuch aur!'} as const;
/** the row of drops at the top right: what the journey has reached. The last one keeps its question mark until the Ghaggar: the hint stays open for 38 seconds */
export const ROW = {a: 238, b: 1300, stops: [{n: 1, at: 246}, {n: 2, at: 522}, {n: 3, at: 572}, {n: 4, at: 744}, {n: 6, at: 1144}], q: 5, empty: 7} as const;

export const CHIPS: [number, number, string][] = [[0, 230, '3D ILLUSTRATION'], [230, 376, 'SATELLITE MAP'], [376, 478, '3D ILLUSTRATION'], [478, 774, 'SATELLITE MAP'], [774, 892, '3D ILLUSTRATION'], [892, 1183, 'SATELLITE MAP'], [1183, 1488, '3D ILLUSTRATION'], [1488, 1500, '3D ILLUSTRATION']];
export const HANDLE = [1392, 1488] as const;
/** one title at a time, y 296-500: a big name and a small line under it */
export const TITLES: {a: number; b: number; t: string; sub?: string; col?: 'gold'; size?: number}[] = [
  {a: 341, b: 406, t: 'N-CHOE', sub: 'ek hi barsaati dhaara', col: 'gold', size: 128}, {a: 597, b: 622, t: 'MOHALI', col: 'gold', size: 104},
  {a: 634, b: 688, t: 'Ye oval pehchaana?', size: 72}, {a: 693, b: 768, t: 'PCA STADIUM', sub: 'Mohali, Phase 9', col: 'gold', size: 100},
  {a: 1018, b: 1062, t: 'PACHISDHARA', sub: 'aage isi dhaara ka naam', col: 'gold', size: 94}, {a: 1084, b: 1136, t: 'Sarala Khurd', sub: 'zila Patiala', size: 76}, {a: 1142, b: 1181, t: 'GHAGGAR NADI', sub: 'Manzil mil gayi!', col: 'gold', size: 92},
];
// ------------------------------------------------------------------ on the maps. Icons 1-8 = blender/build_drops.py. Every point is a real place (places.ts); no line of the channel and no pin on the junction (the owner's rule)
export const LAND = {from: 228, hit: 243, turn: 254} as const;                           // the "?" drop falls onto the Rose Garden, rings, then it shows the rose
export const DUO = {a: 252, b: 290} as const, RAIN = [286, 348] as const;                // "dono ke paas": the garden's drop and the stadium's drop hop | "barsaati dhaara": rain
export const STOPS: {shot: string; p: string; n: number; at: number; w: number; t: string; sub: string; tag: [number, number]; dy: number; out?: number}[] = [
  {shot: 'E02_Sectors', p: 'NCC-01 Sector 36', n: 2, at: 522, w: 226, t: 'Sector 36', sub: 'Chandigarh', tag: [530, 568], dy: 60}, {shot: 'E02_Sectors', p: 'NCC-02 Sector 53', n: 3, at: 572, w: 220, t: 'Sector 53', sub: 'Chandigarh', tag: [578, 620], dy: 60},
];
export const HOP = {a: 548, b: 572} as const;                                            // a small drop jumps from 36 to 53
export const OVAL = {a: 630, guess: 660, name: 693, b: 772} as const;                                // the ring round the oval: it runs back like a clock while everybody guesses, then the name
export const PINCH = [896, 936] as const;                                                // two fingers: "Zoom out karo"
export const FAR: {a: number; b: number; p: string; t: string; sub: string; dx: number; dy: number; side: 1 | -1 | 0}[] = [{a: 942, b: 1012, p: 'PCA Stadium', t: 'Mohali', sub: 'peechhe chhoot gaya', dx: -110, dy: -20, side: -1}];
export const TRAVEL = {a: 950, b: 1064, from: 13.5, to: 47, w: [170, 150]} as const;      // the "?" drop goes on along the channel (kilometres), only the drop is drawn
export const RIVER = {a: 1066, turn: 1144, w: 360} as const;                             // the "?" hangs over the Ghaggar and turns into the river
export const NEAR = {a: 786, b: 838, t: 'N-Choe', sub: 'stadium ke bagal se', dx: 0, dy: -110, side: 0} as const;
export const WAY: {a: number; b: number; p: 'garden' | 'ghaggar'; t: string; sub: string; dx: number; dy: number; side: 1 | -1 | 0}[] = [{a: 1232, b: 1253, p: 'garden', t: 'Chandigarh', sub: 'yahin se shuru', dx: 0, dy: 330, side: 0}, {a: 1318, b: 1384, p: 'garden', t: 'Chandigarh', sub: 'yahan se', dx: -110, dy: -20, side: -1}, {a: 1322, b: 1384, p: 'ghaggar', t: 'Ghaggar', sub: 'yahan tak', dx: 70, dy: -40, side: 1}];
export const KM = {a: 1262, b: 1314, run: [1267, 1318], sub: 'shuru se Ghaggar tak'} as const;      // the count while the light runs (blender/build_route.py: COMET); then the 3D number stands up
export const BAR = {a: 1392, b: 1488, t: 'Kis sector mein dekha hai?'} as const;
export const BEAT = {tap: CARD + 113, out: CARD + 137} as const;
// the kit's own timeline (story/02_AFTER_EARTH.txt), in frames: what changed is said in REPORT.md

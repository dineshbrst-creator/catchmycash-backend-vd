// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps). The story is 1,440 frames (48 s); the follow card (150 frames) stands before its last 12 frames, in which the first picture comes back, so the reel loops.
// Blender's scene frame IS the reel frame, only the fish scene counts from 160. 3D frames: PUBLIC_DIR/<model>/<letter><frame>.jpg; icons: PUBLIC_DIR/icons/k1-9.webp (blender/build_icons.py).
// State: the two hooks (0-346 and 712-938) are complete; the scenes marked "later" follow after the owner's yes to the hooks.
export type Seg = {id: string; a: number; b: number; kind: 'model' | 'map' | 'later'; src: string; zero?: number; back?: boolean};      // zero = the reel frame of the first picture; back = played backwards, zero = the reel frame of picture 0
export const STORY = 1440, CARD = 1428, CARD_LEN = 150;
export const SEGS: Seg[] = [
  {id: 'H01', a: 0, b: 116, kind: 'model', src: 'h'},                       // a misty morning: what floats there? Then the camera shoots up until it looks straight down
  {id: 'E01', a: 116, b: 163, kind: 'map', src: '01_Raft_to_Space', zero: 114},      // the real satellite picture takes over at the same size and speed: still visible from 3.6 km of picture width
  {id: 'M01', a: 163, b: 244, kind: 'model', src: 'm', zero: 160},          // the hint: under the plant, a rohu comes out of the dark
  {id: 'E01r', a: 244, b: 284, kind: 'map', src: '01_Raft_to_Space', zero: 286, back: true},      // the same shot backwards: the dive to Dhanas Lake
  {id: 'P01', a: 284, b: 442, kind: 'model', src: 'p'},                     // the answer in daylight: rows of solar panels; "500 kilowatt"
  {id: 'F01', a: 442, b: 536, kind: 'later', src: 'f'},                     // the three fountains
  {id: 'O01', a: 536, b: 712, kind: 'later', src: 'o'},                     // oxygen, the fish, air mixed into the water
  {id: 'E03', a: 712, b: 938, kind: 'map', src: '03_Four_Km', zero: 712},   // the second question: made here, paid there, no cable between
  {id: 'E02', a: 938, b: 985, kind: 'map', src: '02_Panel_Site_v2', zero: 936},
  {id: 'B01', a: 985, b: 1300, kind: 'later', src: 'b'},                    // the credit, 14 + 1 buildings, one lake
  {id: 'H02', a: 1300, b: 1428, kind: 'later', src: 'h'},                   // back in the mist: "UFO? Ya helipad?"
  {id: 'H03', a: 1428, b: 1440, kind: 'later', src: 'h'},
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
export const LAST: Record<string, [number, number]> = {h: [0, 124], m: [0, 92], p: [281, 441]};       // the frames each 3D scene has
/** file number of a 3D picture; under a soft change a scene goes on as long as it has pictures */
export const modelFrame = (id: string, f: number) => { const s = SEGS.find((q) => q.id === id)!, [lo, hi] = LAST[s.src] ?? [0, 0]; return Math.min(hi, Math.max(lo, f - (s.zero ?? 0))); };
export const LEN: Record<string, number> = {'01_Raft_to_Space': 66, '02_Panel_Site_v2': 72, '03_Four_Km': 240};
/** picture number of a map shot */
export const mapFrame = (id: string, f: number) => { const s = SEGS.find((q) => q.id === id)!; return Math.min(LEN[s.src] - 1, Math.max(0, s.back ? s.zero! - f : f - s.zero!)); };
/** soft changes: first and last frame of the blend */
export const FADES: [number, number][] = [[114, 118], [282, 286]];
/** hard cuts under a burst of bubbles: into the water, out of the water */
export const BURSTS = [163, 244] as const;

// ------------------------------------------------------------------ hook 1: what floats there? Seen from space. The hint: fish
export const HOOK = {ask: [-9, 88], small: 'Chandigarh ki ek jheel par', big: ['YE KYA TAIR', 'RAHA HAI?'],
  guess: [{a: 57, b: 90, t: 'UFO?', x: 262, y: 1236, to: [330, 1080]}, {a: 68, b: 90, t: 'Helipad?', x: 770, y: 1256, to: [700, 1066]}],
  hint: [170, 240], sign: 'HINT', lamp: 207} as const;
export const SIZE = {a: 97, b: 128, t: '≈ 75 m'} as const;                 // the size across, on the 3D picture and on over the change to the real one
export const RING = {a: 124, b: 163, a2: 244, b2: 283} as const;           // the ring stays when the plant gets small
export const SAT = {a: 119, b: 166, label: 'Satellite ki asli tasveer', say: [118, 163]} as const;
export const HERE = {a: 139, b: 163, t: 'Ye raha!'} as const;
/** the three marks at the top right: what this reel still owes the viewer. at = the frame when it is solved */
export const MARKS = {a: 232, b: 1300, list: [{n: 1, at: 330}, {n: 2, at: 700}, {n: 3, at: 1292}]} as const;

// ------------------------------------------------------------------ hook 2, on the real map: the power is made here, the bill gets smaller 4 km away, and there is no cable. How?
export const TWIST = {a: 720, b: 749, slam: 725, t: 'ASLI TWIST!'} as const;
export const BOLT = {a: 749, hit: 758, tag: [764, 792], b: 938} as const;
export const BILL = {a: 789, go: 798, there: 850, b: 938} as const;       // it leaves the plant at "bill" and stands in Sector 9 at "door!"
export const FAR = {a: 806, km: 828, b: 866, t: '≈ 4 km', sub: 'seedhi line mein', area: [836, 938], tag: [852, 912]} as const;
export const CABLE = {a: 864, full: 880, cut: 897, b: 915, ask: 872, q: 'ALAG TAAR?', t: 'NAHI!'} as const;      // the cable is there only to be cut: there is none
export const HOW = {a: 912, b: 938, t: 'KAISE?'} as const;

export const CHIPS: [number, number, string][] = [[0, 116, 'AI + 3D VISUAL'], [116, 163, 'MAP VIEW'], [163, 244, 'AI + 3D VISUAL'], [244, 284, 'MAP VIEW'], [284, 712, 'AI + 3D VISUAL'], [712, 985, 'MAP VIEW'], [985, 1440, 'AI + 3D VISUAL']];
/** one title at a time, y 296-500: a big name and a small line under it */
export const TITLES: {a: number; b: number; t: string; sub?: string; col?: 'gold'; size?: number}[] = [
  {a: 250, b: 300, t: 'DHANAS LAKE', sub: 'Chandigarh', col: 'gold', size: 118}, {a: 324, b: 356, t: 'SOLAR PANEL!', col: 'gold', size: 112},
];
// the drafts of the two hooks: [first frame, frames]
export const HOOK1 = [0, 346] as const, HOOK2 = [712, 226] as const;

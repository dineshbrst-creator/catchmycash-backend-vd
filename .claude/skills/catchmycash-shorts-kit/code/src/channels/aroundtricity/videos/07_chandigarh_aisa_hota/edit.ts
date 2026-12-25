// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps). The story is the kit's 1,740 frames (Edit/Timeline.csv, compared in check.ts).
// The version with the follow card puts the card (150 frames) before the last 12 frames, which repeat the opening map, so both versions loop.
// Blender's scene frame IS the reel frame; model frames are PUBLIC_DIR/model_v1/<letter><frame>.jpg.
export type Seg = {id: string; a: number; b: number; kind: 'map' | 'model' | 'card'; src: string};
export const CARD = 1728, STORY = 1740, CARD_LEN = 150;
export const SEGS: Seg[] = [
  {id: 'm01', a: 0, b: 44, kind: 'map', src: '01_Straight'},     // the real map stays under the opening ring until frame 52
  {id: 'hook', a: 44, b: 155, kind: 'model', src: 'h'},          // the same place, same camera, in 3D; the city bends; a golden tree ends it
  {id: 'ride', a: 155, b: 240, kind: 'model', src: 'k'},
  {id: 'land', a: 240, b: 330, kind: 'model', src: 'l'},
  {id: 'desk', a: 330, b: 480, kind: 'model', src: 'd'},
  {id: 'plan', a: 480, b: 750, kind: 'model', src: 'f'},
  {id: 'block', a: 750, b: 978, kind: 'model', src: 's'},
  {id: 'lamps', a: 978, b: 1182, kind: 'model', src: 'q'},
  {id: 'm02', a: 1182, b: 1332, kind: 'map', src: '02_Grid'},
  {id: 'pair', a: 1332, b: 1572, kind: 'model', src: 'c'},
  {id: 'vote', a: 1572, b: 1728, kind: 'model', src: 'v'},
  {id: 'loop', a: 1728, b: 1740, kind: 'map', src: '01_Straight'},
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
export const RING = [43, 52] as const;                            // the 3D city opens from the chowk; at 52 the map is gone

// what the picture is, always on screen (kit: "Kalpana", "Illustration", "Dramatisation" stay visible, also in the clean version)
export const CHIPS: [number, number, string][] = [
  [0, 46, 'Chandigarh | Aaj'], [50, 100, '3D illustration'], [100, 240, 'Kalpana • 3D'], [240, 330, '1950 • Kalpana'], [330, 480, 'Kalpana • 3D'], [480, 662, '3D illustration'], [662, 750, '1950 • Illustration'],
  [750, 978, 'Kalpana • 3D'], [978, 1182, 'Dramatisation'], [1182, 1272, 'Chandigarh | Aaj'], [1272, 1332, '1951 • Revised plan'], [1332, 1386, 'A / Grid • Illustration'], [1386, 1728, 'Illustration'], [1728, 1740, 'Chandigarh | Aaj'],
];
export const HANDLE = [1572, 1728] as const;                       // the kit: "Keep @aroundtricity readable" while the viewer votes (right end of the label row)
// one headline at a time, at one place (y 330); colour = the reel's code
export const HEADS: {a: number; b: number; t: string; n?: '1' | '2'; col?: string}[] = [
  {a: 980, b: 1024, t: 'Plan kyun badla?'},
  {a: 1388, b: 1434, t: 'Dono mein kya bacha?'},
  {a: 1442, b: 1489, t: 'Sarkari imaaratein', n: '1'},   // 4 frames after its pin (BEAT.pin1): the pin falls through this row first
  {a: 1494, b: 1570, t: 'Business centre', n: '2', col: 'coral'},
  {a: 1574, b: 1627, t: 'A ya B?'},                               // then the two models hop on their own letters, then the comment bar
];
export const PORTRAIT = [1182, 1272] as const;                    // a still card, gone on frame 1272
export const BEAT = {names: [366, 404], lift: 494, pehchaana: 630, reveal: 662, contour: 676, colour: 806, homes: 850, market: 888, word: 930, lampR: 1052, lampL: 1132, grid: 1276, pin1: 1438, pin2: 1492, hopA: 1630, hopB: 1656, sector: 1690, tap: CARD + 113, out: CARD + 136} as const;

// the kit's own timeline (05_Timeline.csv): in frame, exclusive out frame
export const KIT: [number, number][] = [[0, 90], [90, 240], [240, 330], [330, 480], [480, 660], [660, 750], [750, 888], [888, 978], [978, 1026], [1026, 1182], [1182, 1332], [1332, 1386], [1386, 1572], [1572, 1728], [1728, 1740]];

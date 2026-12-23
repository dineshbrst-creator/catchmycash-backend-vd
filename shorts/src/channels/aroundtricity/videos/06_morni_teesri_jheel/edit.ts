// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps). The story is the kit's 1,680 frames (0-1679, Edit/Timeline.csv, checked in check.ts);
// the follow card comes after it (1680-1829). Blender's scene frame IS the reel frame, only `back` plays scene B in reverse.
export type Seg = {id: string; a: number; b: number; kind: 'map' | 'photo' | 'still' | 'model' | 'card'; src?: string};
export const STORY = 1680, END = 1830;
export const SEGS: Seg[] = [
  {id: 'm01', a: 0, b: 180, kind: 'map', src: '01_Tikkar_push'},
  {id: 'photos', a: 180, b: 300, kind: 'photo'},
  {id: 'm02', a: 300, b: 450, kind: 'map', src: '02_Find_the_third'},
  {id: 'm03', a: 450, b: 600, kind: 'map', src: '03_Sherla_reveal'},
  {id: 'i06', a: 600, b: 645, kind: 'still', src: '06_Sherla_artists_impression'},
  {id: 'rain', a: 645, b: 825, kind: 'model', src: 'a'},
  {id: 'i07', a: 825, b: 865, kind: 'still', src: '07_Earthworks_reconstruction'},
  {id: 'dig', a: 865, b: 1072, kind: 'model', src: 'b'},
  {id: 'mud', a: 1072, b: 1161, kind: 'model', src: 'c'},          // fades in over scene B until 1080
  {id: 'back', a: 1161, b: 1179, kind: 'model', src: 'b'},         // the digging runs backwards: "Khudaai se pehle"
  {id: 'corer', a: 1179, b: 1299, kind: 'model', src: 'd'},
  {id: 'i05', a: 1299, b: 1354, kind: 'still', src: '05_Sediment_core_illustration'},
  {id: 'core', a: 1354, b: 1530, kind: 'model', src: 'e'},
  {id: 'm04', a: 1530, b: 1680, kind: 'map', src: '04_Three_lakes'},
  {id: 'follow', a: 1680, b: 1824, kind: 'card'},
  {id: 'close', a: 1824, b: 1830, kind: 'map', src: '01_Tikkar_push'},
];
export const seg = (id: string) => SEGS.find((s) => s.id === id)!;
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
/** which frame of scene B the rewind shows: eased, 1046 -> 868 */
export const backFrame = (f: number) => { const u = Math.min(1, Math.max(0, (f - 1161) / 17)), e = u * u * (3 - 2 * u); return Math.round(1046 + (868 - 1046) * e); };
/** the model frame a reel frame needs: [scene letter, frame] */
export const modelFrame = (f: number): [string, number] | null => { const s = segAt(f); return s.kind !== 'model' ? null : s.id === 'back' ? ['b', backFrame(f)] : [s.src!, f]; };

// the kit's own timeline (Edit/Timeline.csv): in frame, exclusive out frame
export const KIT: [number, number, string][] = [[0, 180, 'm01'], [180, 300, 'photos'], [300, 450, 'm02'], [450, 600, 'm03'], [600, 645, 'i06'], [645, 825, 'rain'], [825, 1053, 'i07 dig'], [1053, 1161, 'dig mud'], [1161, 1359, 'back corer i05'], [1359, 1530, 'core'], [1530, 1680, 'm04']];

// the beats (spoken words come from audio/words.json; check.ts compares them)
export const BEAT = {
  title: 2, small: 84, ring1: 150, ring2: 158, q: 167, contour: 164,            // 01
  photo1: 180, photo2: 258, photo3: 276, blanks: 254,                           // photos
  bada: 313, chhota: 328, right: 412, gold: 435,                                // 02
  name: 555, place: 592,                                                        // 03: 18.5 s, the name is complete on the spoken word
  direct: 657, slope: 736,                                                      // rain
  y2023: 825, oldbed: 905, deeper: 949, higher: 1014,                           // 2023
  before: 1161, metre: 1299,                                                    // corer
  y600: 1406, less: 1499, more: 1513, source: 1366,                             // core
  ask: 1546, pins: 1628, clean: 1674,                                           // 04: no text on 1674-1679
  card: 1681, tap: 1787, out: 1811,                                             // follow card
} as const;
export const NAME_FROM = 555;                                                    // the lake's name is on no picture before this frame

// 04 HIMACHAL SHOWCASE: a morning in a Kullu-valley hill town. Granny and the kid walk the bazaar under prayer flags, momos at the
// stall, two friends at the parapet over the river and the footbridge, a visit to the wooden temple among the deodars.
import './channel';   // channel wardrobe first (the gates read stage, not set)
import {TOTAL, shotAt, type V3} from '../../engine/core/clock';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
const lin = (a: V3, b: V3, t: number): V3 => { const k = Math.max(0, Math.min(1, t)); return [a[0] + (b[0] - a[0]) * k, 0, a[2] + (b[2] - a[2]) * k]; };
const walk = (who: string, a: V3, b: V3, lf: number, len: number, expr = 'happy', bg = false): PersonP =>
  ({who, p: lin(a, b, lf / len), act: lf < len ? 'walk' : 'idle', expr, dir: Math.atan2(b[0] - a[0], b[2] - a[2]), seed: who.length, bg} as PersonP);
export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [];
  const steamer: V3 = [-6.05, 1.1, 3.3], valley: V3 = [15, 0, 22];
  switch (s.name) {
    case 'street':
      P.push(walk('granny', [-14.5, 0, 2.6], [-10.3, 0, 2.6], lf, 78)); P.push(walk('tyke', [-14.0, 0, 3.4], [-9.8, 0, 3.4], lf, 78));
      P.push({who: 'gent', p: [1.5, 0, -0.6], act: 'idle', expr: 'neutral', gaze: [1.5, 1.1, -1.6], bg: true});
      P.push({who: 'shopgal', p: [-21.5, 0, -0.7], act: 'idle', expr: 'happy', gaze: 'cam', bg: true});
      break;
    case 'momo':
      P.push({who: 'worker', p: [-6.2, 0, 2.3], ...seq(lf, [[0, 'present', 'happy'], [40, 'talk', 'grin'], [70, 'idle', 'happy']]), gaze: [-4.2, 1.1, 4.9]});
      P.push({who: 'dandy', p: [-4.2, 0, 4.9], ...seq(lf, [[0, 'idle', 'happy'], [30, 'eureka', 'grin'], [62, 'proud', 'happy']]), gaze: [-6.2, 1.1, 2.3]});
      P.push({who: 'miss', p: [-3.6, 0, 1.6], act: 'idle', expr: 'smug', gaze: steamer, bg: true});
      break;
    case 'river':
      P.push({who: 'lady', p: [7.6, 0, 5.4], ...seq(lf, [[0, 'idle', 'happy'], [30, 'point', 'surprised'], [70, 'idle', 'happy']]), gaze: valley});
      P.push({who: 'officer', p: [7.4, 0, 3.9], ...seq(lf, [[0, 'idle', 'neutral'], [45, 'present', 'happy']]), gaze: valley});
      break;
    case 'temple':
      P.push({who: 'parson', p: [-47.2, 0, 1.6], ...seq(lf, [[0, 'wave', 'happy'], [40, 'present', 'happy'], [70, 'idle', 'happy']]), gaze: [-48.8, 1.1, -1.6]});
      P.push({who: 'tinker', p: [-48.8, 0, -1.6], ...seq(lf, [[0, 'idle', 'happy'], [30, 'wave', 'happy']]), gaze: [-47.2, 1.1, 1.6]});
      break;
  }
  return {people: P, carts: [], extra: [], cars: [], meters: [] as MeterP[], things: {}, clock: 9.5, nStoryCars: 0};
}

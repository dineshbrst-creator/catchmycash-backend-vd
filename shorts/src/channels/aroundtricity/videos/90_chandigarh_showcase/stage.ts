// 90 CHANDIGARH SHOWCASE: a morning at a sector market. A mother and kid cross the plaza, a chai break at the cart,
// two women stroll the arcade past the shops, a traffic officer at the chowk with the amaltas avenue behind.
import './channel';   // channel wardrobe first (the gates read stage, not set)
import {TOTAL, shotAt, type V3} from '../../../../engine/core/clock';
import {PersonP, seq} from '../../../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../../../engine/kits/downtown/street';
import type {CartP} from '../../../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
const lin = (a: V3, b: V3, t: number): V3 => { const k = Math.max(0, Math.min(1, t)); return [a[0] + (b[0] - a[0]) * k, 0, a[2] + (b[2] - a[2]) * k]; };
/** walker from a to b over len frames starting at local frame 0; dir faces the way they walk */
const walk = (who: string, a: V3, b: V3, lf: number, len: number, expr = 'happy', bg = false): PersonP =>
  ({who, p: lin(a, b, lf / len), act: lf < len ? 'walk' : 'idle', expr, dir: Math.atan2(b[0] - a[0], b[2] - a[2]), seed: who.length, bg} as PersonP);
export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [];
  const chai: V3 = [9.2, 1.1, 3.6];
  switch (s.name) {
    case 'plaza':
      P.push(walk('lady', [-6.5, 0, 6.6], [-1.6, 0, 6.2], lf, 96)); P.push(walk('tyke', [-5.7, 0, 7.3], [-0.8, 0, 6.9], lf, 96));
      P.push({who: 'worker', p: [7.4, 0, 4.3], act: 'idle', expr: 'happy', gaze: chai});
      P.push({who: 'gent', p: [2.5, 0, -2.0], act: 'idle', expr: 'neutral', gaze: [6, 1.1, -3.4], bg: true});
      P.push({who: 'shopgal', p: [-9.5, 0, -2.1], act: 'idle', expr: 'happy', gaze: 'cam', bg: true});
      break;
    case 'chai':
      P.push({who: 'worker', p: [7.4, 0, 4.3], ...seq(lf, [[0, 'present', 'happy'], [40, 'talk', 'grin'], [70, 'idle', 'happy']]), gaze: [10.2, 1.1, 5.0]});
      P.push({who: 'owner', p: [10.3, 0, 5.1], ...seq(lf, [[0, 'idle', 'happy'], [30, 'eureka', 'grin'], [62, 'proud', 'happy']]), gaze: [7.4, 1.1, 4.3]});
      P.push({who: 'dandy', p: [12.2, 0, 4.4], act: 'idle', expr: 'smug', gaze: chai, bg: true});
      break;
    case 'arcade':
      P.push(walk('miss', [-7.2, 0, -2.3], [-10.0, 0, -2.3], lf, 84)); P.push(walk('granny', [-6.2, 0, -1.7], [-9.0, 0, -1.7], lf, 84, 'smug'));
      break;
    case 'chowk':
      P.push({who: 'officer', p: [48.4, 0, 13.5], ...seq(lf, [[0, 'point', 'neutral'], [40, 'wave', 'happy'], [72, 'present', 'proud']]), gaze: 'cam'});
      break;
  }
  return {people: P, carts: [], extra: [], cars: [], meters: [] as MeterP[], things: {}, clock: 9.5, nStoryCars: 0};
}

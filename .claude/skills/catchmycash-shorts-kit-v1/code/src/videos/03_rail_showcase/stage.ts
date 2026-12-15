// 03 RAIL SHOWCASE: the steam train rolls into Maple Creek and stops; passengers wave, the conductor calls them aboard.
// Train: front at X_STOP after F_STOP frames (ease-out), wheels / rods / smoke follow its x; a small rock after the stop.
import {TOTAL, shotAt} from '../../engine/core/clock';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import type {V3} from '../../engine/core/clock';
export {TOTAL, shotAt};
export const X_STOP = -6, F_STOP = 168, DIST = 40, COACHES = 3;
export const trainX = (f: number) => (f >= F_STOP ? X_STOP : X_STOP + DIST * (1 - f / F_STOP) ** 2);
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number;
  train: {x: number; bob: number; bell: boolean}};
export function stage(f: number): Stage {
  const x = trainX(f), ds = f - F_STOP, bob = ds > 0 ? Math.sin(ds * 0.55) * Math.exp(-ds / 14) * 3 : 0;
  const front: V3 = [x + 0.5, 1.6, 3], door: V3 = [X_STOP + 11.2, 1.2, 3];
  const P: PersonP[] = [];
  P.push({who: 'lady', p: [1.2, 0, 6.3], ...seq(f, [[0, 'idle', 'happy'], [30, 'wave', 'happy'], [205, 'idle', 'happy'], [262, 'wave', 'happy']]), gaze: f < 200 ? front : door});
  P.push({who: 'tyke', p: [0.4, 0, 5.6], ...seq(f, [[0, 'bounce', 'surprised'], [90, 'wave', 'happy'], [176, 'cheer', 'happy']]), gaze: f < 200 ? front : 'cam'});
  P.push({who: 'owner', p: [3.6, 0, 7.2], ...seq(f, [[0, 'idle', 'neutral'], [120, 'lookSide', 'surprised'], [190, 'point', 'happy'], [240, 'idle', 'happy']]), gaze: front});
  P.push({who: 'officer', p: [5.3, 0, 5.5], ...seq(f, [[0, 'idle', 'neutral'], [252, 'present', 'happy']]), gaze: f < 250 ? front : [1.2, 1.1, 6.3]});
  P.push({who: 'gent', p: [4.6, 0, 0.9], act: 'idle', expr: 'neutral', gaze: front, bg: true});
  P.push({who: 'shopgal', p: [13.4, 0, 10.1], ...seq(f, [[0, 'idle', 'happy'], [180, 'wave', 'happy']]), gaze: front, bg: true});
  P.push({who: 'cowpoke', p: [-2.6, 0, 0.9], act: 'idle', expr: 'smug', gaze: 'cam', bg: true});
  return {people: P, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 17.5, nStoryCars: 0, train: {x, bob, bell: f > 140 && f < 250}};
}

// 00 CAST SHEET: every character of the edition, 4 rows of 4 (back to front, left to right: owner, lady, worker, granny, dandy, miss, shopgal, gent, tyke, tinker, parson, cowpoke, officer, barkeep, fixer, tycoon).
// Render: VIDEO=00_cast_sheet npx remotion still src/index.ts Video out/cast_sheet.png --frame=30
import {TOTAL, shotAt} from '../../engine/core/clock';
import {PersonP} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export function stage(_f: number): Stage {
  const P: PersonP[] = [];
  P.push({who: 'owner', p: [-1.60, 0, 4.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'lady', p: [-0.53, 0, 4.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'worker', p: [0.54, 0, 4.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'granny', p: [1.61, 0, 4.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'dandy', p: [-1.10, 0, 5.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'miss', p: [-0.03, 0, 5.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'shopgal', p: [1.04, 0, 5.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'gent', p: [2.11, 0, 5.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'tyke', p: [-1.60, 0, 6.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'tinker', p: [-0.53, 0, 6.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'parson', p: [0.54, 0, 6.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'cowpoke', p: [1.61, 0, 6.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'officer', p: [-1.10, 0, 7.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'barkeep', p: [-0.03, 0, 7.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'fixer', p: [1.04, 0, 7.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  P.push({who: 'tycoon', p: [2.11, 0, 7.90], act: 'idle', expr: 'happy', gaze: 'cam'});
  return {people: P, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 10, nStoryCars: 0};
}

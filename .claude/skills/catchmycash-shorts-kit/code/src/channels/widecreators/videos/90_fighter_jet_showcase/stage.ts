// 90 FIGHTER JET SHOWCASE: the Kestrel on the flight line. The pilot waves from the open cockpit while the crew chief checks the
// ladder; the canopy closes and the engine spools up; full afterburner down the runway, rotation, lift-off; a chase view of the
// climb as the gear folds away and the jet banks off.
// The jet's pose per frame lives here (stage.jet) so the set, the camera (moving props) and the gates all read the same numbers.
import './channel';   // channel wardrobe first (the gates read stage, not set)
import {TOTAL, shotAt, type V3} from '../../../../engine/core/clock';
import {PersonP, seq} from '../../../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../../../engine/kits/downtown/street';
import type {CartP} from '../../../../engine/kits/grocery/store';
import {jetWorld, type JetPose} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJetData';
export {TOTAL, shotAt};
export type JetState = JetPose & {gear: number; ab: number; canopy: number; roll_m: number; flap: number; ladder: boolean; parked: boolean;
  ctl: {pitch: number; roll: number; yaw: number}; pilot: {look: number; wave: number}};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number;
  jet: JetState; props: Record<string, [V3, V3]>};

export const PARK: V3 = [2, 0, 4];                  // parked jet (local origin = under the main wheels), nose to -x
export const HANGAR_JET: V3 = [3, 0, -22.5];        // the second Kestrel, parked inside the hangar
export const RWY = {z: 36, x0: 70, acc: 12};        // runway centre line, brake-release x, take-off acceleration (m/s^2, model)
const cl = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const sm = (u: number) => { const k = cl(u); return k * k * (3 - 2 * k); };
/** take-off roll: distance (m) after brake release at frame lf (takeoff shot) */
const rollD = (lf: number) => { const t = Math.max(0, lf - 12) / 30; return 0.5 * RWY.acc * t * t; };
const T_END = (108 - 12) / 30, V_END = RWY.acc * T_END, D_END = rollD(108);   // speed + distance at the cut to the climb

export function jetAt(f: number): JetState {
  const s = shotAt(f), lf = s.lf;
  const base = {yaw: 0, pitch: 0, roll: 0, gear: 1, ab: 0, canopy: 0, roll_m: 0, flap: 0, ladder: false, parked: false,
    ctl: {pitch: 0, roll: 0, yaw: 0}, pilot: {look: 0, wave: 0}};
  switch (s.name) {
    case 'apron': return {...base, p: PARK, canopy: 1, ladder: true, parked: true,
      pilot: {look: 0.9 * sm((lf - 6) / 14) - 0.5 * sm((lf - 80) / 14), wave: sm((lf - 14) / 12) * (1 - sm((lf - 86) / 12))}};
    case 'canopy': return {...base, p: PARK, parked: true, canopy: 1 - sm((lf - 8) / 40), ab: 0.25 * sm((lf - 40) / 26),
      pilot: {look: 0.9 * (1 - sm((lf - 26) / 16)), wave: 0}, ctl: {pitch: 0.6 * Math.sin(cl((lf - 50) / 20) * Math.PI), roll: 0, yaw: 0}};
    case 'takeoff': {
      const d = rollD(lf), rot = sm((lf - 78) / 26);
      return {...base, p: [RWY.x0 - d, Math.max(0, (lf - 98) * 0.04) ** 2, RWY.z], pitch: 0.14 * rot, ab: 0.3 + 0.7 * sm((lf - 2) / 16), roll_m: d, flap: 0.6,
        ctl: {pitch: 0.8 * rot, roll: 0, yaw: 0}};
    }
    case 'climb': {
      const t = lf / 30, x = RWY.x0 - D_END - (V_END * t + 0.5 * 6 * t * t), y = 0.16 + 3.2 * t * t + 2.2 * t;
      return {...base, p: [x, y, RWY.z - 0.6 * t * t], pitch: 0.14 + 0.1 * sm(t / 1.4), roll: -0.55 * sm((lf - 34) / 40), ab: 1, roll_m: D_END + V_END * Math.min(t, 0.5),
        gear: 1 - sm((lf - 14) / 34), flap: 0.6 * (1 - sm((lf - 30) / 30)), ctl: {pitch: 0.5 - 0.4 * sm(t), roll: -0.5 * Math.sin(cl((lf - 30) / 30) * Math.PI), yaw: 0}};
    }
  }
  return {...base, p: PARK};
}

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [], jet = jetAt(f);
  const helmet = jetWorld(jet, [-3.28, 1.93, 0]);
  switch (s.name) {
    case 'apron':
      P.push({who: 'tinker', p: [-5.7, 0, 6.8], ...seq(lf, [[0, 'point', 'happy'], [44, 'wave', 'grin'], [84, 'idle', 'happy']]), gaze: helmet});
      P.push({who: 'shopgal', p: [8.6, 0, 8.4], act: 'idle', expr: 'happy', gaze: helmet, bg: true});
      break;
    case 'canopy':
      P.push({who: 'tinker', p: [-6.2, 0, 7.6], ...seq(lf, [[0, 'idle', 'happy'], [30, 'present', 'proud']]), gaze: helmet, bg: true});
      break;
  }
  // camera subjects that move with the jet: centres sit just outside the parked jet's solids (camera side, +z)
  const props: Record<string, [V3, V3]> = {
    jet: [jetWorld(jet, [-1.0, 1.5, 0.95]), [5.3, 1.8, 3.4]],
    cockpit: [jetWorld(jet, [-3.28, 2.0, 0.4]), [0.8, 0.55, 0.45]],
    tail: [jetWorld(jet, [3.6, 1.45, 0.95]), [1.6, 0.9, 1.0]],
  };
  return {people: P, carts: [], extra: [], cars: [], meters: [] as MeterP[], things: {}, clock: 10, nStoryCars: 0, jet, props};
}

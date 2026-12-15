// 90 FIGHTER JET SHOWCASE v2 (golden hour): the Kestrel on the flight line, the pilot waves; the canopy closes; on the runway the
// afterburner lights; the take-off run; lift-off right over a low camera with the gear folding; a chase into the sunset with wing-tip
// vapour trails and a bank.
// The jet's motion is ONE continuous take-off (brake release at frame F_BR) shared by the ignite / roll / flyby / climb shots, so
// cuts never jump in time. stage.jet feeds the set, the camera (moving props) and the gates.
import './channel';   // channel wardrobe first (the gates read stage, not set)
import {TOTAL, shotAt, type V3} from '../../../../engine/core/clock';
import {PersonP, seq} from '../../../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../../../engine/kits/downtown/street';
import type {CartP} from '../../../../engine/kits/grocery/store';
import {jetWorld, JET, type JetPose} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJetData';
export {TOTAL, shotAt};
export type JetState = JetPose & {gear: number; ab: number; canopy: number; roll_m: number; flap: number; ladder: boolean; parked: boolean;
  ctl: {pitch: number; roll: number; yaw: number}; pilot: {look: number; wave: number}};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number;
  jet: JetState; props: Record<string, [V3, V3]>; trails: number};

export const PARK: V3 = [2, 0, 4];                  // parked jet (local origin = under the main wheels), nose to -x
export const HANGAR_JET: V3 = [3, 0, -22.5];        // the second Kestrel, parked inside the hangar
export const RWY = {z: 36, x0: 70, acc: 12};        // runway centre line, brake-release x, take-off acceleration (m/s^2, model)
export const F_BR = 170, T_LO = 3.0;                // brake release frame, seconds from brake release to lift-off
const cl = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const sm = (u: number) => { const k = cl(u); return k * k * (3 - 2 * k); };
const V_LO = RWY.acc * T_LO, D_LO = 0.5 * RWY.acc * T_LO * T_LO;

/** the runway part: position + attitude of the jet at frame f (any shot from 'ignite' on) */
function flight(f: number) {
  const t = Math.max(0, (f - F_BR) / 30);
  if (t <= T_LO) { const d = 0.5 * RWY.acc * t * t; return {d, x: RWY.x0 - d, y: 0, z: RWY.z, pitch: 0.14 * sm((f - (F_BR + 68)) / 20), roll: 0}; }
  const u = t - T_LO, d = D_LO + V_LO * u + 3.5 * u * u, y = 4.0 * u * u - 0.35 * Math.max(0, u - 1.5) ** 3;
  return {d, x: RWY.x0 - d, y, z: RWY.z + 0.9 * Math.max(0, u - 1.8) ** 2, pitch: 0.14 + 0.1 * sm(u / 1.2) - 0.05 * sm((u - 2.6) / 1.2), roll: 0.8 * sm((f - 338) / 40)};
}
export function jetAt(f: number): JetState {
  const s = shotAt(f), lf = s.lf;
  const base = {yaw: 0, pitch: 0, roll: 0, gear: 1, ab: 0, canopy: 0, roll_m: 0, flap: 0, ladder: false, parked: false,
    ctl: {pitch: 0, roll: 0, yaw: 0}, pilot: {look: 0, wave: 0}};
  switch (s.name) {
    case 'apron': return {...base, p: PARK, canopy: 1, ladder: true, parked: true,
      pilot: {look: 0.9 * sm((lf - 4) / 12) - 0.5 * sm((lf - 74) / 12), wave: sm((lf - 10) / 10) * (1 - sm((lf - 78) / 10))}};
    case 'canopy': return {...base, p: PARK, parked: true, canopy: 1 - sm((lf - 4) / 34), ab: 0.25 * sm((lf - 30) / 20),
      pilot: {look: 0.9 * (1 - sm((lf - 20) / 14)), wave: 0}, ctl: {pitch: 0.6 * Math.sin(cl((lf - 36) / 16) * Math.PI), roll: 0, yaw: 0}};
  }
  const q = flight(f), u = (f - F_BR) / 30 - T_LO;
  return {...base, p: [q.x, q.y, q.z], pitch: q.pitch, roll: q.roll, roll_m: Math.min(q.d, D_LO + V_LO * 0.6),
    ab: s.name === 'ignite' ? 0.3 + 0.7 * sm((lf - 4) / 16) : 1, flap: 0.6 * (1 - sm((u - 0.8) / 1.2)), gear: 1 - sm((f - 268) / 32),
    ctl: {pitch: 0.8 * sm((f - (F_BR + 64)) / 14) * (1 - 0.6 * sm(u / 1.5)), roll: 0.5 * Math.sin(cl((f - 334) / 36) * Math.PI), yaw: 0}};
}
/** wing-tip vapour strength 0..1 (pull-up after lift-off, then the banked climb) */
export const trailAt = (f: number) => sm((f - 272) / 24) * (0.5 + 0.5 * sm((f - 334) / 30));
/** world points of a wing tip over the last n frames (newest first) */
export const tipTrail = (f: number, side: 0 | 1, n = 26): V3[] => Array.from({length: n}, (_, k) => jetWorld(jetAt(f - k * 1.4), JET.tips[side]));

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [], jet = jetAt(f);
  const helmet = jetWorld(jet, [-3.28, 1.93, 0]);
  switch (s.name) {
    case 'apron':
      P.push({who: 'tinker', p: [-5.7, 0, 6.8], ...seq(lf, [[0, 'point', 'happy'], [40, 'wave', 'grin'], [76, 'idle', 'happy']]), gaze: helmet});
      P.push({who: 'shopgal', p: [8.6, 0, 8.4], act: 'idle', expr: 'happy', gaze: helmet, bg: true});
      break;
    case 'canopy':
      P.push({who: 'tinker', p: [-6.2, 0, 7.6], ...seq(lf, [[0, 'idle', 'happy'], [24, 'present', 'proud']]), gaze: helmet, bg: true});
      break;
  }
  // camera subjects that move with the jet: centres sit just outside the parked jet's solids (camera side, +z)
  const props: Record<string, [V3, V3]> = {
    jet: [jetWorld(jet, [-1.0, 1.5, 0.95]), [5.3, 1.8, 3.4]],
    cockpit: [jetWorld(jet, [-3.28, 2.0, 0.4]), [0.8, 0.55, 0.45]],
    tail: [jetWorld(jet, [3.6, 1.45, 0.95]), [1.6, 0.9, 1.0]],
  };
  return {people: P, carts: [], extra: [], cars: [], meters: [] as MeterP[], things: {}, clock: 18, nStoryCars: 0, jet, props, trails: trailAt(f)};
}

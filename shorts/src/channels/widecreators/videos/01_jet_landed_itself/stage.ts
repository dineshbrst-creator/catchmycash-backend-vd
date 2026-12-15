// 01 THE JET THAT LANDED ITSELF: staging. Every moving thing is a pure function of the real time t = f / 30 (identity timeline).
// Zones (world.tsx Z): farm (hook, landing, engine, sheriff), air (dogfight -> flat spin -> ejection -> recovery; 'repair'),
// mtn (Gary lands, snowmobiles), museum, base (nine years later). Jet A = Gary's (#07), jet B = the other pilot's (#12).
// The air sequence is ONE simulation (sim(), 120 Hz) shared by every air shot, so cuts never jump in time.
import './channel';   // channel wardrobe first (the gates read stage, not set)
import {TOTAL, shotAt, type V3} from '../../../../engine/core/clock';
import {PersonP, seq} from '../../../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../../../engine/kits/downtown/street';
import type {CartP} from '../../../../engine/kits/grocery/store';
import {jetWorld, JET, type JetPose} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJetData';
import {SHOT_REAL as S} from './timeline';
import {Z, FARM} from './world';
export {TOTAL, shotAt};
export type Zone = 'farm' | 'air' | 'mtn' | 'museum' | 'base';
export type JetState = JetPose & {gear: number; ab: number; canopy: number; canopyOff: boolean; seat: boolean; roll_m: number; flap: number; ladder: boolean;
  missiles: boolean; lights: boolean; ctl: {pitch: number; roll: number; yaw: number}; pilot: {look: number; wave: number; on: boolean}};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number;
  zone: Zone; jet: JetState; jetB: JetState | null; domeYaw: number; props: Record<string, [V3, V3]>; t: number;
  gary: {p: V3; hang: number; wave: number; sit: boolean; ry: number} | null; chute: {p: V3; open: number; collapse: number; tilt: number} | null;
  seat: {p: V3; rot: V3; burn: number} | null; canopy: {p: V3; rot: V3} | null; sleds: V3[]; furrow: [number, number] | null};

const cl = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const sm = (u: number) => { const k = cl(u); return k * k * (3 - 2 * k); };
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const ZONE_OF: Record<string, Zone> = {hook: 'farm', empty: 'farm', where: 'farm', dogfight: 'air', plains: 'air', spin: 'air', tries: 'air', eject: 'air',
  twist: 'air', recover: 'air', alone: 'air', radio: 'air', glide: 'farm', land: 'farm', damage: 'farm', rehook: 'farm', engine: 'farm', sheriff: 'farm',
  answer: 'farm', wait: 'farm', fuel: 'farm', gary: 'mtn', rescue: 'mtn', repair: 'air', museum: 'museum', favorite: 'museum', nine: 'base', back: 'base'};

// ---------------- the air sequence (local to Z.air): a turning fight on a circle, then A departs into a flat spin, the canopy
// goes, the seat fires, the empty jet stops spinning, dives, levels off and flies away. B keeps circling.
export const AIR = {c: [0, 60, 0] as V3, R: 180, w: 0.5, phi0: 0.3, tS: 10.75, tC: 17.05, tE: 17.39, tG: 18.2, tO: 18.3, tStop: 20.1, tDive: 21.0, tLevel: 21.9};
const DT = 1 / 120, T0 = 5.0, T1 = 28.0;
type Sim = {p: V3; yaw: number; pitch: number; roll: number; v: V3};
const SIM: Sim[] = (() => {
  const out: Sim[] = []; const {c, R, w, phi0, tS} = AIR;
  let p: V3 = [0, 0, 0], yaw = 0, vh: [number, number] = [0, 0], vy = 0;
  for (let k = 0; T0 + k * DT <= T1 + 0.01; k++) {
    const t = T0 + k * DT;
    if (t < tS) {   // on the circle (exact)
      const ph = phi0 + w * (t - T0); p = [c[0] + R * Math.cos(ph), c[1] + 2 * Math.sin(t * 1.3), c[2] + R * Math.sin(ph)]; yaw = Math.PI / 2 - ph;
      vh = [-R * w * Math.sin(ph), R * w * Math.cos(ph)]; vy = 0;
      out.push({p, yaw, pitch: 0.06, roll: -1.05, v: [vh[0], vy, vh[1]]}); continue;
    }
    const u = t - tS;
    // yaw rate: the turn rate grows into a 2.6 rad/s flat spin, which stops between tStop and tStop + 0.9
    const spin = (w + (2.6 - w) * sm(u / 1.4)) * (1 - sm((t - AIR.tStop) / 0.9));
    yaw -= spin * DT;
    // horizontal: the turn's speed bleeds off (0.6 s); after the dive starts the jet accelerates along its nose
    const k0 = Math.exp(-DT / 0.6); vh = [vh[0] * k0, vh[1] * k0];
    if (t > AIR.tDive) { const a = 38 * sm((t - AIR.tDive) / 0.6) * (1 - sm((Math.hypot(vh[0], vh[1]) - 70) / 8)); vh = [vh[0] - Math.cos(yaw) * a * DT, vh[1] + Math.sin(yaw) * a * DT]; }
    // vertical: falls toward 18 m/s in the spin, 24 m/s in the recovery dive, back to level flight
    const vT = t < AIR.tDive ? -18 : t < AIR.tLevel ? -24 : -24 * (1 - sm((t - AIR.tLevel) / 0.8));
    vy += cl(vT - vy, -10 * DT, 10 * DT) * (t > AIR.tLevel ? 3 : 1);
    p = [p[0] + vh[0] * DT, p[1] + vy * DT, p[2] + vh[1] * DT];
    const pitch = t < AIR.tDive ? -0.12 + 0.05 * Math.sin(2.3 * u) * sm(u) : t < AIR.tLevel ? -0.12 - 0.33 * sm((t - AIR.tDive) / 0.5) : -0.45 * (1 - sm((t - AIR.tLevel) / 0.7));
    const rock = 0.2 * Math.sin(3.1 * u) * (1 - sm((t - AIR.tDive) / 1.2));
    const roll = -1.05 * (1 - sm(u / 0.8)) + rock * sm(u / 0.8);
    out.push({p, yaw, pitch, roll, v: [vh[0], vy, vh[1]]});
  }
  return out;
})();
const simAt = (t: number): Sim => { const x = (cl(t, T0, T1) - T0) / DT, i = Math.min(SIM.length - 2, Math.floor(x)), u = x - i, a = SIM[i], b = SIM[i + 1];
  const L = (p: number, q: number) => p + (q - p) * u; return {p: [L(a.p[0], b.p[0]), L(a.p[1], b.p[1]), L(a.p[2], b.p[2])], yaw: L(a.yaw, b.yaw), pitch: L(a.pitch, b.pitch), roll: L(a.roll, b.roll), v: [L(a.v[0], b.v[0]), L(a.v[1], b.v[1]), L(a.v[2], b.v[2])]}; };
const base = (): JetState => ({p: [0, 0, 0], yaw: 0, pitch: 0, roll: 0, gear: 0, ab: 0.3, canopy: 0, canopyOff: false, seat: true, roll_m: 0, flap: 0, ladder: false,
  missiles: false, lights: true, ctl: {pitch: 0, roll: 0, yaw: 0}, pilot: {look: 0, wave: 0, on: true}});
/** jet A in the air at time t (world) */
export function airA(t: number): JetState {
  const s = simAt(t), u = t - AIR.tS, fl = t > AIR.tS && t < AIR.tDive;   // flailing controls while spinning
  return {...base(), p: add(Z.air, s.p), yaw: s.yaw, pitch: s.pitch, roll: s.roll, ab: t < AIR.tS ? 0.75 : t < AIR.tLevel ? 0.2 : 0.3,
    canopyOff: t >= AIR.tC, seat: t < AIR.tE, pilot: {look: fl ? 0.5 * Math.sin(u * 3.2) : 0, wave: 0, on: t < AIR.tE},
    ctl: fl && t < AIR.tE ? {pitch: Math.sin(u * 5.1), roll: Math.sin(u * 7.3), yaw: Math.sin(u * 4.1)} : {pitch: 0, roll: 0, yaw: 0}};
}
/** jet B: keeps circling, 0.45 rad behind A, a little higher */
export function airB(t: number): JetState {
  const {c, R, w, phi0} = AIR, ph = phi0 + w * (t - T0) - 0.45;
  return {...base(), p: add(Z.air, [c[0] + (R + 12) * Math.cos(ph), c[1] + 6, c[2] + (R + 12) * Math.sin(ph)]), yaw: Math.PI / 2 - ph, pitch: 0.06, roll: -1.0, ab: 0.75,
    pilot: {look: 0.6, wave: 0, on: true}};
}
/** canopy (jettisoned at tC), seat (fired at tE), Gary (leaves the seat at tG, canopy opens from tO) */
const up: V3 = [0, 1, 0];
export function eject(t: number) {
  const jc = airA(AIR.tC), c0 = jetWorld(jc, [-3.55, 1.63, 0]), vc = simAt(AIR.tC).v;
  const tc = Math.max(0, t - AIR.tC), canopy = {p: [c0[0] + (vc[0] + 3) * tc, c0[1] + (vc[1] + 13) * tc - 4.9 * tc * tc, c0[2] + vc[2] * tc] as V3, rot: [3.5 * tc, jc.yaw ?? 0, 2.2 * tc] as V3};
  const s0 = jetWorld(airA(AIR.tE - 0.01), [-3.1, 1.55, 0]), vs = simAt(AIR.tE).v, se = (x: number): V3 => [s0[0] + vs[0] * 0.5 * x + 2 * x, s0[1] + vs[1] * x + 30 * x - 4.9 * x * x, s0[2] + vs[2] * 0.5 * x];
  const ts = Math.max(0, t - AIR.tE), burn = ts > 0 && ts < 0.35 ? 1 - ts / 0.35 : 0;
  const tg = AIR.tG - AIR.tE, g0 = se(tg), v0: V3 = [vs[0] * 0.5 + 2, vs[1] + 30 - 9.8 * tg, vs[2] * 0.5], vT: V3 = [1.5, -5, 0];
  let gp: V3; if (t < AIR.tG) gp = se(ts); else { const q = t - AIR.tG, e = 0.4 * (1 - Math.exp(-q / 0.4)); gp = [g0[0] + vT[0] * q + (v0[0] - vT[0]) * e, g0[1] + vT[1] * q + (v0[1] - vT[1]) * e, g0[2] + vT[2] * q + (v0[2] - vT[2]) * e]; }
  const sp = t < AIR.tG ? se(ts) : add(se(tg + (t - AIR.tG)), [0, -2 * (t - AIR.tG) ** 2, 0]);
  const open = sm((t - AIR.tO) / 0.5), tilt = 0.12 * Math.sin(2.2 * t) * open;
  return {canopy, seat: {p: sp, rot: [0, jc.yaw ?? 0, -0.25 * ts] as V3, burn}, gary: {p: [gp[0], gp[1] - 0.3, gp[2]] as V3, hang: open, wave: 0, sit: t < AIR.tG + 0.15, ry: 0},
    chute: t >= AIR.tO ? {p: add(gp, [0, 1.3 + 5.2, 0]), open, collapse: 0, tilt} : null};
}

// ---------------- farm: glide, touchdown at tTD (x 66), slide to rest at x 0 (2.4 s), engine idles until tOff
export const FARMJ = {tTD: 30.85, xTD: 66, v: 55, slide: 2.4, yRest: -0.74, tOff: 44.2};
export function farmA(t: number): JetState {
  const {tTD, xTD, v, slide, yRest} = FARMJ;
  let x: number, y: number, pitch: number, roll: number;
  if (t < tTD) { const d = tTD - t; x = xTD + v * d; y = yRest + 0.2 + 2.6 * d + 0.4 * d * d; pitch = 0.07 + 0.02 * Math.sin(t * 1.7); roll = 0.05 * Math.sin(t * 1.3); }
  else { const q = cl((t - tTD) / slide); x = xTD * (1 - (1 - (1 - q) * (1 - q))); y = yRest + 0.2 * (1 - sm(q * 4)); pitch = 0.07 * (1 - sm(q * 3)) + 0.02; roll = 0.04 * sm(q * 2) + 0.03 * Math.sin(t * 9) * (1 - q); }
  const ab = 0.12 * (1 - sm((t - (FARMJ.tOff - 0.5)) / 0.7)) * (t > 40 ? 1 : 1);
  return {...base(), p: [x, y, 0], pitch, roll, canopyOff: true, seat: false, lights: false, ab, pilot: {look: 0, wave: 0, on: false}};
}
const slideV = (t: number) => { const {tTD, xTD, slide} = FARMJ, q = (t - tTD) / slide; return q < 0 || q > 1 ? 0 : 2 * xTD * (1 - q) / slide; };
export {slideV};

// ---------------- mountain (local to Z.mtn): the canopy drifts down into the clearing, Gary lands at tLand and waves; two sleds arrive
// v2: the sleds start nearer (v1: 28 m away, so the two-subject frame was 30 m wide and everyone a few pixels tall)
export const MTN = {tLand: 47.55, gary: [-2, 0, 4] as V3, sled: [[-17, 0, 7.5], [-19, 0, 9.5]] as V3[], stop: [[-6.6, 0, 5.4], [-8.2, 0, 6.4]] as V3[]};
// ---------------- base: the 90 airfield's parked jet position (+ Z.base)
export const BASEJ: V3 = add(Z.base, [2, 0, 4]);
export const MUSJ: V3 = Z.museum;
export const REST: V3 = [0, FARMJ.yRest, 0];

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, t = f / 30, zone = ZONE_OF[s.name] ?? 'farm', P: PersonP[] = [], cars: CarP[] = [];
  let jet: JetState = farmA(t), jetB: JetState | null = null, domeYaw = 0, gary: Stage['gary'] = null, chute: Stage['chute'] = null, seat: Stage['seat'] = null, canopy: Stage['canopy'] = null;
  let sleds: V3[] = [], furrow: [number, number] | null = null;
  if (zone === 'farm') {
    if (t < 6) jet = farmA(FARMJ.tTD + 5);   // the hook shows the end result: the jet at rest, engine running
    furrow = t < 6 ? [-1, FARMJ.xTD + 4] : t >= FARMJ.tTD ? [jet.p[0] - 1, FARMJ.xTD + 4] : null;
    cars.push({p: FARM.car, ry: 0, col: '#2c323c'});
    const eyes: V3 = jetWorld(jet, [-1, 1.4, 0]);
    if (s.name === 'sheriff') P.push({who: 'officer', p: [-16.0, 0, 34.0], ...seq(lf, [[0, 'talk', 'worried'], [40, 'point', 'surprised'], [62, 'talk', 'worried']]), talk: true, gaze: 'cam'});
    if (s.name === 'answer') P.push({who: 'officer', p: [-16.0, 0, 34.0], ...seq(lf, [[0, 'idle', 'shock'], [44, 'shrug', 'tired']]), gaze: 'cam'});
    if (s.name === 'wait') { const k = Math.floor(lf / 18) % 4; const L: [string, any, any][] = [['cross', 'tired', false], ['think', 'neutral', false], ['slump', 'tired', true], ['idle', 'closed', true]];
      P.push({who: 'officer', p: [-19.2, 0, 38.4], act: L[k][0] as any, expr: L[k][1], sit: L[k][2], gaze: eyes}); }
  } else if (zone === 'air') {
    if (s.name === 'repair') {   // a later flight: whole jet, gentle bank, low over the cloud deck
      const u = t - S.repair; jet = {...base(), p: add(Z.air, [200 - 80 * u, 40, -400]), roll: 0.35 * Math.sin(u * 1.2), pitch: 0.04, ab: 0.5, missiles: false};
    } else {
      jet = airA(t); jetB = airB(t);
      if (s.name === 'tries') { const y0 = airA(S.tries).yaw ?? 0; domeYaw = y0 - (jet.yaw ?? 0); jet = {...jet, yaw: y0}; jetB = null; }
      if (t >= AIR.tC - 0.2) { const e = eject(t); canopy = t >= AIR.tC && t < AIR.tC + 3 ? e.canopy : null; seat = t >= AIR.tE - 0.05 && t < AIR.tE + 3.5 ? e.seat : null; gary = t >= AIR.tE ? e.gary : null; chute = e.chute; }
    }
  } else if (zone === 'mtn') {
    const d = MTN.tLand - t, cy = d > 0 ? 6.5 + 7 * d : 6.5, gp = add(Z.mtn, [MTN.gary[0] - 1.5 * Math.max(0, d), 0, MTN.gary[2]]);
    gary = {p: [gp[0], Math.max(0, cy - 6.5), gp[2]], hang: d > 0 ? 1 : 1 - sm(-d / 0.5), wave: s.name === 'rescue' ? sm((lf - 6) / 8) : 0, sit: false, ry: s.name === 'rescue' ? -0.5 : 0};
    chute = {p: add(gp, [d > 0 ? 0 : 2.2 * sm(-d / 0.7), cy, 0]), open: 1, collapse: d > 0 ? 0 : sm(-d / 0.7), tilt: d > 0 ? 0.08 * Math.sin(t * 2) : 1.2 * sm(-d / 0.7)};
    const q = sm((t - S.rescue + 0.3) / 1.6); sleds = MTN.sled.map((a, i) => add(Z.mtn, [a[0] + (MTN.stop[i][0] - a[0]) * q, 0, a[2] + (MTN.stop[i][2] - a[2]) * q]));
    if (s.name === 'rescue') sleds.forEach((p, i) => P.push({who: i ? 'gent' : 'tinker', p: [p[0] - 0.35, 0, p[2]], act: i ? 'idle' : 'wave', expr: 'happy', sit: true, gaze: gary!.p, bg: i > 0}));
  } else if (zone === 'museum') {
    jet = {...base(), p: MUSJ, gear: 1, ab: 0, lights: false, pilot: {look: 0, wave: 0, on: false}};
    const ck: V3 = jetWorld(jet, JET.cockpit), M = Z.museum;
    P.push({who: 'dandy', p: add(M, [-5.2, 0, 6.0]), ...seq(lf, [[0, 'point', 'happy'], [30, 'present', 'grin']]), gaze: ck});
    P.push({who: 'tyke', p: add(M, [-3.7, 0, 6.4]), act: 'bounce', expr: 'happy', gaze: ck});
    P.push({who: 'miss', p: add(M, [1.7, 0, 6.5]), act: 'idle', expr: 'happy', gaze: ck, bg: true});
    P.push({who: 'gent', p: add(M, [6.0, 0, 5.9]), act: 'think', expr: 'neutral', gaze: ck, bg: true});
  } else {   // base: nine years later, Gary in the same jet, canopy open, ladder on; he looks at us and waves
    jet = {...base(), p: BASEJ, gear: 1, ab: 0.08, canopy: 1, ladder: true, lights: true,
      pilot: {look: 0.75 * sm((t - S.nine - 0.4) / 0.5), wave: s.name === 'back' ? sm((lf - 4) / 10) : 0, on: true}};
  }
  // camera subjects that move (centres just outside the solids on the camera side)
  const props: Record<string, [V3, V3]> = {
    jet: [jetWorld(jet, [-1.0, 1.5, 0.95]), [5.3, 1.8, 3.4]], cockpit: [jetWorld(jet, [-3.28, 2.0, 0.4]), [0.8, 0.55, 0.45]],
    tail: [jetWorld(jet, [3.6, 1.45, 0.95]), [1.6, 0.9, 1.0]], nozzle: [jetWorld(jet, [4.7, 1.27, 0.3]), [0.7, 0.6, 0.7]],
    jetB: jetB ? [jetWorld(jetB, [-1.0, 1.5, 0.95]), [5.3, 1.8, 3.4]] : [[0, 0, 0], [1, 1, 1]], cockpitB: jetB ? [jetWorld(jetB, [-3.28, 2.0, 0.4]), [0.8, 0.55, 0.45]] : [[0, 0, 0], [1, 1, 1]],
    gary: gary ? [add(gary.p, [0, 0.75, 0]), [0.45, 0.8, 0.45]] : [[0, 0, 0], [1, 1, 1]], chute: chute ? [add(chute.p, [0, -1.0, 0]), [3.0, 1.6, 3.0]] : gary ? [add(gary.p, [0, 3, 0]), [1.5, 3, 1.5]] : [[0, 0, 0], [1, 1, 1]],
    seat: seat ? [add(seat.p, [0, 0.6, 0]), [0.6, 0.9, 0.6]] : [[0, 0, 0], [1, 1, 1]], sleds: sleds.length ? [add(sleds[0], [1, 0.7, -1.6]), [2.4, 0.8, 2.6]] : [[0, 0, 0], [1, 1, 1]],
  };
  return {people: P, carts: [], extra: [], cars, meters: [] as MeterP[], things: {}, clock: 12, nStoryCars: cars.length, zone, jet, jetB, domeYaw, props, t, gary, chute, seat, canopy, sleds, furrow};
}

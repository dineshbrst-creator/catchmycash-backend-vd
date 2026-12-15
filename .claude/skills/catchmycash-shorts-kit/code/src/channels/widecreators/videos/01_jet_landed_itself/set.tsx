// 01 set: mounts ONLY the zone of the current shot (world.tsx), so the sky domes / backdrops of other zones never show.
//   farm: winter sky + snow ridges (sky.tsx 'winter'), the field, the jet (belly-landed / gliding / sliding), the sheriff's car,
//         snow spray on the slide, the engine blowing snow back while it idles, light flurries
//   air:  high dome (turns with st.domeYaw in the cockpit-locked shot), both jets with wing-tip vapour, cloud wisps, the canopy,
//         the seat (rocket + smoke), Gary in the seat / under the canopy
//   mtn:  winter sky, the clearing, Gary + canopy, snowmobiles · museum: the hall + the jet · base: the 90 airfield (offset) + the jet
import './channel';   // channel profile + wardrobe (keep first)
import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {Tod} from '../../../../engine/look/look';
import {LOOK_DOF, LOOK_FOG} from '../../../../engine/look/look';
// this video only (read per frame by Video.tsx; only this video imports this file): crisp far background, open-country haze
LOOK_DOF.cInfScale = 0.15;
(LOOK_FOG as any).day = {...(LOOK_FOG as any).day, near: 90, far: 560};
import {useFighterJetMats, FighterJet, VapourTrail, JetCanopy} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJet';
import {jetWorld, JET} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJetData';
import {Car} from '../../../../engine/kits/downtown/street';
import {useAirfieldMats, Airfield} from '../90_fighter_jet_showcase/airfield';
import {Backdrop, useBackdrop, HighDome, useHighDome} from './sky';
import {useWorldMats, FarmSet, MountainSet, MuseumSet, PilotFig, Parachute, EjectSeat, Snowmobile, Puffs, Flakes, Z, R} from './world';
import {airA, airB, farmA, slideV, FARMJ, AIR, type Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};   // sound is mixed + muxed after the render (engine/tools/mix.py)
/** day paint as in the 90 demo: a warm, slightly darker multiply so the grey paint stays neutral under the blue fill */
const dayPaint = <T extends Record<string, any>>(m: T) => { if (!m.__day) { for (const k of ['skin', 'top', 'side', 'under']) m[k]?.color?.multiply(new THREE.Color(0.86, 0.85, 0.8)); (m as any).__day = true; } return m; };
export const useSetData = () => ({w: useWorldMats(), j: dayPaint(useFighterJetMats({num: '07'})), j2: dayPaint(useFighterJetMats({num: '12'})),
  snow: useBackdrop('winter'), high: useHighDome(), af: useAirfieldMats()});
type D = ReturnType<typeof useSetData>;
type P = {d: D; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const V = (a: number[], b: number[], k = 1): [number, number, number] => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];

/** snow thrown up while the belly slides (seeded per emission frame: every render process draws the same puffs) + the touchdown burst */
function sprayList(f: number) {
  // v2: thinner and lower (v1 built a 3 m-puff wall that hid the jet from every farm camera): the plume trails behind the
  // belly and rises; little goes sideways toward the lenses (+z)
  const out: number[][] = [], LIFE = 30;
  for (let te = f - LIFE; te <= f; te++) {
    const t = te / 30, v = slideV(t); if (v < 4) continue;
    const j = farmA(t), age = (f - te) / 30, rnd = R(te * 97 + 13), n = Math.abs(t - FARMJ.tTD) < 0.1 ? 8 : 3;
    for (let k = 0; k < n; k++) {
      const side = rnd() > 0.5 ? 1 : -1, src = jetWorld(j, [-0.5 + rnd() * 4, 0.5, side * (0.6 + rnd() * 2.2)]);
      const vel = [-0.3 * v + (rnd() - 0.5) * 3, 2.5 + rnd() * 4, side * (side > 0 ? 1 + rnd() * 2 : 2 + rnd() * 4)];
      const p = V(src, vel, age); p[1] = Math.max(0.15, p[1] - 4.9 * age * age);
      out.push([p[0], p[1], p[2], (0.3 + 1.15 * age) * (0.7 + 0.6 * rnd()), Math.floor(age / LIFE * 30 * 3), 0.8]);
    }
  }
  return out;
}
/** the idling engine blows loose snow back from the nozzle (and stops when the fuel runs out) */
function washList(f: number, st: Stage) {
  const out: number[][] = [], LIFE = 42; if (slideV(f / 30) > 0) return out;
  for (let te = f - LIFE; te <= f; te += 2) {
    const j = te / 30 < 6 ? st.jet : farmA(te / 30); if (j.ab < 0.03 || (te / 30 > 6 && te / 30 < FARMJ.tTD + FARMJ.slide)) continue;
    const age = (f - te) / 30, rnd = R(te * 31 + 5), noz = jetWorld(j, JET.nozzle);
    for (let k = 0; k < 2; k++) out.push([noz[0] + 1 + age * (8 + 3 * rnd()), 0.2 + age * (0.5 + rnd()), noz[2] + (rnd() - 0.5) * (0.6 + age * 3), 0.18 + age * 1.1, Math.floor(age / 1.4 * 3), 0.6]);
  }
  return out;
}
const tips = (pose: (t: number) => Stage['jet'], f: number, side: 0 | 1, n = 24) => Array.from({length: n}, (_, k) => jetWorld(pose(f / 30 - k * 0.045), JET.tips[side]));

export const SetBefore: React.FC<P> = ({d, f, st, cam}) => {
  const w = d.w, z = st.zone, t = f / 30;
  const off = useMemo(() => new THREE.Vector3(...Z.base), []);
  if (z === 'farm') return (<>
    <Backdrop b={d.snow} cam={cam} />
    <FarmSet m={w} furrow={st.furrow} />
    <FighterJet m={d.j} j={{...st.jet, f}} />
    {st.cars.map((c, i) => <Car key={i} c={c} />)}
    <Puffs mats={w.puff} list={sprayList(f)} /><Puffs mats={w.puff} list={washList(f, st)} />
    <Flakes m={w} cam={cam} f={f} />
  </>);
  if (z === 'air') { const dog = t < AIR.tS + 0.6 && st.jetB;
    return (<>
      <HighDome h={d.high} cam={cam} yaw={st.domeYaw} />
      <FighterJet m={d.j} j={{...st.jet, f}} />
      {st.jetB && <FighterJet m={d.j2} j={{...st.jetB, f}} />}
      {dog && [0, 1].map((s) => <VapourTrail key={'a' + s} m={d.j} pts={tips(airA, f, s as 0 | 1)} w={0.14} o={0.75 * (1 - Math.max(0, (t - AIR.tS) / 0.6))} />)}
      {st.jetB && t < 24.8 && [0, 1].map((s) => <VapourTrail key={'b' + s} m={d.j2} pts={tips(airB, f, s as 0 | 1)} w={0.14} o={0.7} />)}
      {st.canopy && <group position={st.canopy.p} rotation={st.canopy.rot}><JetCanopy m={d.j} /></group>}
      {st.seat && <EjectSeat m={w} j={d.j} p={st.seat.p} rot={st.seat.rot} burn={st.seat.burn} f={f} />}
      {st.gary && <PilotFig m={w} j={d.j} p={st.gary.sit && st.seat ? V(st.seat.p, [0, 0.25, 0]) : st.gary.p} ry={st.gary.ry} hang={st.gary.hang} sit={st.gary.sit} f={f} />}
      {st.chute && <Parachute m={w} p={st.chute.p} open={st.chute.open} tilt={st.chute.tilt} />}
    </>); }
  if (z === 'mtn') return (<>
    <Backdrop b={d.snow} cam={cam} />
    <group position={Z.mtn}><MountainSet m={w} /></group>
    {st.gary && <PilotFig m={w} j={d.j} p={st.gary.p} ry={st.gary.ry} hang={st.gary.hang} wave={st.gary.wave} f={f} />}
    {st.chute && <Parachute m={w} p={st.chute.p} open={1} collapse={st.chute.collapse} tilt={st.chute.tilt} />}
    {st.sleds.map((p, i) => <Snowmobile key={i} m={w} p={p} ry={-0.12} col={(i + 1) as 1 | 2} />)}
    <Flakes m={w} cam={cam} f={f} />
  </>);
  if (z === 'museum') return (<>
    <group position={Z.museum}><MuseumSet m={w} /></group>
    <FighterJet m={d.j} j={{...st.jet, f}} />
  </>);
  return (<>
    <group position={Z.base}><Airfield m={d.af} f={f} tod={'day'} cam={cam.clone().sub(off)} parked={[2, 0, 4]} /></group>
    <FighterJet m={d.j} j={{...st.jet, f}} />
  </>);
};
export const SetAfter: React.FC<P> = () => null;

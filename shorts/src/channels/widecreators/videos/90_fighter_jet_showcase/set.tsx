// 90 set v2: a small original airbase (airfield.tsx) in golden light + the Kestrel (obj.fighter-jet v1.1) driven by stage.jet,
// with wing-tip vapour trails (VapourTrail) and jet-wash dust on the runway; a second Kestrel in the hangar.
import './channel';   // channel profile + wardrobe (keep first)
import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {Tod} from '../../../../engine/look/look';
import {lookToon as toon, LOOK_DOF, LOOK_FOG} from '../../../../engine/look/look';
// v3 (owner: "sky and background… more crisp and real"): background blur for THIS video only, 0.47 -> 0.15 x the solver's cInf.
// Video.tsx reads LOOK_DOF.cInfScale every frame and only this video imports this file, so other videos keep 0.47.
LOOK_DOF.cInfScale = 0.15;
// v4 natural day: the engine's day haze (near 16 / far 120 m, made for streets) put a milky veil on the jet and the hangar 20-40 m away.
// An airfield is open country: push it back for THIS video only (read per frame by Video.tsx, like LOOK_DOF).
(LOOK_FOG as any).day = {...(LOOK_FOG as any).day, near: 70, far: 420};
import {useFighterJetMats, FighterJet, VapourTrail} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJet';
import {jetWorld, JET} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJetData';
import {useAirfieldMats, Airfield} from './airfield';
import {HANGAR_JET, jetAt, tipTrail, type Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
/** v4 day: under the blue sky fill and high sun the cool grey paint read lavender-white from above. A slight warm, darker
 *  multiply on the paint materials of THIS video's jets brings it back to a neutral grey (object file untouched). */
const dayPaint = <T extends Record<string, any>>(m: T) => { if (!m.__day) { for (const k of ['skin', 'top', 'side', 'under']) m[k]?.color?.multiply(new THREE.Color(0.86, 0.85, 0.8)); (m as any).__day = true; } return m; };
export const useSetData = () => ({a: useAirfieldMats(), j: dayPaint(useFighterJetMats({num: '07'})), j2: dayPaint(useFighterJetMats({num: '12'})),
  dust: useMemo(() => [0.42, 0.26, 0.12].map((o) => toon({color: '#d8c2a6', transparent: true, opacity: o, depthWrite: false})), [])});
type D = ReturnType<typeof useSetData>;
type P = {d: D; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const sph = new THREE.SphereGeometry(1, 14, 10);
/** jet wash: dust / heat puffs left on the runway behind the nozzle while the jet is on (or just above) the ground. Each puff grows
 *  from small and fades out over its life (no pops); seeded per emission frame so every render process draws the same puffs. */
const JetWash: React.FC<{d: D; f: number}> = ({d, f}) => {
  const out: React.ReactNode[] = [], LIFE = 36;
  for (let te = f - LIFE; te <= f; te += 2) {
    const j = jetAt(te); if (j.ab < 0.6 || j.p[1] > 3 || te < 0) continue;
    const age = f - te, u = age / LIFE, rnd = R(te * 131 + 7), noz = jetWorld(j, JET.nozzle);
    for (let k = 0; k < 3; k++) {
      const side = (rnd() - 0.5) * 2, sz = (0.35 + u * 1.9) * (0.8 + rnd() * 0.5);
      const p: [number, number, number] = [noz[0] + 2.5 + u * 5 + rnd() * 1.5, 0.15 + sz * 0.45, noz[2] + side * (0.6 + u * 2.6)];
      out.push(<mesh key={te * 3 + k} geometry={sph} material={d.dust[Math.min(2, Math.floor(u * 3))]} position={p} scale={[sz * 1.4, sz * 0.6, sz]} />);
    }
  }
  return <>{out}</>;
};
export const SetBefore: React.FC<P> = ({d, f, st, cam, tod}) => {
  const tr = st.trails;
  return (<>
    <Airfield m={d.a} f={f} tod={tod} cam={cam} parked={st.jet.parked ? st.jet.p : null} />
    <FighterJet m={d.j} j={{...st.jet, f}} />
    <FighterJet m={d.j2} j={{p: HANGAR_JET, f, missiles: false, lights: false, pilot: {on: false}, burnLight: 0}} />
    <JetWash d={d} f={f} />
    {tr > 0.02 && [0, 1].map((s) => <VapourTrail key={s} m={d.j} pts={tipTrail(f, s as 0 | 1)} w={0.16} o={0.8 * tr} />)}
  </>);
};
export const SetAfter: React.FC<P> = () => null;

// 90 set: a small original airbase (airfield.tsx) + the Kestrel (obj.fighter-jet) driven by stage.jet; a second Kestrel in the hangar.
import './channel';   // channel profile + wardrobe (keep first)
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../../../engine/look/look';
import {useFighterJetMats, FighterJet} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJet';
import {useAirfieldMats, Airfield} from './airfield';
import {HANGAR_JET, type Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => ({a: useAirfieldMats(), j: useFighterJetMats({num: '07'}), j2: useFighterJetMats({num: '12'})});
type D = ReturnType<typeof useSetData>;
type P = {d: D; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
export const SetBefore: React.FC<P> = ({d, f, st, cam, tod}) => (<>
  <Airfield m={d.a} f={f} tod={tod} cam={cam} parked={st.jet.parked ? st.jet.p : null} />
  <FighterJet m={d.j} j={{...st.jet, f}} />
  <FighterJet m={d.j2} j={{p: HANGAR_JET, f, missiles: false, lights: false, pilot: {on: false}}} />
</>);
export const SetAfter: React.FC<P> = () => null;

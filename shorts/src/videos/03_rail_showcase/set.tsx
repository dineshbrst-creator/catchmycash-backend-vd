// 03 set: the rail kit (station + countryside + train). No town.
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {useRailMats, Station, Train, Steam, RAIL, type RailMats} from '../../engine/kits/rail/rail';
import {trainX, X_STOP, F_STOP, COACHES, type Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useRailMats({name: 'CATCHMYCASH', num: '7', station: 'MAPLE CREEK'});
type P = {d: RailMats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
export const SetBefore: React.FC<P> = ({d, f, st, tod}) => (<>
  <Station m={d} f={f} tod={tod} signal={-0.7} />
  <Train m={d} t={{x: st.train.x, f, xAt: trainX, coaches: COACHES, bell: st.train.bell, bob: st.train.bob}} />
  {[-1, 1].map((s) => <Steam key={s} m={d} f={f} f0={F_STOP - 14} dur={44} at={[X_STOP + 1.0, RAIL.y + 0.74, RAIL.z + s * 1.3]} dir={[0.25, -0.05, s * 0.8]} n={5} size={0.14} />)}
  <Steam m={d} f={f} f0={F_STOP + 22} dur={26} at={[X_STOP + 4.05, RAIL.y + 2.5, RAIL.z]} dir={[0.1, 1, 0]} n={6} size={0.16} />
</>);
export const SetAfter: React.FC<P> = () => null;

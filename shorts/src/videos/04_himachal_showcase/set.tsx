// 04 set: the Himachal kit (hill bazaar, river + footbridge, temple, deodars, 3D snow peaks). No town.
import './channel';   // channel profile + wardrobe (keep first)
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {useHimachalMats, Himachal, type HimMats} from '../../engine/kits/himachal/himachal';
import type {Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useHimachalMats({town: 'MANALI', km: 2});
type P = {d: HimMats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
export const SetBefore: React.FC<P> = ({d, f, tod}) => <Himachal m={d} f={f} tod={tod} />;
export const SetAfter: React.FC<P> = () => null;

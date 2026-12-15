// 90 set: the Chandigarh kit (sector market, plaza, chowk, avenue, Shivalik sky). No town.
import './channel';   // channel profile + wardrobe (keep first)
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../../../engine/look/look';
import {useChandigarhMats, Chandigarh, type ChdMats} from '../../../../engine/kits/chandigarh/chandigarh';
import type {Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useChandigarhMats({sector: 17});
type P = {d: ChdMats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
export const SetBefore: React.FC<P> = ({d, f, tod}) => <Chandigarh m={d} f={f} tod={tod} />;
export const SetAfter: React.FC<P> = () => null;

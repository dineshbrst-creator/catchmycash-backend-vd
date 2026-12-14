// 02 set: picks the environment per shot (st.env). 1879 Dayton: no cars; a few anachronistic shop signs renamed.
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {Town, StreetClock} from '../../engine/kits/downtown/town';
import {UNITS} from '../../engine/kits/downtown/townData';
import {useSaloonMats, Saloon, Front, Workshop, EngineRoom, Ship, Cashier, type SaloonMats} from '../../engine/kits/saloon/saloon';
import type {Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
// 1879: rename signs the town kit painted for the 1930s (runs before the town atlas is painted on first render)
const RENAME: Record<string, string> = {'RADIO SHOP': 'TELEGRAPH', 'RIALTO': 'OPERA HOUSE', 'GARAGE': 'LIVERY', 'GAS': 'HORSES', 'THE OKLAHOMA NEWS': 'DAYTON DAILY NEWS',
  'HOTEL KINGKADE': 'PHILLIPS HOUSE', 'HOTEL LEE': 'BECKEL HOUSE', 'RECORDS': 'PIANOS', "KERR'S": "ELDER'S", 'DINER': 'OYSTER BAR', 'INSURANCE': 'FIRE INSURANCE'};
for (const u of UNITS) { if (RENAME[u.sign]) u.sign = RENAME[u.sign]; if (u.blade && RENAME[u.blade]) u.blade = RENAME[u.blade]; }
export const useSetData = () => useSaloonMats();
type P = {d: SaloonMats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
export const SetBefore: React.FC<P> = ({d, f, st, tod}) => {
  switch (st.env) {
    case 'street': return <><Town tod={tod} /><StreetClock hours={7.6} /><Front m={d} /></>;
    case 'ncr': return <><Town tod={tod} /><StreetClock hours={10.2} /><Front m={d} ncr /></>;
    case 'ship': return <Ship m={d} f={f} />;
    case 'engine': return <EngineRoom m={d} turns={st.turns} bulb={st.bulb} />;
    case 'work': return <Workshop m={d} w={st.work} cash={st.cash ?? {p: [0, 0, 0]}} />;
    default: return <Saloon m={d} s={{...st.sal, cash: st.cash}} />;
  }
};
export const SetAfter: React.FC<P> = () => null;
export {Cashier};

// The edit's data: which part of each Earth Studio render is used, and what the hanging signs say when (global frames, 30 fps).
import type {LonLat} from '../../../../engine/map/geo';
// a, b = first frame on the timeline and first frame after it; src = first frame of the render; last = its last frame (the hold)
export const MAPS = [
  {name: '01_Sector16_close', a: 150, b: 220, src: 50, last: 119}, {name: '02_Sector27_close', a: 309, b: 375, src: 54, last: 119}, {name: '03_DividingRoad', a: 633, b: 723, src: 60, last: 149},
  {name: '05_Bargad_29D', a: 774, b: 866, src: 28, last: 119}, {name: '06_Aam_35A', a: 1074, b: 1179, src: 15, last: 119}, {name: '07_JanMarg', a: 1420, b: 1508, src: 32, last: 119},
  {name: '08_UdyanPath', a: 1719, b: 1809, src: 30, last: 119}, {name: '09_Peepal_9C_v2', a: 2004, b: 2126, src: 28, last: 149}, {name: '04_Chandigarh_8stops_v2', a: 2382, b: 2466, src: 96, last: 179},
];
export const MODELS: [number, number][] = [[254, 308], [418, 459], [460, 632], [866, 1073], [1179, 1419], [1580, 1718], [1809, 2003], [2126, 2381]];
export const PLACES = [
  {f: 150, n: '01', t: 'SECTOR 16', s: 'market'}, {f: 309, n: '02', t: 'SECTOR 27', s: 'market'}, {f: 460, n: '03', t: 'KAUNSA PHAL?', s: '5 pankhon waala'}, {f: 633, n: '03', t: '27 | 28', s: 'dividing road'},
  {f: 774, n: '04', t: 'SECTOR 29-D', s: 'market parking'}, {f: 1074, n: '05', t: 'SECTOR 35-A', s: '35-D market ke saamne'}, {f: 1420, n: '06', t: 'JAN MARG', s: 'Sector 35 aur 36 ke beech'},
  {f: 1719, n: '07', t: 'UDYAN PATH', s: 'Sector 15 aur 16 ke beech'}, {f: 2004, n: '08', t: 'SECTOR 9-C', s: 'aakhri sawaal'}, {f: 2172, n: '08', t: 'PARK SE PEHLE?', s: 'Sector 9-C'}, {f: 2291, n: '08', t: 'KALIBARD', s: 'puraana gaon'}, {f: 2382, n: '', t: 'KITNE PEHCHAANE?', s: 'Chandigarh ke 8 ped'},
];
// null = the name sign is pulled up; '?' = the question is open; a name appears on its spoken word (see check.ts)
export const NAMES: {f: number; t: string | null; c?: string}[] = [
  {f: 184, t: 'AMALTAS', c: '#B97A00'}, {f: 301, t: null}, {f: 316, t: '?'}, {f: 375, t: 'PINK CASSIA', c: '#C22F67'}, {f: 452, t: null}, {f: 474, t: '?'}, {f: 565, t: 'ARJUN'}, {f: 766, t: null},
  {f: 872, t: '?'}, {f: 948, t: 'BARGAD'}, {f: 1066, t: null}, {f: 1179, t: 'AAM'}, {f: 1412, t: null}, {f: 1512, t: '?'}, {f: 1561, t: 'CHUKRASIA'}, {f: 1711, t: null}, {f: 1790, t: '?'}, {f: 1842, t: 'PILKHAN'}, {f: 1996, t: null},
  {f: 2130, t: '?'}, {f: 2142, t: '3 PEEPAL'}, {f: 2176, t: '?'}, {f: 2263, t: 'EK TALAAB', c: '#17657A'}, {f: 2374, t: null},
];
// the eight stops on the last map: a place in or on the named sector or road, never the position of a tree (facts.md)
export const STOPS8: {tree: string; at: LonLat; side: 1 | -1}[] = [
  {tree: 'Amaltas', at: [76.77659, 30.74694], side: -1}, {tree: 'Pink Cassia', at: [76.79841, 30.72297], side: -1}, {tree: 'Arjun', at: [76.79750, 30.71800], side: -1}, {tree: 'Bargad', at: [76.79051, 30.71211], side: -1},
  {tree: 'Aam', at: [76.76010, 30.72690], side: 1}, {tree: 'Chukrasia', at: [76.75990, 30.73110], side: 1}, {tree: 'Pilkhan', at: [76.77900, 30.75190], side: 1}, {tree: 'Peepal', at: [76.79430, 30.74655], side: 1},
];

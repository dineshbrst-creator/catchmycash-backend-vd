// The edit's data, v3 (C3.17: v2's "did you know" plus the follow card at the end; no credit text on the picture). One table for the whole reel. All numbers are global frames (30 fps, 0-2699).
// map: src = first frame of the render used, played 1:1 and held on its last frame. model: keys = [frame of the reel, frame of the Blender scene].
import type {LonLat} from '../../../../engine/map/geo';
export type Seg = {id: string; a: number; b: number; kind: 'map' | 'model' | 'photo' | 'card'; map?: string; src?: number; last?: number; scene?: string; keys?: [number, number][]};
export const END = 2700;
export const SEGS: Seg[] = [
  {id: 'open', a: 0, b: 39, kind: 'photo'},
  {id: 'city', a: 39, b: 108, kind: 'map', map: '04_Chandigarh_8stops_v2', src: 92, last: 179},
  {id: 'hAam', a: 108, b: 132, kind: 'model', scene: 'aam', keys: [[108, 1228], [132, 1252]]},
  {id: 'hCassia', a: 132, b: 150, kind: 'photo'},
  {id: 'hAmaltas', a: 150, b: 188, kind: 'model', scene: 'amaltas', keys: [[150, 268], [188, 306]]},
  {id: 'plan', a: 188, b: 349, kind: 'map', map: '04_Chandigarh', src: 20, last: 179},
  {id: 'tease', a: 349, b: 518, kind: 'model', scene: 'peepal', keys: [[349, 2128], [446, 2196], [518, 2240]]},
  // 01 Sector 16
  {id: 'm16', a: 518, b: 578, kind: 'map', map: '01_Sector16_close', src: 60, last: 119}, {id: 'p16', a: 578, b: 640, kind: 'photo'},
  {id: 'x16', a: 640, b: 700, kind: 'model', scene: 'amaltas', keys: [[640, 254], [700, 308]]},
  // 02 Sector 27
  {id: 'm27', a: 700, b: 768, kind: 'map', map: '02_Sector27_close', src: 52, last: 119}, {id: 'p27', a: 768, b: 823, kind: 'photo'},
  {id: 'x27', a: 823, b: 883, kind: 'model', scene: 'cassia', keys: [[823, 420], [883, 459]]},
  // 03 the 27/28 road
  {id: 'm28', a: 883, b: 946, kind: 'map', map: '03_DividingRoad', src: 87, last: 149}, {id: 'p28', a: 946, b: 998, kind: 'photo'},
  {id: 'fruit', a: 998, b: 1064, kind: 'model', scene: 'arjun', keys: [[998, 478], [1017, 499], [1044, 534], [1064, 558]]}, {id: 'bark', a: 1064, b: 1151, kind: 'photo'},
  // 04 Sector 29-D
  {id: 'm29', a: 1151, b: 1222, kind: 'map', map: '05_Bargad_29D', src: 49, last: 119},
  {id: 'bargad', a: 1222, b: 1417, kind: 'model', scene: 'bargad', keys: [[1222, 872], [1262, 926], [1308, 978], [1342, 996], [1380, 1036], [1417, 1073]]},
  // 05 Sector 35-A
  {id: 'm35', a: 1417, b: 1456, kind: 'map', map: '06_Aam_35A', src: 81, last: 119},
  {id: 'aam', a: 1456, b: 1662, kind: 'model', scene: 'aam', keys: [[1456, 1184], [1540, 1262], [1578, 1312], [1621, 1366], [1662, 1410]]},
  // 06 Jan Marg
  {id: 'mJan', a: 1662, b: 1756, kind: 'map', map: '07_JanMarg', src: 26, last: 119}, {id: 'pChu', a: 1756, b: 1802, kind: 'photo'},
  {id: 'pod', a: 1802, b: 1908, kind: 'model', scene: 'chukrasia', keys: [[1802, 1590], [1818, 1607], [1862, 1660], [1908, 1716]]},
  // 07 Udyan Path
  {id: 'mUdy', a: 1908, b: 1966, kind: 'map', map: '08_UdyanPath', src: 62, last: 119},
  {id: 'pilkhan', a: 1966, b: 2086, kind: 'model', scene: 'pilkhan', keys: [[1966, 1836], [2036, 1924], [2078, 1990], [2086, 1997]]},
  // 08 Sector 9-C
  {id: 'm9', a: 2086, b: 2200, kind: 'map', map: '09_Peepal_9C_v2', src: 36, last: 149},
  {id: 'pond', a: 2200, b: 2442, kind: 'model', scene: 'peepal', keys: [[2200, 2128], [2246, 2176], [2372, 2246], [2384, 2259], [2414, 2296], [2442, 2336]]},
  // the end
  {id: 'eight', a: 2442, b: 2490, kind: 'map', map: '04_Chandigarh_8stops_v2', src: 132, last: 179}, {id: 'recall', a: 2490, b: 2546, kind: 'card'}, {id: 'follow', a: 2546, b: 2693, kind: 'card'}, {id: 'close', a: 2693, b: 2700, kind: 'photo'},
];
export const seg = (id: string) => SEGS.find((s) => s.id === id)!;
export const segAt = (g: number) => SEGS.find((s) => g >= s.a && g < s.b) ?? SEGS[SEGS.length - 1];
/** frame of the Blender scene at a frame of the reel: a smooth curve through the keys that never runs backwards (monotone cubic) */
export const sceneFrame = (s: Seg, g: number) => {
  const K = s.keys!, n = K.length, d = K.slice(1).map((k, i) => (k[1] - K[i][1]) / (k[0] - K[i][0]));
  const m = K.map((_, i) => i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : 2 / (1 / d[i - 1] + 1 / d[i])), i = Math.max(0, Math.min(n - 2, K.findIndex((k) => g < k[0]) < 0 ? n - 2 : K.findIndex((k) => g < k[0]) - 1));
  const h = K[i + 1][0] - K[i][0], t = Math.max(0, Math.min(1, (g - K[i][0]) / h)), t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * K[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * K[i + 1][1] + (t3 - t2) * h * m[i + 1];
};
export const modelTimes = () => Object.fromEntries(SEGS.filter((s) => s.kind === 'model').flatMap((s) => Array.from({length: s.b - s.a}, (_, i) => [s.a + i, Math.round(sceneFrame(s, s.a + i) * 1000) / 1000])));
// the green sign: place, small line, counter
export const PLACES = [
  {f: -8, n: '', t: 'KYA AAPKO PATA HAI?', s: 'Chandigarh ke 8 ped'}, {f: 188, n: '', t: 'HAR SECTOR KA RANG', s: 'Chandigarh ki planning'}, {f: 349, n: '', t: 'AAKHRI 3 PED', s: 'ek khoya hua talaab?'},
  {f: 518, n: '01', t: 'SECTOR 16', s: 'market'}, {f: 700, n: '02', t: 'SECTOR 27', s: 'market'}, {f: 883, n: '03', t: '27 | 28', s: 'dividing road'}, {f: 1151, n: '04', t: 'SECTOR 29-D', s: 'market parking'},
  {f: 1417, n: '05', t: 'SECTOR 35-A', s: '35-D market ke saamne'}, {f: 1662, n: '06', t: 'JAN MARG', s: 'Sector 35 aur 36 ke beech'}, {f: 1908, n: '07', t: 'UDYAN PATH', s: 'Sector 15 aur 16 ke beech'},
  {f: 2086, n: '08', t: 'AB, WO RAAZ', s: 'aakhri 3 ped'}, {f: 2140, n: '08', t: 'SECTOR 9-C', s: 'ek park mein'}, {f: 2333, n: '08', t: 'PARK SE PEHLE?', s: 'Sector 9-C'}, {f: 2380, n: '08', t: 'KALIBARD', s: 'puraana gaon'},
  {f: 2442, n: '', t: 'AAPKA SECTOR?', s: 'Chandigarh ke 8 ped'},
];
// the cream sign below it. null = pulled up; '?' = open; a tree's name comes on its spoken word (check.ts)
export const NAMES: {f: number; t: string | null; c?: string}[] = [
  {f: 446, t: '?'}, {f: 508, t: null}, {f: 578, t: 'AMALTAS', c: '#B97A00'}, {f: 692, t: null}, {f: 708, t: '?'}, {f: 785, t: 'PINK CASSIA', c: '#C22F67'}, {f: 875, t: null}, {f: 895, t: '?'}, {f: 957, t: 'ARJUN'}, {f: 1143, t: null},
  {f: 1228, t: 'BARGAD'}, {f: 1409, t: null}, {f: 1457, t: 'AAM'}, {f: 1654, t: null}, {f: 1760, t: 'CHUKRASIA'}, {f: 1900, t: null}, {f: 1938, t: '?'}, {f: 1962, t: 'PILKHAN'}, {f: 2078, t: null},
  {f: 2222, t: '3 PEEPAL'}, {f: 2333, t: '?'}, {f: 2402, t: 'EK TALAAB', c: '#17657A'}, {f: 2434, t: null},
];
// small fact plates, lower right: a, b = frames; each number has its source in facts.md
export const FACTS: {a: number; b: number; t: string; s: string; heart?: boolean; y?: number}[] = [
  {a: 642, b: 696, t: 'April–June', s: 'phool ka mausam'}, {a: 963, b: 1013, t: '82 Arjun ped', s: '2007 ki ginti'}, {a: 1080, b: 1147, t: 'Arjun ki chhaal', s: 'Ayurveda mein dil ke liye', heart: true},
  {a: 1262, b: 1338, t: '150+ saal purana', s: 'Heritage guide ke mutabik'}, {a: 1558, b: 1652, t: 'Kareeb 300 saal', s: 'Heritage guide ke mutabik'}, {a: 2272, b: 2330, t: 'Kareeb 250 saal', s: 'sabse bada Peepal'},
];
// the eight stops on the last map: a place in or on the named sector or road, never the position of a tree (facts.md)
export const STOPS8: {tree: string; at: LonLat; side: 1 | -1}[] = [
  {tree: 'Amaltas', at: [76.77659, 30.74694], side: -1}, {tree: 'Pink Cassia', at: [76.79841, 30.72297], side: -1}, {tree: 'Arjun', at: [76.79750, 30.71800], side: -1}, {tree: 'Bargad', at: [76.79051, 30.71211], side: -1},
  {tree: 'Aam', at: [76.76010, 30.72690], side: 1}, {tree: 'Chukrasia', at: [76.75990, 30.73110], side: 1}, {tree: 'Pilkhan', at: [76.77900, 30.75190], side: 1}, {tree: 'Peepal', at: [76.79430, 30.74655], side: 1},
];

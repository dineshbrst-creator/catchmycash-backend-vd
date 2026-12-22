// "Chandigarh ka flower colour code": the four Google Earth Studio shots, one .esp each.
//   VIDEO=aroundtricity/04_flower_colour_code npx tsx scripts/map_shots.ts   ->  ges/<shot>.esp + ges/KEYFRAMES.csv
// Every shot is one move and one hold: north up, straight down, no roll, Earth Studio's default lens (20° vertical).
// `h` is the height above the ground in metres; Earth Studio's altitude = h + GROUND (above sea level, fitted in C2.9).
// Once the owner has rendered a project its numbers are FROZEN: a new camera is a new file name.
import type {LonLat} from '../../../../engine/map/geo';
import type {Shot, ShotView} from '../../../../engine/map/shots';

export const GROUND = 376;                                       // m above sea level around Sectors 16–28 (D59)
const v = (at: LonLat, h: number): ShotView => ({at, h});

// 01 and 02 share the move: the start lies 287 m east and 387 m south of the end and twice as high
const S16 = v([76.77700, 30.74670], 9000), S16_START = v([76.78000, 30.74320], 18000);
const S27 = v([76.79840, 30.72272], 9000), S27_START = v([76.80140, 30.71922], 18000);
const ROAD = v([76.80120, 30.71993], 12500);                     // the middle of the 27/28 road: both sectors fit
// 16, 27 and 28 with 10 % side margins; the frame's middle sits 590 m north of theirs, so the upper middle stays free
const CITY = v([76.79083, 30.73721], 26000);

export const SHOTS: Shot[] = [
  {name: '01_Sector16', frames: 120, hold: 12, edit: [5, 9], from: S16_START, to: S16},
  {name: '02_Sector27', frames: 120, hold: 12, edit: [13, 17], from: S27_START, to: S27},
  {name: '03_DividingRoad', frames: 150, hold: 45, edit: [30, 35], from: S27, to: ROAD},
  {name: '04_Chandigarh', frames: 180, hold: 30, edit: [39, 45], from: ROAD, to: CITY},
];

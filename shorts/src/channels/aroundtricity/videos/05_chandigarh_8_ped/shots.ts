// "Chandigarh ke 8 ped": the Google Earth Studio shots, one .esp each.
//   VIDEO=aroundtricity/05_chandigarh_8_ped npx tsx scripts/map_shots.ts   ->  ges/<shot>.esp + ges/KEYFRAMES.csv
// Every shot is one move and one hold: north up, straight down, no roll, Earth Studio's default lens (20° vertical).
// 01-04 already exist and are rendered (../04_flower_colour_code/ges, frozen); only the shots below are new.
// ges/superseded/ keeps the first 09 and 04_8stops (one park only); they are not used.
import type {LonLat} from '../../../../engine/map/geo';
import type {Shot, ShotView} from '../../../../engine/map/shots';
import * as P from './places';

export const GROUND = 376;                                       // m above sea level (D59; the sectors lie within about 25 m of it)
const W = 2 * Math.tan(Math.PI / 18) * 1080 / 1920;              // frame width in metres per metre of height
// a view `w` metres wide with `at` a little above the middle of the frame (`up` = share of the frame's height), so that
// captions and the Google Earth logo sit below the subject
const look = (at: LonLat, w: number, up = 0.07): ShotView => ({at: [at[0], at[1] - (up * w * 1920 / 1080) / 110860], h: w / W});
const mid = (a: LonLat, b: LonLat): LonLat => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];

const S29 = look([76.79330, 30.71110], 1800), MARKET29 = look([76.79095, 30.71195], 800);
const S35 = look([76.75700, 30.72420], 1500), BOTH35 = look([76.75925, 30.72635], 760);
const WIDE35 = look([76.75990, 30.72615], 1900), JAN = look(mid(P.J_MID, P.J_NE), 940);
const WIDE15 = look(P.U_MID, 2000), UDYAN = look([76.77560, 30.74978], 940);
// Sector 9 has two parks that fit "behind Carmel Convent" (9-B side) and "in 9-C": both stay in frame (facts.md)
const S9 = look([76.79420, 30.74700], 2000), PARKS9 = look([76.79468, 30.74640], 1180);
// optional: closer openings for the two markets (the same move twice) and a city view with all eight stops in it
const CLOSE16 = look([76.77590, 30.74690], 900), CLOSE16_START = look([76.77810, 30.74290], 1800);
const CLOSE27 = look([76.79890, 30.72330], 900, 0), CLOSE27_START = look([76.80110, 30.71930], 1800, 0);
const CITY8 = look([76.78180, 30.73050], 6000, 0.055);

export const SHOTS: Shot[] = [
  {name: '05_Bargad_29D', frames: 120, hold: 12, edit: [25.8, 28.85], from: S29, to: MARKET29},
  {name: '06_Aam_35A', frames: 120, hold: 12, edit: [35.8, 39.3], from: S35, to: BOTH35},
  {name: '07_JanMarg', frames: 120, hold: 12, edit: [47.35, 50.25], from: WIDE35, to: JAN},
  {name: '08_UdyanPath', frames: 120, hold: 12, edit: [57.3, 60.3], from: WIDE15, to: UDYAN},
  {name: '09_Peepal_9C_v2', frames: 150, hold: 12, edit: [66.8, 70.85], from: S9, to: PARKS9},
  {name: '01_Sector16_close', frames: 120, hold: 12, edit: [5, 7.35], from: CLOSE16_START, to: CLOSE16},
  {name: '02_Sector27_close', frames: 120, hold: 12, edit: [10.3, 12.5], from: CLOSE27_START, to: CLOSE27},
  {name: '04_Chandigarh_8stops_v2', frames: 180, hold: 30, edit: [79.4, 82.2], from: PARKS9, to: CITY8},
];
// Camera_plan.csv: which part of each render the editor uses (frames; out is exclusive)
export const PLAN = [
  {name: '01_Sector16', editIn: 150, editOut: 220, use: 70, srcIn: 50, srcOut: 120}, {name: '02_Sector27', editIn: 309, editOut: 375, use: 66, srcIn: 54, srcOut: 120},
  {name: '03_DividingRoad', editIn: 633, editOut: 753, use: 120, srcIn: 30, srcOut: 150}, {name: '05_Bargad_29D', editIn: 774, editOut: 866, use: 92, srcIn: 28, srcOut: 120},
  {name: '06_Aam_35A', editIn: 1074, editOut: 1179, use: 105, srcIn: 15, srcOut: 120}, {name: '07_JanMarg', editIn: 1420, editOut: 1508, use: 88, srcIn: 32, srcOut: 120},
  {name: '08_UdyanPath', editIn: 1719, editOut: 1809, use: 90, srcIn: 30, srcOut: 120}, {name: '09_Peepal_9C', editIn: 2004, editOut: 2126, use: 122, srcIn: 28, srcOut: 150},
  {name: '04_Chandigarh', editIn: 2382, editOut: 2466, use: 84, srcIn: 96, srcOut: 180},
];
// what must be on the last view, clear of the caption band and the logo: [name, place, optional box x0, y0, x1, y1]
type Land = [string, LonLat, [number, number, number, number]?];
const SAFE: [number, number, number, number] = [60, 220, 1020, 1420];
export const LANDS: Record<string, Land[]> = {
  '05_Bargad_29D': [['29-D market', P.MARKET_29D, SAFE], ['public parking', P.PARKING_29D, SAFE], ['temples, 29-A side', P.TEMPLES_29A, SAFE], ['school', P.SCHOOL_29, SAFE], ['street meets Chandi Path', P.X_29_CHANDI, SAFE]],
  '06_Aam_35A': [['35-D market', P.MARKET_35D, SAFE], ['small park, 35-A side', P.PARK_35A, SAFE], ['Topiary Garden, near end', mid(P.TOPIARY[0], P.TOPIARY[1]), SAFE], ['street, north end', P.STREET_35[1], SAFE], ['street, south end', P.STREET_35[3], SAFE]],
  '07_JanMarg': [['Jan Marg x Sector 35 market road', P.J_MID, SAFE], ['Jan Marg x Dakshin Marg roundabout', P.J_NE, SAFE], ['middle of the stretch', mid(P.J_MID, P.J_NE), SAFE]],
  '08_UdyanPath': [['Udyan Path x central street', P.U_MID, SAFE], ['Udyan Path, 370 m further north-east', [76.77747, 30.75096], SAFE]],
  '09_Peepal_9C_v2': [['Carmel Convent School', P.CARMEL, SAFE], ['park behind the school, near end', P.PARK_9_NEAR, SAFE], ['park behind the school, middle', P.PARK_9_MID, SAFE], ['park behind the school, far end', P.PARK_9[5], SAFE], ['park on the 9-C side, near end', P.PARK_9C_NEAR, SAFE], ['park on the 9-C side, middle', P.PARK_9C_MID, SAFE], ['park on the 9-C side, far end', P.PARK_9C[1], SAFE]],
  '01_Sector16_close': [['shop no. 40, 16-D', P.SHOP_16D, SAFE], ['central street, north end', P.STREET_16_LIKELY[0], SAFE], ['central street, middle', P.STREET_16_LIKELY[6], SAFE]],
  '02_Sector27_close': [['market street, middle', P.STREET_27[8], SAFE], ['market street x Chandi Path', P.X_MID, SAFE]],
  '04_Chandigarh_8stops_v2': [['1 Sector 16', [76.77659, 30.74694], SAFE], ['2 Sector 27', [76.79841, 30.72297], SAFE], ['3 27/28 road', P.X_MID, SAFE], ['4 Sector 29D', P.PARKING_29D, SAFE], ['5 Sector 35A', P.PARK_35A, SAFE], ['6 Jan Marg 35/36', mid(P.J_MID, P.J_NE), SAFE], ['7 Udyan Path 15/16', P.U_MID, SAFE], ['8 Sector 9 parks', mid(P.PARK_9C_NEAR, P.PARK_9_NEAR), SAFE]],
};
export const KEEP_OUT: Record<string, [string, LonLat][]> = {};

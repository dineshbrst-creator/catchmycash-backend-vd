// "Dhanas Lake": the three Google Earth Studio shots, one .esp each (378 pictures).
//   VIDEO=aroundtricity/11_dhanas_lake npx tsx scripts/map_shots.ts   ->  ges/<shot>.esp + ges/KEYFRAMES.csv
// Straight down, no roll, one lens (Earth Studio's default, 20° vertical). The kit's own three files open 500 m higher than its sheet says and look at a point 203 m beside the plant (ges/README.md), so these replace them.
import type {Cam, LonLat} from '../../../../engine/map/geo';
import {shotCam, type Shot, type ShotView} from '../../../../engine/map/shots';
import {RAFT, SECTOR9_MID, from, metres} from './places';
export const W = 2 * Math.tan(Math.PI / 18) * 1080 / 1920;       // frame width in metres per metre of height
export const GROUND = 368;                                       // the lake's surface, metres above sea level in Earth Studio (terrain data 344 m + 24 m, the offset fitted on the owner's earlier renders)
export const HEAD = 304;                                         // 03: the way from the plant to Sector 9 runs down the phone
// Earth Studio's latitude scale ends at 89.9999, the engine's at 90: without this every picture would look 3.8 m too far south (measured on four earlier renders), 22 px in the close-up of 02
const es = (p: LonLat): LonLat => [p[0], (p[1] + 89.9999) * 180 / 179.9998 - 90];
const view = (at: LonLat, width: number): ShotView => ({at: es(at), h: Math.round(width / W)});
const S9 = metres(SECTOR9_MID), T = .70, MID = from(S9[0] * T, S9[1] * T);
export const SHOTS: Shot[] = [
  // picture 0 = the last view of the 3D opening (320 m wide, north up) and just as fast; also played backwards as the dive to the lake
  {name: '01_Raft_to_Space', frames: 66, hold: 24, edit: [3.8, 5.43], from: view(RAFT, 320), to: view(RAFT, 3600), ramp: [.12, .55, .8]},
  {name: '02_Panel_Site_v2', frames: 72, hold: 12, lead: 2, edit: [31.3, 32.8], from: view(RAFT, 330), to: view(RAFT, 190)},
  // still on the plant, then out until the plant (top) and Sector 9 (bottom) stand in one picture
  {name: '03_Four_Km', frames: 240, hold: 112, lead: 62, edit: [23.8, 31.3], from: view(RAFT, 620), to: view(MID, 5600), ramp: [.3, .45], focus: es(RAFT), head: HEAD},
];
export const NOTE: Record<string, [number, string][]> = {
  '01_Raft_to_Space': [[0, 'the plant fills a quarter of the picture; already moving'], [42, 'the move ends, still from here'], [65, 'last picture, same view']],
  '02_Panel_Site_v2': [[0, 'hold'], [2, 'the move starts'], [60, 'the move ends, still from here: the panel rows are easy to see'], [71, 'last picture, same view']],
  '03_Four_Km': [[0, 'hold on the plant'], [62, 'the move starts'], [128, 'the move ends, still from here: the plant at the top, Sector 9 at the bottom'], [239, 'last picture, same view']],
};
export const SHEET = () => {
  const out = ['project,frame,time_s,latitude_N,longitude_E,frame_width_m,altitude_above_sea_level_m,height_above_ground_m,ground_m,heading_deg,tilt_deg,roll_deg,lens_vertical_deg,note'];
  for (const s of SHOTS) { const cam = shotCam(s, GROUND); for (const [f, note] of NOTE[s.name]) { const c: Cam = cam(f); out.push([s.name, f, (f / 30).toFixed(3), ((c.lat + 90) * 179.9998 / 180 - 89.9999).toFixed(6), c.lon.toFixed(6), ((c.alt - GROUND) * W).toFixed(0), c.alt.toFixed(0), (c.alt - GROUND).toFixed(0), GROUND, c.head, 0, 0, 20, `"${note}"`].join(',')); } }
  return out.join('\n') + '\n';
};

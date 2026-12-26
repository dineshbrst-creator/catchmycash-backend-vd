// "Chandigarh ke gardens ka 8 km connection": the four Google Earth Studio shots, one .esp each (480 frames).
//   VIDEO=aroundtricity/08_leisure_valley npx tsx scripts/map_shots.ts   ->  ges/<shot>.esp + ges/KEYFRAMES.csv
// Straight down, no roll, one lens (Earth Studio's default, 20° vertical) and one heading: 55°, so north-east is up and the valley runs
// along the phone. The kit's heights are for a 35° horizontal lens and it says to match the footprint, so its WIDTHS are used (D85).
import type {Cam, LonLat} from '../../../../engine/map/geo';
import {shotCam, type Shot, type ShotView} from '../../../../engine/map/shots';
import {FRAGRANCE, ROSE, SHANTI, VALLEY} from './places';

export const W = 2 * Math.tan(Math.PI / 18) * 1080 / 1920;       // frame width in metres per metre of height
export const W35 = 2 * Math.tan(17.5 * Math.PI / 180);           // the same for a 35° horizontal lens (for the hand sheet)
export const HEAD = 55;
export const GROUND = 370;                                       // m above sea level in Earth Studio (terrain data + 24 m, the offset fitted on the owner's renders at Matka Chowk and the Capitol)
const view = (at: LonLat, width: number): ShotView => ({at, h: Math.round(width / W)});
const RISE: [number, number, number] = [0.2, 0.4, 0.35];         // the three gardens: one and the same movement, already moving in the first frame

export const SHOTS: Shot[] = [
  {name: '01_Rose', frames: 90, hold: 12, edit: [8, 11], from: view(ROSE, 560), to: view(ROSE, 1290), ramp: RISE, ground: 371, head: HEAD},
  {name: '02_Shanti', frames: 90, hold: 12, edit: [11, 14], from: view(SHANTI, 435), to: view(SHANTI, 1110), ramp: RISE, ground: 370, head: HEAD},
  {name: '03_Fragrance', frames: 90, hold: 12, edit: [14, 17], from: view(FRAGRANCE, 490), to: view(FRAGRANCE, 1270), ramp: RISE, ground: 356, head: HEAD},
  // starts from rest on the last view of 03 (same ground height, so the camera is the same to the last digit); still from frame 89
  {name: '04_Valley', frames: 210, hold: 121, edit: [17, 24], from: view(FRAGRANCE, 1270), to: view(VALLEY, 8850), ramp: [0.22, 0.46], ground: 356, head: HEAD},
];
// the kit's sheet (Camera_Keys.csv): frame -> width; and its aim points. The path must pass through every width.
export const KIT: Record<string, [number, number][]> = {
  '01_Rose': [[0, 560], [40, 925], [78, 1290], [89, 1290]], '02_Shanti': [[0, 435], [40, 772], [78, 1110], [89, 1110]],
  '03_Fragrance': [[0, 490], [40, 880], [78, 1270], [89, 1270]], '04_Valley': [[0, 1270], [42, 3690], [89, 8850], [209, 8850]],
};
export const KIT_MID04: LonLat = [76.7613, 30.7373];             // the kit's rough middle point of 04

// KEYFRAMES.csv: the kit's sheet with the final numbers (latitude first, as in the kit)
const NOTE: Record<string, string[]> = {
  '01_Rose': ['already moving in the first frame', 'on the way up', 'the move ends, still from here: the whole Rose Garden, Jan Marg to its right', 'last frame, same view'],
  '02_Shanti': ['already moving in the first frame', 'on the way up', 'the move ends, still from here: Shanti Kunj between the Rose Garden (above) and the Sector 16 stadium (below)', 'last frame, same view'],
  '03_Fragrance': ['already moving in the first frame', 'on the way up', 'the move ends, still from here', 'last frame; frame 0 of 04 is exactly this view'],
  '04_Valley': ['exactly the last view of 03; starts from rest', 'on the way up', 'the move ends, locked from here: Sector 1 at the top, Sector 53 at the bottom', 'last frame, same view'],
};
export const rowsOf = (s: Shot): [number, string, string][] => KIT[s.name].map(([f], i) => [f, [s.name === '04_Valley' ? 'ease out' : 'quick start', 'keep moving', 'ease in', 'hold (flat)'][i], NOTE[s.name][i]]);
export const SHEET = () => {
  const out = ['project,frame,time_s,latitude_N,longitude_E,frame_width_m,altitude_above_sea_level_m,height_above_ground_m,ground_m,heading_deg,tilt_deg,roll_deg,lens_vertical_deg,ease,note'];
  for (const s of SHOTS) { const g = s.ground ?? GROUND, cam = shotCam(s, GROUND); for (const [f, ease, note] of rowsOf(s)) { const c: Cam = cam(f); out.push([s.name, f, (f / 30).toFixed(3), c.lat.toFixed(6), c.lon.toFixed(6), ((c.alt - g) * W).toFixed(0), c.alt.toFixed(0), (c.alt - g).toFixed(0), g, c.head, 0, 0, 20, ease, `"${note}"`].join(',')); } }
  return out.join('\n') + '\n';
};

// "Chandigarh aisa hota?": the two Google Earth Studio shots, one .esp each (240 frames).
//   VIDEO=aroundtricity/07_chandigarh_aisa_hota npx tsx scripts/map_shots.ts   ->  ges/<shot>.esp + ges/KEYFRAMES.csv
// North up, straight down, no roll, one lens everywhere: Earth Studio's default, 20° vertical (11.33° horizontal).
// The kit's heights are for a 35° horizontal lens and it says "match the ground footprint", so its WIDTHS are used (D85).
import type {Cam, LonLat} from '../../../../engine/map/geo';
import {shotCam, type Shot, type ShotView} from '../../../../engine/map/shots';
import {GRID, MATKA} from './places';

export const W = 2 * Math.tan(Math.PI / 18) * 1080 / 1920;       // frame width in metres per metre of height
export const W35 = 2 * Math.tan(17.5 * Math.PI / 180);           // the same for a 35° horizontal lens (for the hand sheet)
export const GROUND = 376;                                       // m above sea level (D59: Chandigarh, fitted on the owner's renders)
const view = (at: LonLat, width: number): ShotView => ({at, h: Math.round(width / W)});

export const SHOTS: Shot[] = [
  // moving from the first frame, still for the last 11
  {name: '01_Straight', frames: 90, hold: 11, edit: [0, 3], from: view(MATKA, 1700), to: view(MATKA, 1000), ramp: [0.58, 0.25, 0.35]},
  // up and a little south-west, so the whole grid comes in; still for the last 16
  {name: '02_Grid', frames: 150, hold: 16, edit: [39.4, 44.4], from: view(MATKA, 1650), to: view(GRID, 5450), ramp: [0.47, 0.38, 0.25]},
];
// the kit's in-between keys: frame, width; the path must pass through them
export const KIT_MID: Record<string, [number, number]> = {'01_Straight': [40, 1330], '02_Grid': [75, 3400]};
export const KIT_ENDS: Record<string, [number, number]> = {'01_Straight': [1700, 1000], '02_Grid': [1650, 5450]};

// KEYFRAMES.csv: the kit's sheet with the final numbers (latitude first, as in the kit)
const NOTE: Record<string, string[]> = {
  '01_Straight': ['moving from the first frame; also the last 12 frames of the reel', 'on the way', 'the move ends, still from here: Matka Chowk in the middle, both avenues as an X', 'last frame, same view'],
  '02_Grid': ['the same chowk, a little closer than the first frame of 01', 'on the way, several sectors in the picture', 'the move ends, still from here: the whole grid', 'last frame, same view'],
};
export const rowsOf = (s: Shot): [number, string, string][] => [[0, 'quick start', NOTE[s.name][0]], [KIT_MID[s.name][0], 'keep moving', NOTE[s.name][1]], [s.frames - s.hold, 'ease in', NOTE[s.name][2]], [s.frames - 1, 'hold (flat)', NOTE[s.name][3]]];
export const SHEET = () => {
  const out = ['project,frame,time_s,latitude_N,longitude_E,frame_width_m,altitude_above_sea_level_m,height_above_ground_m,ground_m,heading_deg,tilt_deg,roll_deg,lens_vertical_deg,ease,note'];
  for (const s of SHOTS) { const cam = shotCam(s, GROUND); for (const [f, ease, note] of rowsOf(s)) { const c: Cam = cam(f); out.push([s.name, f, (f / 30).toFixed(3), c.lat.toFixed(6), c.lon.toFixed(6), ((c.alt - GROUND) * W).toFixed(0), c.alt.toFixed(0), (c.alt - GROUND).toFixed(0), GROUND, 0, 0, 0, 20, ease, `"${note}"`].join(',')); } }
  return out.join('\n') + '\n';
};

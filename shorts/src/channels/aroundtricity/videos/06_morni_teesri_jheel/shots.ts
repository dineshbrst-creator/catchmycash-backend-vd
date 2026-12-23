// "Morni Hills ki teesri jheel": the Google Earth Studio shots, one .esp each (630 frames).
//   VIDEO=aroundtricity/06_morni_teesri_jheel npx tsx scripts/map_shots.ts   ->  ges/<shot>.esp + ges/KEYFRAMES.csv
// North up, straight down, no roll, one lens everywhere: Earth Studio's default, 20° vertical (11.33° horizontal).
// The kit's sheet was drawn for a 35° horizontal lens and says "match coverage first", so its WIDTHS are used, not its heights.
import type {Cam, LonLat} from '../../../../engine/map/geo';
import {shotCam, type Shot, type ShotView} from '../../../../engine/map/shots';
import {SHERLA_IUAC} from './places';

export const W = 2 * Math.tan(Math.PI / 18) * 1080 / 1920;       // frame width in metres per metre of height
export const W35 = 2 * Math.tan(17.5 * Math.PI / 180);           // the same for a 35° horizontal lens (for the hand sheet)
// ground heights in Earth Studio, metres above sea level: Tikkar fitted on the 2026 render (C3.1), Sherla fitted on the same
// render with the mapped road, the middle of the wide view from public height data (facts.md)
export const GROUND = 660, TIKKAR = 660, SHERLA_G = 1085, MIDDLE = 850;

// The poses. Altitudes are whole metres above sea level, so every match cut is equal to the last digit.
export type Pose = {at: LonLat; alt: number; ground: number};
export const A: Pose = {at: [77.099408, 30.662983], alt: 34122, ground: MIDDLE};     // the kit's wide view: 6.6 km across
export const B: Pose = {at: [77.07871, 30.65775], alt: 6709, ground: TIKKAR};        // the Tikkar pair: 1.2 km across. Moved 360 m south of the kit's point (facts.md)
export const C: Pose = {at: SHERLA_IUAC, alt: 2597, ground: SHERLA_G};               // Sherla: 300 m across
export const C500: Pose = {at: SHERLA_IUAC, alt: 3606, ground: SHERLA_G};            // the spare, if 300 m looks soft: 500 m across
const v = (p: Pose, ground: number): ShotView => ({at: p.at, h: p.alt - ground});

export const SHOTS: Shot[] = [
  // moving from the first frame, still for the last 18
  {name: '01_Tikkar_push', frames: 180, hold: 18, edit: [0, 6], ground: TIKKAR, from: v(A, TIKKAR), to: v(B, TIKKAR), ramp: [0.1, 0.37, 0.25]},
  // still until f35, then up and east; still for the last 18
  {name: '02_Find_the_third', frames: 150, hold: 18, edit: [10, 15], ground: TIKKAR, from: v(B, TIKKAR), to: v(A, TIKKAR), lead: 35, ramp: [0.24, 0.42]},
  // the pond glides to the middle while the camera comes down on it; still from f104
  {name: '03_Sherla_reveal', frames: 150, hold: 46, edit: [15, 20], ground: SHERLA_G, from: v(A, SHERLA_G), to: v(C, SHERLA_G), focus: SHERLA_IUAC, ramp: [0.2, 0.25]},
  // back to the first view of 01; still for the last 30
  {name: '04_Three_lakes', frames: 150, hold: 30, edit: [51, 56], ground: SHERLA_G, from: v(C, SHERLA_G), to: v(A, SHERLA_G), focus: SHERLA_IUAC, ramp: [0.15, 0.66]},
  // spares: use these two INSTEAD of 03 and 04 if the 300 m view looks soft
  {name: '03_Sherla_reveal_500m', frames: 150, hold: 46, edit: [15, 20], ground: SHERLA_G, from: v(A, SHERLA_G), to: v(C500, SHERLA_G), focus: SHERLA_IUAC, ramp: [0.16, 0.46]},
  {name: '04_Three_lakes_500m', frames: 150, hold: 30, edit: [51, 56], ground: SHERLA_G, from: v(C500, SHERLA_G), to: v(A, SHERLA_G), focus: SHERLA_IUAC, ramp: [0.12, 0.4]},
];
export const MAIN = SHOTS.slice(0, 4), SPARE = SHOTS.slice(4);

// the kit's in-between keys: frame, width; the path must pass through them
export const KIT_MID: Record<string, [number, number]> = {'01_Tikkar_push': [78, 2500], '02_Find_the_third': [90, 3750], '03_Sherla_reveal': [47, 1620], '04_Three_lakes': [48, 1620], '03_Sherla_reveal_500m': [47, 1620], '04_Three_lakes_500m': [48, 1620]};

// KEYFRAMES.csv: the kit's sheet with the final numbers (latitude first, as in the kit)
export const rowsOf = (s: Shot) => {
  const last = s.frames - 1, end = s.frames - s.hold, mid = KIT_MID[s.name][0], push = s.to.h < s.from.h, close = s.name.includes('Sherla') || s.name.includes('Three');
  const p0 = push ? 'A' : close ? (s.name.endsWith('500m') ? 'C500' : 'C') : 'B', p1 = push ? (close ? (s.name.endsWith('500m') ? 'C500' : 'C') : 'B') : 'A';
  const note = {'01_Tikkar_push': 'moving from the first frame', '02_Find_the_third': 'copy of the last view of 01, still until frame 35', '03_Sherla_reveal': 'copy of the last view of 02', '04_Three_lakes': 'copy of the last view of 03', '03_Sherla_reveal_500m': 'copy of the last view of 02', '04_Three_lakes_500m': 'copy of the last view of 03_500m'}[s.name]!;
  const R: [number, string, string, string][] = [[0, p0, s.lead ? 'hold (flat)' : s.ramp?.[2] ? 'quick start' : 'ease out', note]];
  if (s.lead) R.push([s.lead, p0, 'ease out', 'same view, the move starts here']);
  R.push([mid, '', 'keep moving', 'on the way']); R.push([end, p1, 'ease in', 'the move ends, still from here']); R.push([last, p1, 'hold (flat)', 'last frame, same view']);
  return R;
};
export const SHEET = () => {
  const out = ['project,frame,time_s,latitude_N,longitude_E,frame_width_m,altitude_above_sea_level_m,height_above_the_place_m,ground_at_the_place_m,heading_deg,tilt_deg,roll_deg,lens_vertical_deg,pose,ease,note'];
  for (const s of SHOTS) { const cam = shotCam(s, GROUND); for (const [f, pose, ease, note] of rowsOf(s)) { const c: Cam = cam(f), g = pose === 'A' ? MIDDLE : s.ground!; out.push([s.name, f, (f / 30).toFixed(3), c.lat.toFixed(6), c.lon.toFixed(6), ((c.alt - g) * W).toFixed(0), c.alt.toFixed(0), (c.alt - g).toFixed(0), g, 0, 0, 0, 20, pose, ease, `"${note}"`].join(',')); } }
  return out.join('\n') + '\n';
};

// MAP ENGINE: short separate Earth Studio shots (one .esp each) for a video that is cut together in an editor.
// A shot is one straight-down, north-up move followed by a still hold. See scripts/map_shots.ts.
// Optional (C3.20, example aroundtricity/06): `lead` (a still start), `ramp` (how the move speeds up and slows down),
// `focus` (a ground point that glides evenly across the screen) and `ground` (this shot's own ground height, for hills).
// Optional (C3.28, example aroundtricity/08): `head` turns the whole shot (degrees clockwise from north that point up on the
// phone). A shot without them is built exactly as before.
import type {Cam, LonLat} from './geo';

export type ShotView = {at: LonLat; h: number};                  // the ground point in the middle, metres above the ground
export type Shot = {name: string; frames: number; hold: number; edit: [number, number]; from: ShotView; to: ShotView;
  lead?: number;                                                 // frames that stay on the first view before the move starts
  ramp?: [number, number, number?];                              // share of the move spent speeding up / slowing down, and the speed at its first frame (0-1)
  focus?: LonLat;                                                // default: a zoom about one fixed screen point
  ground?: number;                                               // metres above sea level where this shot zooms (default: the video's GROUND)
  head?: number};                                                // heading of the whole shot, 0-360 (default 0: north up)

// A pull or push at a constant look: smootherstep (starts and stops with no jerk) on the log of the height. The ground
// point moves in step with the height, so the picture zooms about one fixed screen point instead of sliding.
export const shotEase = (u: number) => { const x = Math.min(1, Math.max(0, u)); return x * x * x * (x * (x * 6 - 15) + 10); };
// Progress 0-1 of a move with a speed ramp: up over the first `a` of the time (from `v0` of full speed), steady, down over
// the last `b`. The ramps are smoothsteps, so the speed itself has no corners.
export const rampEase = (a: number, b: number, v0 = 0) => (x: number): number => {
  const F = (t: number) => t * t * t - (t * t * t * t) / 2, up = a * (v0 + (1 - v0) / 2), all = up + (1 - a - b) + b / 2;
  if (x <= 0) return 0; if (x >= 1) return 1;
  return (x < a ? v0 * x + (1 - v0) * a * F(x / a) : x <= 1 - b ? up + (x - a) : all - b * F((1 - x) / b)) / all;
};
const rampCam = (s: Shot, ground: number) => (frame: number): Cam => {
  const lead = s.lead ?? 0, move = s.frames - s.hold, view = (v: ShotView): Cam => ({lat: v.at[1], lon: v.at[0], alt: v.h + ground, head: s.head ?? 0, tilt: 0});
  if (frame <= lead) return view(s.from); if (frame >= move) return view(s.to);
  const x = (frame - lead) / (move - lead), u = s.ramp ? rampEase(...s.ramp)(x) : shotEase(x), h0 = s.from.h, h1 = s.to.h, h = h0 * Math.pow(h1 / h0, u);
  const w = Math.abs(h1 - h0) < 1 ? u : (h - h0) / (h1 - h0), f = s.focus;
  // with a focus: its place on the screen (offset / height) moves in step with the zoom's progress
  const at = (i: 0 | 1) => (f ? f[i] + ((s.from.at[i] - f[i]) / h0 * (1 - u) + (s.to.at[i] - f[i]) / h1 * u) * h : s.from.at[i] + (s.to.at[i] - s.from.at[i]) * w);
  return {lat: at(1), lon: at(0), alt: h + ground, head: s.head ?? 0, tilt: 0};
};
export const shotCam = (s: Shot, video: number) => (s.lead || s.ramp || s.focus ? rampCam(s, s.ground ?? video) : plainCam(s, s.ground ?? video));
const plainCam = (s: Shot, ground: number) => (frame: number): Cam => {
  const move = s.frames - s.hold, u = shotEase(frame / move), h = s.from.h * Math.pow(s.to.h / s.from.h, u);
  const w = Math.abs(s.to.h - s.from.h) < 1 ? u : (h - s.from.h) / (s.to.h - s.from.h);
  if (frame >= move) return {lat: s.to.at[1], lon: s.to.at[0], alt: s.to.h + ground, head: s.head ?? 0, tilt: 0};
  return {lat: s.from.at[1] + (s.to.at[1] - s.from.at[1]) * w, lon: s.from.at[0] + (s.to.at[0] - s.from.at[0]) * w, alt: h + ground, head: s.head ?? 0, tilt: 0};
};

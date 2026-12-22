// MAP ENGINE: short separate Earth Studio shots (one .esp each) for a video that is cut together in an editor.
// A shot is one straight-down, north-up move followed by a still hold. See scripts/map_shots.ts.
import type {Cam, LonLat} from './geo';

export type ShotView = {at: LonLat; h: number};                  // the ground point in the middle, metres above the ground
export type Shot = {name: string; frames: number; hold: number; edit: [number, number]; from: ShotView; to: ShotView};

// A pull or push at a constant look: smootherstep (starts and stops with no jerk) on the log of the height. The ground
// point moves in step with the height, so the picture zooms about one fixed screen point instead of sliding.
export const shotEase = (u: number) => { const x = Math.min(1, Math.max(0, u)); return x * x * x * (x * (x * 6 - 15) + 10); };
export const shotCam = (s: Shot, ground: number) => (frame: number): Cam => {
  const move = s.frames - s.hold, u = shotEase(frame / move), h = s.from.h * Math.pow(s.to.h / s.from.h, u);
  const w = Math.abs(s.to.h - s.from.h) < 1 ? u : (h - s.from.h) / (s.to.h - s.from.h);
  if (frame >= move) return {lat: s.to.at[1], lon: s.to.at[0], alt: s.to.h + ground, head: 0, tilt: 0};
  return {lat: s.from.at[1] + (s.to.at[1] - s.from.at[1]) * w, lon: s.from.at[0] + (s.to.at[0] - s.from.at[0]) * w, alt: h + ground, head: 0, tilt: 0};
};

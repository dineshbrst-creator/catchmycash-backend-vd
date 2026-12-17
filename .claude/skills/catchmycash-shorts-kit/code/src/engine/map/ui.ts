// MAP ENGINE: small helpers shared by the classic look (MapVideo.tsx) and the clean look (clean.tsx), C2.10.
import {spring} from 'remotion';

export const W = 1080, H = 1920, FPS = 30;
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (x: number) => { const u = clamp(x); return u * u * (3 - 2 * u); };
// presence of an item: 0 → 1 over `fin` s after `from`, 1 → 0 over `fout` s before `to`
export const life = (it: {from: number; to: number}, t: number, fin = 0.35, fout = 0.25) => clamp((t - it.from) / fin) * clamp((it.to - t) / fout);
export const pop = (f: number, at: number, fps: number) => spring({frame: f - Math.round(at * fps), fps, config: {damping: 11, stiffness: 170, mass: 0.7}});
// a heartbeat (lub-dub) at `rate` beats per second: 0 at rest, 1 at the first beat's peak
export const beat = (t: number, rate: number) => { const ph = ((t * rate) % 1 + 1) % 1; return Math.exp(-(((ph - 0.08) / 0.06) ** 2)) + 0.6 * Math.exp(-(((ph - 0.28) / 0.06) ** 2)); };
export type XY = {x: number; y: number};
export const pathOf = (pts: XY[], close: boolean) => pts.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(' ') + (close ? ' Z' : '');
export const lengthOf = (pts: XY[]) => pts.slice(1).reduce((s, p, i) => s + Math.hypot(p.x - pts[i].x, p.y - pts[i].y), 0);
export const along = (pts: XY[], u: number) => {   // point at fraction u of a polyline
  const L = lengthOf(pts) * clamp(u); let acc = 0;
  for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
    if (acc + d >= L) { const k = (L - acc) / Math.max(d, 1e-6); return {x: pts[i - 1].x + (pts[i].x - pts[i - 1].x) * k, y: pts[i - 1].y + (pts[i].y - pts[i - 1].y) * k}; } acc += d; }
  return pts[pts.length - 1];
};

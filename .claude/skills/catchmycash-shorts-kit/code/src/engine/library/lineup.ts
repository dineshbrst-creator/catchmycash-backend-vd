// LIBRARY · LINEUP: stand any part of the cast in staggered rows of 4 facing the camera (channel cast previews, group shots).
// Same spacing as the 00_cast_sheet grid (1.07 m apart, rows 1 m deep, odd rows shifted half a place so back faces show).
import type {PersonP} from '../chars/rig';
import type {Who} from '../chars/charparts';

export const ORDER: Who[] = ['owner', 'lady', 'worker', 'granny', 'dandy', 'miss', 'shopgal', 'gent', 'tyke', 'tinker', 'parson', 'cowpoke', 'officer', 'barkeep', 'fixer', 'tycoon'];

/** rows back (z 4.9) to front; the kid always goes to the front row so nobody hides behind a taller back */
export function castLineup(whos: Who[], z0 = 4.9): PersonP[] {
  const w = [...whos.filter((x) => x !== 'tyke'), ...whos.filter((x) => x === 'tyke')];
  const P: PersonP[] = [];
  for (let r = 0; r * 4 < w.length; r++) {
    const row = w.slice(r * 4, r * 4 + 4), k = row.length;
    row.forEach((who, i) => P.push({who, p: [(i - (k - 1) / 2) * 1.07 + (r % 2 ? 0.27 : -0.27), 0, z0 + r], act: 'idle', expr: 'happy', gaze: 'cam'}));
  }
  return P;
}
/** the people to frame: both ends of the back row and of the front row */
export const lineupCorners = (P: PersonP[]): Who[] => {
  const zs = P.map((p) => p.p[2]), back = P.filter((p) => p.p[2] === Math.min(...zs)), front = P.filter((p) => p.p[2] === Math.max(...zs));
  return [...new Set([back[0], back[back.length - 1], front[0], front[front.length - 1]].map((p) => p.who))] as Who[];
};

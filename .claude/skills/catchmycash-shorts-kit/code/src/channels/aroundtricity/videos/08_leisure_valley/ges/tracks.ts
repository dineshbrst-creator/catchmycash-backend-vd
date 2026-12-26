// Earth Studio's own camera of each rendered map shot, written from the owner's renders of 2026-12-26 (3D camera tracking file):
//   VIDEO=aroundtricity/08_leisure_valley npx tsx scripts/map_track.ts <export>.jsx track_01_Rose.json
// A shot without an entry follows the planned camera (shots.ts).
import type {Track} from '../../../../../engine/map/geo';
import T1 from './track_01_Rose.json';
import T2 from './track_02_Shanti.json';
import T3 from './track_03_Fragrance.json';
import T4 from './track_04_Valley.json';
const t = (x: unknown) => x as Track;
export const TRACKS: Record<string, Track | undefined> = {'01_Rose': t(T1), '02_Shanti': t(T2), '03_Fragrance': t(T3), '04_Valley': t(T4)};

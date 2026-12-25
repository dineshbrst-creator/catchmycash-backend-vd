// Earth Studio's own camera of each rendered map shot, written from the owner's renders of 2026-12-25 (3D camera tracking file):
//   VIDEO=aroundtricity/07_chandigarh_aisa_hota npx tsx scripts/map_track.ts <export>.jsx track_01_Straight.json
// A shot without an entry follows the planned camera (shots.ts); the two differ by at most 6.4 px on the 1080 x 1920 picture.
import type {Track} from '../../../../../engine/map/geo';
import T1 from './track_01_Straight.json';
import T2 from './track_02_Grid.json';
export const TRACKS: Record<string, Track | undefined> = {'01_Straight': T1 as unknown as Track, '02_Grid': T2 as unknown as Track};

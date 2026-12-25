// Earth Studio's own camera of each rendered map shot. Empty until the owner has rendered; the edit then follows the planned camera (shots.ts).
// After the render: VIDEO=aroundtricity/07_chandigarh_aisa_hota npx tsx scripts/map_track.ts <export>.jsx track_01_Straight.json, then import the file here.
import type {Track} from '../../../../../engine/map/geo';
export const TRACKS: Record<string, Track | undefined> = {};

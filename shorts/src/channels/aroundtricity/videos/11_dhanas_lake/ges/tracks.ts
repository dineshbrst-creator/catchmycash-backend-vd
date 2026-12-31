// The camera of each map shot, one row per picture. plan_*.json = computed from our own .esp files (for the drafts, before the owner's renders exist).
// When the renders are here, Earth Studio's own tracking file takes their place:  VIDEO=aroundtricity/11_dhanas_lake npx tsx scripts/map_track.ts <export>.jsx track_01_Raft_to_Space.json
import type {Track} from '../../../../../engine/map/geo';
import P1 from './plan_01_Raft_to_Space.json';
import P2 from './plan_02_Panel_Site_v2.json';
import P3 from './plan_03_Four_Km.json';
const t = (x: unknown) => x as Track;
export const TRACKS: Record<string, Track> = {'01_Raft_to_Space': t(P1), '02_Panel_Site_v2': t(P2), '03_Four_Km': t(P3)};

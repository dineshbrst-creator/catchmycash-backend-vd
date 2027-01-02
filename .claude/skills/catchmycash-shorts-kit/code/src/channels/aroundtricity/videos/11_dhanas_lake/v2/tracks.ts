// The camera of the two flights, one row per picture. Until the owner's renders are here: our own plan (lon, lat, height, heading, tilt), which is what the .esp files hold.
// With the renders, Earth Studio's own tracking file takes its place:  VIDEO=aroundtricity/11_dhanas_lake npx tsx scripts/map_track.ts <export>.jsx v2/track_01_Lake_Dive.json
import {projector, trackPose, type Cam, type Pose, type Track} from '../../../../../engine/map/geo';
import P1 from './ges/plan_01_Lake_Dive.json';
import P2 from './ges/plan_02_Lake_to_Sector9.json';
export const TRACKS: Record<string, number[][] | Track> = {'01_Lake_Dive': P1 as number[][], '02_Lake_to_Sector9': P2 as number[][]};
const pose = (n: string, i: number): Cam | Pose => { const t = TRACKS[n]; if (!Array.isArray(t)) return trackPose(t, i); const [lon, lat, alt, head, tilt] = t[i]; return {lon, lat, alt, head, tilt}; };
export const lens = (n: string, i: number) => { const t = TRACKS[n]; return projector(pose(n, i), {w: 1080, h: 1920, fovV: Array.isArray(t) ? 20 : t.fovV}); };

// Earth Studio's own camera of each rendered map shot, written from the owner's renders of 2026-12-29 (3D camera tracking file):
//   VIDEO=aroundtricity/09_sukhna_190 npx tsx scripts/map_track.ts <export>.jsx track_E1_Lake_to_Forest.json
import type {Track} from '../../../../../engine/map/geo';
import T1 from './track_E1_Lake_to_Forest.json';
import T2 from './track_E2_West_Pair.json';
import T3 from './track_E3_East_Pair.json';
import T4 from './track_E4_Return.json';
const t = (x: unknown) => x as Track;
export const TRACKS: Record<string, Track> = {E1_Lake_to_Forest: t(T1), E2_West_Pair: t(T2), E3_East_Pair: t(T3), E4_Return: t(T4)};

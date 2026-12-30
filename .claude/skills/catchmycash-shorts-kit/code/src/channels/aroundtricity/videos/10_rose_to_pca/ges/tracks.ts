// Earth Studio's own camera of each rendered map shot, written from the owner's renders of 2026-12-30 (3D camera tracking file):
//   VIDEO=aroundtricity/10_rose_to_pca npx tsx scripts/map_track.ts <export>.jsx track_E02_Sectors.json
import type {Track} from '../../../../../engine/map/geo';
import T1 from './track_E01_Rose_Garden_v2.json';
import T2 from './track_E02_Sectors.json';
import T3 from './track_E03_PCA_Mohali.json';
import T4 from './track_E04_Beyond_Mohali.json';
import T5 from './track_E05_Ghaggar.json';
const t = (x: unknown) => x as Track;
export const TRACKS: Record<string, Track> = {E01_Rose_Garden_v2: t(T1), E02_Sectors: t(T2), E03_PCA_Mohali: t(T3), E04_Beyond_Mohali: t(T4), E05_Ghaggar: t(T5)};

// The real places of this reel. Longitude, latitude (WGS84). Outlines: © OpenStreetMap contributors (ODbL); sizes and dates checked on Sentinel-2 pictures (facts.md).
import type {LonLat} from '../../../../engine/map/geo';
export const RAFT: LonLat = [76.758912, 30.767463];              // the middle of the floating plant (mapped outline, way 1229451746; octagon, about 75 m across)
export const RAFT_LINE: LonLat[] = [[76.75852, 30.767585], [76.758725, 30.767761], [76.759027, 30.767787], [76.759279, 30.767629], [76.759306, 30.76735], [76.759089, 30.767159], [76.758792, 30.767136], [76.758555, 30.767298]];
export const RAFT_M = 75;
export const KIT_POINT: LonLat = [76.7570917, 30.7665278];       // where the kit's cameras look: the bank of the lower basin, 203 m from the plant
/** Sector 9 (boundary relation 7892784): the Secretariat's extra building of the credit stands in Sector 9-D. No pin: the exact building is not marked on the map. Nearest edge 3.4 km, middle 4.0 km, farthest corner 4.7 km from the plant */
export const SECTOR9: LonLat[] = [[76.790971, 30.740468], [76.80215, 30.747446], [76.796922, 30.753702], [76.785649, 30.746629]];
export const SECTOR9_MID: LonLat = [76.793922, 30.747069];
export const UPPER: LonLat[] = [[76.758315, 30.767845], [76.758476, 30.767855], [76.758814, 30.767864], [76.759312, 30.768013], [76.759725, 30.768163], [76.760227, 30.767965], [76.760077, 30.767209], [76.759602, 30.767048], [76.759127, 30.766762], [76.758822, 30.766428], [76.758718, 30.76646], [76.758055, 30.767407]];
export const LOWER: LonLat[] = [[76.755581, 30.76533], [76.75587, 30.764748], [76.758559, 30.766419], [76.757898, 30.767246], [76.756922, 30.766425]];
const K = [111320 * Math.cos(30.76 * Math.PI / 180), 110850];
export const metres = (p: LonLat): [number, number] => [(p[0] - RAFT[0]) * K[0], (p[1] - RAFT[1]) * K[1]];
export const from = (x: number, y: number): LonLat => [RAFT[0] + x / K[0], RAFT[1] + y / K[1]];

// "Chandigarh aisa hota?": places from OpenStreetMap (© OpenStreetMap contributors, ODbL), read on 2026-12-25, [lon, lat] WGS84,
// and checked by eye on the owner's own Earth Studio frames of the flower and tree reels (facts.md).
import type {LonLat} from '../../../../engine/map/geo';
export const SCOUT: LonLat = [76.78253, 30.73947];               // the kit's starting reference: the middle of Sector 17, 379 m from the nearest avenue
export const MATKA: LonLat = [76.78562, 30.74669];               // Matka Chowk (OSM way 1075484403): the north corner of Sector 17, where sectors 9, 10, 16 and 17 meet
// the axes of the two avenues, fitted to every mapped carriageway around the chowk (for the gates; drawings use the mapped line itself)
export const JAN_MARG = {az: 54.11, ends: [[76.773822, 30.739275], [76.79744, 30.754024]] as LonLat[]};       // straight within 2 m over 2.8 km; runs to the Capitol
export const MADHYA_MARG = {az: 144.21, ends: [[76.772988, 30.762147], [76.798572, 30.731524]] as LonLat[]};  // a bow of about 10 m over 2.8 km, 25 m over 4.2 km
// both avenues are sector edges: sectors 9, 10, 16 and 17 have a corner within 7 m of the chowk. Edges from the chowk to the next corner, metres:
export const EDGES = {'Jan Marg north-east (9 | 10)': 1333, 'Jan Marg south-west (16 | 17)': 1208, 'Madhya Marg south-east (9 | 17)': 852, 'Madhya Marg north-west (10 | 16)': 849};
// the next crossings, for orientation
export const JAN_UDYOG: LonLat = [76.77404, 30.73986], HIMALAYA_MADHYA: LonLat = [76.79100, 30.74049], HIMALAYA_UDYOG: LonLat = [76.77976, 30.73341];
export const GRID: LonLat = [76.78000, 30.73300];                // the middle of the wide grid view: 97.7 % of the picture lies inside Chandigarh

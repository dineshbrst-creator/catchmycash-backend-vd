// "Chandigarh ke 8 ped": places from OpenStreetMap (© OpenStreetMap contributors, ODbL), read with Nominatim on 2026-12-22,
// [lon, lat] WGS84, and checked by eye on the owner's own Earth Studio frames. No point here is the position of a tree.
import type {LonLat} from '../../../../engine/map/geo';
export {SECTORS as SECTORS_04, CHANDI_PATH, STREET_27, STREET_16_LIKELY, X_WEST, X_MID, X_EAST} from '../04_flower_colour_code/places';

// sector outlines (OSM relations 7892784, 7893054, 7894050, 7896549, 7894499)
export const SECTORS: Record<number, LonLat[]> = {
  9: [[76.78565, 30.74663], [76.79097, 30.74047], [76.80215, 30.74745], [76.79692, 30.75370]],
  15: [[76.76452, 30.75185], [76.76928, 30.74583], [76.78055, 30.75290], [76.77584, 30.75892]],
  29: [[76.78374, 30.70908], [76.79000, 30.70394], [76.80107, 30.71084], [76.79547, 30.71641]],
  35: [[76.75173, 30.72592], [76.75714, 30.71935], [76.76833, 30.72635], [76.76296, 30.73300]],
  36: [[76.74702, 30.73198], [76.75173, 30.72592], [76.76296, 30.73300], [76.75821, 30.73897]],
};
// 05: Sector 29's central street (tertiary, way 690003010 and on): market on the 29-D side, temples on the 29-A side
export const MARKET_29D: LonLat = [76.79019, 30.71209];      // OSM: marketplace (node 1819784688)
export const PARKING_29D: LonLat = [76.79051, 30.71211];     // OSM: parking in front of it (node 1819784686)
export const TEMPLES_29A: LonLat = [76.79143, 30.71181];     // OSM: Sai Baba Temple (node 1819784687); Baba Balaknath is not on OSM
export const SCHOOL_29: LonLat = [76.79235, 30.71109];       // Government Model High School
export const X_29_CHANDI: LonLat = [76.79003, 30.71305];     // the street meets Chandi Path (29 / 30)
// 06: Sector 35's central street (tertiary, ways 1261806700 and 129473879)
export const STREET_35: LonLat[] = [[76.75738, 30.72951], [76.75843, 30.72820], [76.75847, 30.72700], [76.76031, 30.72479], [76.76275, 30.72284]];
export const MARKET_35D: LonLat = [76.75826, 30.72665];      // the shop blocks and their parking on the 35-D side (seen, no name on OSM)
export const PARK_35A: LonLat = [76.75945, 30.72723];        // a small open park on the 35-A side (seen, not on OSM)
export const TOPIARY: LonLat[] = [[76.75953, 30.72617], [76.75995, 30.72567], [76.76299, 30.72757], [76.76257, 30.72807]]; // Topiary Garden (way 129473893)
// 07: Jan Marg between 35 and 36 (secondary, ways 129473458 and 129473464, named "Jan Marg")
export const JAN_MARG: LonLat[] = [[76.75173, 30.72592], [76.75227, 30.72618], [76.75726, 30.72933], [76.75757, 30.72955], [76.76236, 30.73257], [76.76296, 30.73300]];
export const J_SW: LonLat = [76.75173, 30.72592], J_MID: LonLat = [76.75738, 30.72951], J_NE: LonLat = [76.76296, 30.73300];
// 08: Udyan Path between 15 and 16 (secondary, named "Udyan Path")
export const U_SW: LonLat = [76.76928, 30.74583], U_MID: LonLat = [76.77438, 30.74901], U_NE: LonLat = [76.78055, 30.75290];
// 09: Carmel Convent School (way 129722963; the school's own address is Sector 9-B) and the park behind it (way 129722957)
export const CARMEL: LonLat = [76.79560, 30.74625];
export const PARK_9: LonLat[] = [[76.79644, 30.74642], [76.79670, 30.74602], [76.79723, 30.74639], [76.79820, 30.74729], [76.79883, 30.74780], [76.79992, 30.74849], [76.79957, 30.74890], [76.79838, 30.74802], [76.79736, 30.74728], [76.79650, 30.74677]];
export const PARK_9_NEAR: LonLat = [76.79732, 30.74686], PARK_9_MID: LonLat = [76.79812, 30.74755];
// the other candidate: a park on the 9-C side, across the central street from the school (way 129722955)
export const PARK_9C: LonLat[] = [[76.78972, 30.74407], [76.78943, 30.74442], [76.79075, 30.74519], [76.79146, 30.74555], [76.79234, 30.74593], [76.79309, 30.74620], [76.79329, 30.74579], [76.79274, 30.74559], [76.79187, 30.74526], [76.79109, 30.74489], [76.79059, 30.74462]];
export const PARK_9C_NEAR: LonLat = [76.79262, 30.74580], PARK_9C_MID: LonLat = [76.79134, 30.74513];
// 01: OSM "Shop No: 40, Sector-16D" (node 6907693437): Sector 16's market stands on its central street
export const SHOP_16D: LonLat = [76.77461, 30.74806];
export const X_9_HIMALAYA: LonLat = [76.79097, 30.74047];

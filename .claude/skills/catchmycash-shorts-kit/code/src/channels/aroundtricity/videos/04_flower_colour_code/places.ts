// Chandigarh flower colour code: places from OpenStreetMap (© OpenStreetMap contributors, ODbL). [lon, lat], WGS84.
// Sector outlines: from aroundtricity/01 (C2.8). Streets: Nominatim reverse lookups, 2026-12-22 (way ids below). See facts.md.
import type {LonLat} from '../../../../engine/map/geo';

export const SECTORS: Record<number, LonLat[]> = {
  16: [[76.76928, 30.74583], [76.77425, 30.73974], [76.77541, 30.74025], [76.78565, 30.74663], [76.78055, 30.75290]],
  17: [[76.77425, 30.73974], [76.77972, 30.73342], [76.79097, 30.74047], [76.78565, 30.74663], [76.77541, 30.74025]],
  27: [[76.79005, 30.72197], [76.79547, 30.71641], [76.80676, 30.72345], [76.80140, 30.72902]],
  28: [[76.79547, 30.71641], [76.80107, 30.71084], [76.81237, 30.71790], [76.80676, 30.72345]],
};
// the owner's reference centres (sector centres, not trees or addresses)
export const REF: Record<number, LonLat> = {16: [76.77753, 30.74676], 27: [76.79843, 30.72275], 28: [76.80373, 30.71719]};

// the road between Sectors 27 and 28: "Chandi Path" (ways 1214989920, 129573743, 1043823250, 129573742, 129573894)
export const CHANDI_PATH: LonLat[] = [[76.79543, 30.71670], [76.79560, 30.71668], [76.79575, 30.71669], [76.79594, 30.71676], [76.79614, 30.71686],
  [76.80076, 30.71976], [76.80085, 30.71982], [76.80105, 30.71994], [76.80134, 30.72012], [76.80140, 30.72016], [76.80191, 30.72037], [76.80600, 30.72292],
  [76.80622, 30.72306], [76.80643, 30.72315], [76.80657, 30.72322], [76.80668, 30.72317], [76.80682, 30.72317]];
// the three crossings that identify it
export const X_WEST: LonLat = [76.79547, 30.71641];    // Udyog Path roundabout: the corner of Sectors 27, 28, 29 and 30
export const X_MID: LonLat = [76.80143, 30.72013];     // Sector 27's market street crosses into Sector 28
export const X_EAST: LonLat = [76.80676, 30.72345];    // Madhya Marg: the corner of Sectors 26, 27 and 28

// Sector 27's inner market street: the only through street of the sector (tertiary, unnamed; ways 1276065279, 129584427)
export const STREET_27: LonLat[] = [[76.79594, 30.72560], [76.79615, 30.72540], [76.79640, 30.72515], [76.79661, 30.72497], [76.79734, 30.72404], [76.79761, 30.72372],
  [76.79812, 30.72318], [76.79832, 30.72300], [76.79841, 30.72297], [76.79884, 30.72279], [76.79925, 30.72257], [76.79962, 30.72221], [76.80009, 30.72165], [76.80087, 30.72072], [76.80140, 30.72016]];
// Sector 16's central street from Udyan Path: the LIKELY market street (ways 1213766519, 129782437, 1213766518, 129782445;
// residential, unnamed, no shops mapped). NOT CONFIRMED: check it in Earth Studio before drawing on it.
export const STREET_16_LIKELY: LonLat[] = [[76.77438, 30.74901], [76.77470, 30.74849], [76.77502, 30.74811], [76.77558, 30.74743], [76.77597, 30.74768],
  [76.77646, 30.74710], [76.77659, 30.74694], [76.77769, 30.74563], [76.77817, 30.74506], [76.77891, 30.74417], [76.77947, 30.74351]];

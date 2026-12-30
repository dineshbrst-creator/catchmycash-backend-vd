// "Rose Garden se Mohali ke PCA Stadium tak?": the five Google Earth Studio shots (750 frames). The owner's kit brings five finished projects
// (ges/kit/, never changed). Checked key by key (check.ts): structure, timing, holds, rotation and targets are right. Two findings:
// 1. The kit's script worked its heights out for a scale that starts at -500 m, but the files say the scale starts at 0. Earth Studio reads the scale in
//    the file (proved on the owner's own renders), so every camera opens 500 m higher than the kit's sheet. In E02 to E05 that is harmless or even better.
// 2. E01 cuts the west side of the Rose Garden off from frame 55 on, though the kit's rule is "keep park boundaries visible". Only E01 gets a corrected
//    copy (ges/make_v2.ts): new middle and heights, everything else bit-equal (D128).
import type {LonLat} from '../../../../engine/map/geo';

export const W = 2 * Math.tan(Math.PI / 18) * 1080 / 1920;       // picture width in metres per metre of height above the ground (default 20 degree lens)
// at = middle of the picture, alt = altitude above sea level as Earth Studio opens it, sheet = the height written in the kit's sheet (null = our own view), ground = Earth Studio's ground there (terrain data + 24 m, D59)
export type View = {at: LonLat; alt: number; sheet: number | null; ground: number};
export type Shot = {name: string; file: string; dir: 'kit' | '.'; zip: string; frames: number; edit: [number, number]; from: View; to: View; move: [number, number]; sha?: string; what: string};
export const SHOTS: Shot[] = [
  {name: 'E01_Rose_Garden', file: 'E01_Rose_Garden_v2', dir: '.', zip: 'E01_Rose_Garden.zip', frames: 150, edit: [6.5, 11.5], from: {at: [76.7840, 30.7466], alt: 6673, sheet: null, ground: 372}, to: {at: [76.78171, 30.74548], alt: 4405, sheet: null, ground: 372}, move: [7, 137], what: 'Rose Garden, Sector 16'},
  {name: 'E02_Sectors', file: 'E02_Sectors', dir: 'kit', zip: 'E02_Sectors.zip', frames: 150, edit: [16.5, 21.5], from: {at: [76.7531, 30.731166], alt: 11999.91, sheet: 11500, ground: 358}, to: {at: [76.7402, 30.723766], alt: 13899.89, sheet: 13400, ground: 352}, move: [6, 134], sha: '1829e04be858801df32df395a9ea1b07136b35cd752dbcfdb502fd7b61b20fc7', what: 'Sector 36 to Sector 53'},
  {name: 'E03_PCA_Mohali', file: 'E03_PCA_Mohali', dir: 'kit', zip: 'E03_PCA_Mohali.zip', frames: 150, edit: [21.5, 26.5], from: {at: [76.73744, 30.694266], alt: 7799.94, sheet: 7300, ground: 339}, to: {at: [76.73743, 30.690816], alt: 3139.98, sheet: 2640, ground: 341}, move: [4, 131], sha: '4b4eeaee1b5cad9e3bdd04c20a01d8fdfcaa434a15876c126362e96fbe2cc212', what: 'PCA Stadium, Phase 9, Mohali'},
  {name: 'E04_Beyond_Mohali', file: 'E04_Beyond_Mohali', dir: 'kit', zip: 'E04_Beyond_Mohali.zip', frames: 180, edit: [31.5, 37.5], from: {at: [76.73743, 30.690816], alt: 8999.93, sheet: 8500, ground: 341}, to: {at: [76.712, 30.534766], alt: 214498.35, sheet: 214000, ground: 305}, move: [6, 155], sha: 'a5ba7be5b1c3967e2a12ed61daf9753cee38d10b8a873662ff5fc0c2017de1f7', what: 'from the stadium out to the whole channel'},
  {name: 'E05_Ghaggar', file: 'E05_Ghaggar', dir: 'kit', zip: 'E05_Ghaggar.zip', frames: 120, edit: [37.5, 41.5], from: {at: [76.628, 30.310266], alt: 16749.87, sheet: 16250, ground: 284}, to: {at: [76.6278, 30.307266], alt: 10899.92, sheet: 10400, ground: 283}, move: [5, 98], sha: '5df0ded3cd4ee8a0a61ffb3f1568f14007a71fbcc8756e35afd09c69a77a9eeb', what: 'the Ghaggar near Sarala Khurd'},
];
export const E01_KIT = {sha: '601ea5f17c5fa2a0f5db587d452a6a078180172dfb494b6866350fe62dae5f59', from: {lon: 76.78253, lat: 30.746676, alt: 4959.96}, to: {lon: 76.78218, lat: 30.746516, alt: 3249.98}};
export const widthOf = (v: View) => (v.alt - v.ground) * W;

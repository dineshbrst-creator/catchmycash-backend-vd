// "Sukhna Lake: 190 baandh?": the four Google Earth Studio shots (750 frames). The owner's kit brings four finished projects (ges/kit/, never
// changed). Their centres, timing, holds and structure are right, but their heights belong to a lens of 35° across the picture, while Earth
// Studio's default is 20° from top to bottom: opened as they are, every picture is 3.2 times too tight. The kit says to keep the default
// lens, so ges/make_v2.ts writes a copy of each project in which ONLY the height keys change (one straight line per project, D114).
import type {LonLat} from '../../../../engine/map/geo';

export const W = 2 * Math.tan(Math.PI / 18) * 1080 / 1920;       // frame width in metres per metre of height above the ground (default lens)
export const W35 = 2 * Math.tan(17.5 * Math.PI / 180);           // the same for the 35° lens the kit's heights were made for

// one view: the kit's centre, the kit's absolute altitude and the ground it assumed, and the ground as Earth Studio has it (public terrain
// data + 24 m, the offset fitted on the owner's renders in Chandigarh, D59/D101)
type View = {at: LonLat; kitAlt: number; kitGround: number; ground: number};
const LAKE: View = {at: [76.8214, 30.7419], kitAlt: 6250, kitGround: 320, ground: 378};
const FOREST: View = {at: [76.8426, 30.7517], kitAlt: 13750, kitGround: 350, ground: 392};
export type Shot = {name: string; file: string; zip: string; frames: number; edit: [number, number]; from: View; to: View; move: [number, number]};
export const SHOTS: Shot[] = [
  {name: 'E1_Lake_to_Forest', file: 'E1_Lake_to_Forest_v2', zip: 'E1.zip', frames: 180, edit: [2, 8], from: LAKE, to: FOREST, move: [12, 164]},
  {name: 'E2_West_Pair', file: 'E2_West_Pair_v2', zip: 'E2.zip', frames: 150, edit: [8, 13], from: FOREST, to: {at: [76.855, 30.7535], kitAlt: 3310, kitGround: 375, ground: 405}, move: [0, 124]},
  {name: 'E3_East_Pair', file: 'E3_East_Pair_v2', zip: 'E3.zip', frames: 180, edit: [40, 46], from: {at: [76.8666, 30.76], kitAlt: 7250, kitGround: 400, ground: 486}, to: {at: [76.8755, 30.7645], kitAlt: 2750, kitGround: 435, ground: 447}, move: [6, 138]},
  {name: 'E4_Return', file: 'E4_Return_v2', zip: 'E4.zip', frames: 240, edit: [54, 62], from: {at: [76.8434, 30.7518], kitAlt: 15150, kitGround: 360, ground: 390}, to: LAKE, move: [48, 218]},
];
export const kitWidth = (v: View) => (v.kitAlt - v.kitGround) * W35;                         // the picture the kit was drawn for, in metres
export const altOf = (v: View) => Math.round(v.ground + kitWidth(v) / W);                    // the altitude that shows it with the default lens
// the straight line for one project: new altitude = a * kit altitude + b, exact at both ends
export const lineOf = (s: Shot) => { const a = (altOf(s.to) - altOf(s.from)) / (s.to.kitAlt - s.from.kitAlt); return {a, b: altOf(s.from) - a * s.from.kitAlt}; };

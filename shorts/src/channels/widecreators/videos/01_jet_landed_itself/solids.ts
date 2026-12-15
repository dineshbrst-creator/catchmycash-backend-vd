// 01 solids for the checkers: the farm (farmstead, the sheriff's car, the belly-landed jet at rest), the museum (jet on display,
// plaque), the base (the 90 airfield + the parked jet with its ladder), all at their zone offsets. The air zone has no solids: its
// moving jets, seat and canopy are a story concern (cameras keep > 6 m from them).
import {fighterJetSolids} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJetData';
import {airfieldSolids} from '../90_fighter_jet_showcase/airfield';
import {farmSolids, museumSolids, Z} from './world';
import {REST, MUSJ, BASEJ} from './stage';
type Box = [number, number, number, number, number, number, string];
const shift = (b: Box[], o: number[]): Box[] => b.map((x) => [x[0] + o[0], x[1] + o[0], x[2] + o[1], x[3] + o[1], x[4] + o[2], x[5] + o[2], x[6]]);
export const SOLIDS: Box[] = [...farmSolids(), ...fighterJetSolids(REST, 0, false).filter((b) => !b[6].includes('gear')),
  ...fighterJetSolids(MUSJ, 0, false), ...museumSolids(Z.museum), ...shift(airfieldSolids(), Z.base), ...fighterJetSolids(BASEJ, 0, true)];
export const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0 && b[3] > 0.05);
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];

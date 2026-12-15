// 90 solids: the airbase + the parked Kestrel (with its ladder) + the one in the hangar. The moving jet (take-off / climb) is a story
// concern: the take-off camera stands 13 m off the runway centre line and the chase camera flies beside the jet.
import {airfieldSolids} from './airfield';
import {fighterJetSolids} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJetData';
import {PARK} from './stage';
type Box = [number, number, number, number, number, number, string];
export const SOLIDS: Box[] = [...airfieldSolids(), ...fighterJetSolids(PARK, 0, true)];
export const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0 && b[3] > 0.05);
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];

// 03 solids: the rail kit with the train parked at its stop.
import {railSolids} from '../../engine/kits/rail/railData';
import {COACHES} from './stage';
type Box = [number, number, number, number, number, number, string];
export const SOLIDS: Box[] = railSolids(null, COACHES)   // train boxes left out: the props sit inside it (OCCL); the camera never goes on the track;
export const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0 && b[3] > 0.05);
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];

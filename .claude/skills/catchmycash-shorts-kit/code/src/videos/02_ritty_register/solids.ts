// 02 solids for the checkers + gate waivers (every waiver needs a reason the user accepted).
import {townSolids} from '../../engine/kits/downtown/townData';
import {saloonSolids} from '../../engine/kits/saloon/saloonData';
type Box = [number, number, number, number, number, number, string];
const town = townSolids().filter((b) => !b[6].startsWith('far car'));   // 1879: no cars
export const SOLIDS: Box[] = [...town, ...saloonSolids()];
export const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0 && b[3] > 0.05);   // the ship deck (below y 0) is floor, not an obstacle
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];

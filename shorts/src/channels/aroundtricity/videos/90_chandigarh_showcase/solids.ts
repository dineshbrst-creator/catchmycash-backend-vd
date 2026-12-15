// 90 solids: the Chandigarh kit.
import {chandigarhSolids} from '../../../../engine/kits/chandigarh/chandigarhData';
type Box = [number, number, number, number, number, number, string];
export const SOLIDS: Box[] = chandigarhSolids();
export const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0 && b[3] > 0.05);
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];

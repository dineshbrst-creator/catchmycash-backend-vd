// 04 solids: the Himachal kit.
import {himachalSolids} from '../../engine/kits/himachal/himachalData';
type Box = [number, number, number, number, number, number, string];
export const SOLIDS: Box[] = himachalSolids();
export const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0 && b[3] > 0.05);
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];

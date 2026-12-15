// ENGINE kit "chandigarh": solid boxes for the checkers [x0, x1, y0, y1, z0, z1, name]. Mirrors chandigarh.tsx (keep in sync).
// Ground slabs (plaza, road, island) have top y <= 0, so LOGIC_SOLIDS (y0 < 1 && y1 > 0.05) keeps only the things people bump into.
import {CHD} from './chandigarh';
type Box = [number, number, number, number, number, number, string];
export function chandigarhSolids(): Box[] {
  const P = CHD.plaza, C = CHD.chowk, L = CHD.bay * CHD.bays, x1 = CHD.x0 + L;
  const o: Box[] = [
    [P.x0, P.x1, -0.17, 0, P.z0, P.z1, 'plaza slab'],
    [CHD.x0, x1, 0, CHD.g, CHD.back, CHD.shop, 'shops'],
    [CHD.x0, x1, CHD.g, CHD.roof + 0.7, CHD.back, CHD.face + 0.25, 'upper floors'],
    [CHD.x0 - 0.3, CHD.x0, 0, CHD.roof + 0.7, CHD.back, CHD.face, 'west end wall'], [x1, x1 + 0.3, 0, CHD.roof + 0.7, CHD.back, CHD.face, 'east end wall'],
    [CHD.fountain[0] - 1.8, CHD.fountain[0] + 1.8, 0, 0.6, CHD.fountain[1] - 1.8, CHD.fountain[1] + 1.8, 'fountain'],
    [CHD.chai[0] - 0.95, CHD.chai[0] + 1.3, 0, 1.2, CHD.chai[1] - 0.5, CHD.chai[1] + 0.5, 'chai cart'],
    [CHD.chai[0] - 0.86, CHD.chai[0] - 0.78, 0, 2.6, CHD.chai[1] - 0.4, CHD.chai[1] - 0.32, 'umbrella pole'],
    [CHD.chai[0] - 2.27, CHD.chai[0] + 0.63, 2.55, 2.95, CHD.chai[1] - 1.81, CHD.chai[1] + 1.09, 'umbrella'],
    [CHD.sign[0] - 1.1, CHD.sign[0] + 1.1, 0, 2.9, CHD.sign[1] - 0.4, CHD.sign[1] + 0.4, 'sector sign'],
    [C.x - C.r, C.x + C.r, -0.16, 0, C.z - C.r, C.z + C.r, 'chowk island'], [C.x - 1.7, C.x + 1.7, 0, 4.9, C.z - 1.7, C.z + 1.7, 'sculpture'],
  ];
  for (let k = 0; k <= CHD.bays; k++) { const x = CHD.x0 + k * CHD.bay; o.push([x - 0.28, x + 0.28, 0, CHD.g, CHD.pier - 0.28, CHD.pier + 0.28, `pier ${k}`]); }
  for (const [x, z] of CHD.planters) o.push([x - 1.25, x + 1.25, 0, 0.6, z - 1.25, z + 1.25, 'planter']);
  for (const [x, z] of CHD.benches) o.push([x - 1.0, x + 1.0, 0, 0.5, z - 0.28, z + 0.28, 'bench']);
  for (const x of CHD.lamps) o.push([x - 0.16, x + 0.16, 0, 6.4, P.z1 - 0.61, P.z1 - 0.29, 'lamp']);
  for (const x of CHD.bins) o.push([x - 0.26, x + 0.26, 0, 0.85, P.z1 - 0.86, P.z1 - 0.34, 'bin']);
  return o;
}

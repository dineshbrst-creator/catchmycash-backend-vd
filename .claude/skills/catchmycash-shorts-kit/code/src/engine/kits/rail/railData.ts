// ENGINE kit "rail": solid boxes for the checkers [x0, x1, y0, y1, z0, z1, name]. Mirrors rail.tsx (keep in sync).
// The train is listed at its parked position (front x = xStop); a moving train is a story concern (keep the camera off the track).
import {RAIL, PLAT, LOCO, trainLength} from './rail';
type Box = [number, number, number, number, number, number, string];
export function railSolids(xStop: number | null = null, coaches = 3): Box[] {
  const o: Box[] = [
    [-22, 22, RAIL.ground, 0, 4.45, 10.55, 'near platform'], [-10, 10, RAIL.ground, 0, -0.2, 1.65, 'far platform'],
    [-6, 6, 0, 3.3, -4.6, -0.2, 'depot'], [-0.95, 0.95, 0, 2.5, -0.2, 0.45, 'depot bay'], [-7.3, 7.3, 2.95, 4.75, -5.9, 1.85, 'depot roof'],
    [PLAT.canopy - 5.25, PLAT.canopy + 5.25, 2.85, 3.2, 5.45, 9.9, 'canopy roof'], [12.6, 15.4, RAIL.ground, 7.2, -3.1, -0.1, 'water tower'], [-16.15, -15.85, RAIL.ground, 6.3, 0.85, 1.15, 'signal'],
    [-9.6, -6.8, 0, 2.1, 0.5, 0.7, 'far nameboard'], [5.9, 7.7, 0, 1.0, 0.05, 0.55, 'far bench'],
    [PLAT.board - 1.5, PLAT.board + 1.5, 0, 2.1, 9.5, 9.7, 'nameboard'], [PLAT.churns - 0.25, PLAT.churns + 0.65, 0, 0.7, 8.9, 9.5, 'churns'],
    [PLAT.cart[0] - 1.4, PLAT.cart[0] + 1.0, 0, 1.2, PLAT.cart[1] - 0.6, PLAT.cart[1] + 0.6, 'baggage cart'],
  ];
  for (const x of PLAT.benches) o.push([x - 0.9, x + 0.9, 0, 1.0, 9.2, 9.8, 'bench']);
  for (const x of [-4.5, -1.5, 1.5, 4.5]) o.push([PLAT.canopy + x - 0.15, PLAT.canopy + x + 0.15, 0, 2.9, 8.95, 9.25, 'canopy post']);
  for (const x of PLAT.lamps) o.push([x - 0.13, x + 0.13, 0, 3.0, 9.57, 9.83, 'gas lamp']);
  for (const x of [8.6, -6.6]) o.push([x - 0.13, x + 0.13, 0, 3.0, 0.37, 0.63, 'gas lamp']);
  for (const x of PLAT.barrels) o.push([x - 0.32, x + 0.32, 0, 0.75, 9.18, 9.82, 'flower barrel']);
  if (xStop !== null) {
    o.push([xStop - 0.65, xStop + LOCO.len, RAIL.y, RAIL.y + 3.12, RAIL.z - 1.0, RAIL.z + 1.0, 'locomotive']);
    o.push([xStop + LOCO.len, xStop + trainLength(coaches), RAIL.y, RAIL.y + 2.97, RAIL.z - 1.02, RAIL.z + 1.02, 'tender + coaches']);
  }
  return o;
}

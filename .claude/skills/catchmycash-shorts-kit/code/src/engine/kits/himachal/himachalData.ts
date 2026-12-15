// ENGINE kit "himachal": solid boxes for the checkers [x0, x1, y0, y1, z0, z1, name]. Mirrors himachal.tsx (keep in sync).
// The terrain is not a box: the camera stays over the street terrace or above the ground (check stills for hill shots).
import {HIM, BLDS, himGround} from './himachal';
type Box = [number, number, number, number, number, number, string];
export function himachalSolids(): Box[] {
  const S = HIM.street, B = HIM.bridge, o: Box[] = [
    [S.x0, S.x1, -0.3, 0, HIM.back, S.z1, 'street terrace'],
    [S.x0, B.x - 1.0, 0, 0.66, HIM.parapet[0], HIM.parapet[1], 'parapet W'], [B.x + 1.0, S.x1, 0, 0.66, HIM.parapet[0], HIM.parapet[1], 'parapet E'],
    [HIM.momo[0] - 1.0, HIM.momo[0] + 1.0, 0, 0.75, HIM.momo[1] - 0.45, HIM.momo[1] + 0.45, 'momo table'],
    [HIM.momo[0] - 1.05, HIM.momo[0] + 1.05, 2.2, 2.45, HIM.momo[1] - 0.55, HIM.momo[1] + 0.55, 'momo tarp'],
    [HIM.apples[0] - 1.25, HIM.apples[0] + 1.25, 0, 2.1, HIM.apples[1] - 0.4, HIM.apples[1] + 0.4, 'apple stall'],
    [HIM.milestone[0] - 0.22, HIM.milestone[0] + 0.22, 0, 0.82, HIM.milestone[1] - 0.1, HIM.milestone[1] + 0.1, 'milestone'],
    [HIM.temple[0] - 3.2, HIM.temple[0] + 3.2, 0, 0.9, HIM.temple[1] - 3.2, HIM.temple[1] + 3.2, 'temple plinth'],
    [HIM.temple[0] - 1.2, HIM.temple[0] + 1.2, 0, 0.6, HIM.temple[1] + 3.2, HIM.temple[1] + 4.4, 'temple steps'],
    [HIM.temple[0] - 2.0, HIM.temple[0] + 2.0, 0.9, 7.9, HIM.temple[1] - 2.0, HIM.temple[1] + 2.0, 'temple'],
    [HIM.temple[0] - 2.85, HIM.temple[0] + 2.85, 3.1, 4.3, HIM.temple[1] - 2.85, HIM.temple[1] + 2.85, 'temple roof'],
  ];
  for (const [x0, w, kind] of BLDS) {
    const top = HIM.g + HIM.fl * (kind === 'hotel' ? 2 : 1), rise = kind === 'hotel' ? 2.0 : w * 0.36;
    o.push([x0, x0 + w, 0, top + rise, HIM.back, HIM.front, kind === 'hotel' ? 'guesthouse' : 'kath-kuni house']);
    o.push([x0, x0 + w, HIM.g + 0.1, HIM.g + (kind === 'hotel' ? 2 * HIM.fl : 1.65), HIM.front, HIM.front + 0.82, 'balconies']);
    o.push([x0, x0 + w, top - 0.2, top + 0.4, HIM.front, HIM.front + 0.6, 'eaves']);
  }
  for (const x of HIM.flags) o.push([x + 1.45, x + 1.55, 0, 4.8, 5.95, 6.05, 'flag pole']);
  for (const [x, z, h] of HIM.deodars) { const g = himGround(x, z), r = h * 0.03; o.push([x - r, x + r, g, g + h * 0.2, z - r, z + r, 'deodar trunk']); }
  for (const z of [B.z0]) for (const k of [-1, 1]) o.push([B.x + k * (B.w / 2 + 0.05) - 0.1, B.x + k * (B.w / 2 + 0.05) + 0.1, 0, 2.7, z - 0.1, z + 0.1, 'bridge tower']);
  return o;
}

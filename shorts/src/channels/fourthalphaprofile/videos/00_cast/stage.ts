// 00 CAST · fourthalphaprofile: the channel's MAIN cast (profile.ts) in the channel's wardrobe, lined up in front of the market.
// Render: VIDEO=fourthalphaprofile/00_cast npx remotion still src/index.ts Preview out/cast_fourthalphaprofile.png --frame=30
import './channel';
import {TOTAL, shotAt} from '../../../../engine/core/clock';
import {mainCast} from '../../../../engine/library/channels';
import {castLineup, ORDER} from '../../../../engine/library/lineup';
import type {Who} from '../../../../engine/chars/charparts';
import type {Stage} from '../../../../videos/00_cast_sheet/stage';
export {TOTAL, shotAt};
export type {Stage};
export const CAST = castLineup(mainCast('fourthalphaprofile', ORDER) as Who[]);
export function stage(_f: number): Stage {
  return {people: CAST, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 10, nStoryCars: 0};
}

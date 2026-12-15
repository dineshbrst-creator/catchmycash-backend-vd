// CHANNEL PROFILE · Wide Creators (@widecreators). Edit the brief in BRIEF.md; keep this file in step with it.
// main = the kit this channel uses all the time (registry ids, '*' = all). Everything else stays available as GLOBAL extras.
import type {ChannelProfile} from '../../engine/library/channels';
export const PROFILE: ChannelProfile = {
  id: 'widecreators', kind: 'channel', name: 'Wide Creators', handle: '@widecreators', urls: ['https://www.instagram.com/widecreators'], platforms: ['instagram'],
  topic: 'TO CONFIRM (nothing known yet)', audience: 'TO CONFIRM', region: 'any', language: 'en / hi', area: 'global', style: 'plain',
  main: {
    characters: ['char.dandy', 'char.miss', 'char.gent', 'char.tinker', 'char.shopgal', 'char.tyke'],
    environments: ['env.downtown', 'env.workshop', 'env.rail-station'],
    objects: ['obj.steam-train', 'obj.car', 'obj.fighter-jet'],
  },
  status: 'draft', note: 'draft placeholder: global channel, main kit chosen to show range (train, workshop, future fighter jet) until the brief is known',
};

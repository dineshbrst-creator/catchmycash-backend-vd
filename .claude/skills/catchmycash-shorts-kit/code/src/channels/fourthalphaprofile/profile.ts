// CHANNEL PROFILE · Fourth Alpha (@fourthalphaprofile). Edit the brief in BRIEF.md; keep this file in step with it.
// main = the kit this channel uses all the time (registry ids, '*' = all). Everything else stays available as GLOBAL extras.
import type {ChannelProfile} from '../../engine/library/channels';
export const PROFILE: ChannelProfile = {
  id: 'fourthalphaprofile', kind: 'channel', name: 'Fourth Alpha', handle: '@fourthalphaprofile', urls: ['https://www.instagram.com/fourthalphaprofile'], platforms: ['instagram'],
  topic: 'TO CONFIRM (nothing known yet)', audience: 'TO CONFIRM', region: 'any', language: 'en / hi', area: 'global', style: 'plain',
  main: {
    characters: ['char.owner', 'char.lady', 'char.worker', 'char.granny', 'char.dandy', 'char.miss'],
    environments: ['env.downtown', 'env.market'],
    objects: ['obj.car'],
  },
  status: 'draft', note: 'draft placeholder: global channel with the default main kit until the brief is known',
};

// CHANNEL PROFILE · __NAME__ (__HANDLE__). Edit the brief in BRIEF.md; keep this file in step with it.
// main = the kit this channel uses all the time (registry ids, '*' = all). Everything else stays available as GLOBAL extras.
import type {ChannelProfile} from '../../engine/library/channels';
export const PROFILE: ChannelProfile = {
  id: '__ID__', kind: 'channel', name: '__NAME__', handle: '__HANDLE__', urls: [__URLS__], platforms: ['instagram'],
  topic: 'TO CONFIRM', audience: 'TO CONFIRM', region: '__REGION__', language: 'en / hi', area: '__AREA__', style: '__STYLE__',
  main: {
    characters: ['char.owner', 'char.lady', 'char.worker', 'char.granny', 'char.dandy', 'char.miss'],
    environments: [__ENVS__],
    objects: ['obj.car'],
  },
  status: 'draft', note: 'created from the __AREA__ preset; confirm topic, audience and main cast with the owner',
};

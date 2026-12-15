// CHANNEL PROFILE · Around Tricity (@aroundtricity). Edit the brief in BRIEF.md; keep this file in step with it.
// main = the kit this channel uses all the time (registry ids, '*' = all). Everything else stays available as GLOBAL extras.
import type {ChannelProfile} from '../../engine/library/channels';
export const PROFILE: ChannelProfile = {
  id: 'aroundtricity', kind: 'channel', name: 'Around Tricity', handle: '@aroundtricity', urls: ['https://www.instagram.com/aroundtricity'], platforms: ['instagram'],
  topic: 'local stories from Chandigarh, Mohali and Panchkula (GUESS from the name)', audience: 'Tricity residents (TO CONFIRM)', region: 'Tricity · Chandigarh · Mohali · Panchkula', language: 'en / hi', area: 'plain', style: 'plain',
  main: {
    characters: ['char.owner', 'char.lady', 'char.worker', 'char.granny', 'char.dandy', 'char.miss', 'char.officer', 'char.tyke'],
    environments: ['env.chandigarh', 'env.downtown', 'env.market'],
    objects: ['obj.car'],
  },
  status: 'draft', note: 'draft: plain-area channel, default cast; Chandigarh set (env.chandigarh) is planned',
};

// CHANNEL PROFILE · Money Meter Show (@moneymetershow). Edit the brief in BRIEF.md; keep this file in step with it.
// main = the kit this channel uses all the time (registry ids, '*' = all). Everything else stays available as GLOBAL extras.
import type {ChannelProfile} from '../../engine/library/channels';
export const PROFILE: ChannelProfile = {
  id: 'moneymetershow', kind: 'channel', name: 'Money Meter Show', handle: '@moneymetershow', urls: ['https://www.instagram.com/moneymetershow/'], platforms: ['instagram'],
  topic: 'money / personal finance stories (GUESS from the name)', audience: 'TO CONFIRM', region: 'any', language: 'en / hi', area: 'global', style: 'plain',
  main: {
    characters: ['char.gent', 'char.tycoon', 'char.owner', 'char.worker', 'char.miss', 'char.lady'],
    environments: ['env.market', 'env.downtown'],
    objects: ['obj.cash-register', 'obj.car'],
  },
  status: 'draft', note: 'draft: Instagram could not be read from the cloud sandbox; topic guessed from the name, main kit picked for money stories',
};

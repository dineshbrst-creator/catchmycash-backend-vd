// LIBRARY · CHANNELS: one profile per YouTube / Instagram channel. A video picks its channel in src/videos/<id>/channel.ts;
// the profile fixes the wardrobe style and lists the sets / objects that belong on that channel (ids from registry.ts).
import {applyStyle} from './wardrobe';

export type Channel = {id: string; name: string; audience: string; style: string; environments: string[]; objects: string[]; language: string; note: string};

export const CHANNELS: Record<string, Channel> = {
  plain: {id: 'plain', name: 'Plains · Chandigarh', audience: 'Punjab / Chandigarh / North-India plains', style: 'plain',
    environments: ['env.chandigarh'], objects: ['*'], language: 'en / hi', note: 'cast exactly as the edition default; Chandigarh set to be built'},
  himachal: {id: 'himachal', name: 'Mountains · Himachal', audience: 'Himachal Pradesh / hills', style: 'himachal',
    environments: ['env.himachal'], objects: ['*'], language: 'en / hi', note: 'cast in Kullu topi; Himachal hill-town set to be built'},
  global: {id: 'global', name: 'Global', audience: 'worldwide YouTube / Instagram', style: 'plain',
    environments: ['*'], objects: ['*'], language: 'en', note: 'any set, any object (train, future fighter jet...)'},
};

/** apply a channel's profile (wardrobe now; more per-channel defaults can hang off this later) */
export function applyChannel(id: string) {
  const c = CHANNELS[id]; if (!c) throw new Error(`unknown channel "${id}" (have: ${Object.keys(CHANNELS).join(', ')})`);
  applyStyle(c.style); return c;
}

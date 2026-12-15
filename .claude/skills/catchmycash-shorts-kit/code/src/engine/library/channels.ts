// LIBRARY · CHANNELS (v2): every real channel has its own folder src/channels/<id>/ (profile.ts + BRIEF.md + assets/ + videos/).
// The profile names the channel's MAIN kit (characters / environments / objects it uses all the time) and its wardrobe style;
// everything else in the registry is the GLOBAL kit: available to every channel, never required.
// Presets (plain / himachal / global) are the starting points for a new channel (scripts/new_channel.sh --area ...).
// A video picks its channel in <video>/channel.ts:  export const CHANNEL = applyChannel('<id>');
import {applyStyle} from './wardrobe';
import {CHANNEL_PROFILES} from '../../channels/index';

export type Area = 'plain' | 'himachal' | 'global';
export type ChannelProfile = {
  id: string; kind: 'channel' | 'preset';
  name: string; handle: string | null; urls: string[]; platforms: string[];
  topic: string; audience: string; region: string; language: string;
  /** preset the channel started from */
  area: Area;
  /** wardrobe style id (library/wardrobe.ts) */
  style: string;
  /** MAIN kit: registry ids (char.* / env.* / obj.*); '*' = all of that type */
  main: {characters: string[]; environments: string[]; objects: string[]};
  /** draft = guessed, waiting for the owner to confirm the brief */
  status: 'draft' | 'confirmed'; note: string;
};

const ALL = ['*'];
export const PRESETS: Record<Area, ChannelProfile> = {
  plain: {id: 'plain', kind: 'preset', name: 'Preset · Plains (Chandigarh)', handle: null, urls: [], platforms: [], topic: 'any', audience: 'Punjab / Chandigarh / North-India plains',
    region: 'plains', language: 'en / hi', area: 'plain', style: 'plain',
    main: {characters: ALL, environments: ['env.chandigarh', 'env.downtown', 'env.market'], objects: ALL}, status: 'confirmed', note: 'cast exactly as the edition default'},
  himachal: {id: 'himachal', kind: 'preset', name: 'Preset · Mountains (Himachal)', handle: null, urls: [], platforms: [], topic: 'any', audience: 'Himachal Pradesh / hills',
    region: 'mountains', language: 'en / hi', area: 'himachal', style: 'himachal',
    main: {characters: ALL, environments: ['env.himachal'], objects: ALL}, status: 'confirmed', note: 'everyone in a Kullu topi'},
  global: {id: 'global', kind: 'preset', name: 'Preset · Global', handle: null, urls: [], platforms: [], topic: 'any', audience: 'worldwide YouTube / Instagram',
    region: 'any', language: 'en', area: 'global', style: 'plain',
    main: {characters: ALL, environments: ALL, objects: ALL}, status: 'confirmed', note: 'any set, any object'},
};

export const CHANNELS: Record<string, ChannelProfile> = {...PRESETS, ...Object.fromEntries(CHANNEL_PROFILES.map((p) => [p.id, p]))};
export const realChannels = () => CHANNEL_PROFILES;

/** apply a channel's profile before anything renders (wardrobe now; more per-channel defaults can hang off this later) */
export function applyChannel(id: string) {
  const c = CHANNELS[id]; if (!c) throw new Error(`unknown channel "${id}" (have: ${Object.keys(CHANNELS).join(', ')})`);
  applyStyle(c.style); return c;
}

/** the channel's main characters as Who names ('*' = the whole cast, in cast-sheet order) */
export const mainCast = (id: string, all: string[]) => {
  const c = CHANNELS[id]; const l = c.main.characters;
  return l.includes('*') ? all : l.map((x) => x.replace(/^char\./, ''));
};
/** is an asset in this channel's main kit? (otherwise it is a global extra) */
export const isMain = (id: string, assetId: string) => {
  const c = CHANNELS[id], t = assetId.split('.')[0];
  const l = t === 'char' ? c.main.characters : t === 'env' ? c.main.environments : t === 'obj' ? c.main.objects : [];
  return l.includes('*') || l.includes(assetId);
};

// CHANNELS · INDEX: every real channel profile (src/channels/<id>/profile.ts). scripts/new_channel.ts adds lines between the markers.
import type {ChannelProfile} from '../engine/library/channels';
// <imports>
import {PROFILE as moneymetershow} from './moneymetershow/profile';
import {PROFILE as aroundtricity} from './aroundtricity/profile';
import {PROFILE as widecreators} from './widecreators/profile';
import {PROFILE as fourthalphaprofile} from './fourthalphaprofile/profile';
// </imports>
export const CHANNEL_PROFILES: ChannelProfile[] = [
  // <list>
  moneymetershow,
  aroundtricity,
  widecreators,
  fourthalphaprofile,
  // </list>
];

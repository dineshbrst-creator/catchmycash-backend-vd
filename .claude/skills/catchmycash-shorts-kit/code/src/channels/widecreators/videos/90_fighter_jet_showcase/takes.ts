// 90 camera v2: golden-hour flight line (low front quarter), the pilot's wave, the canopy closing; on the runway a low camera beside
// the tail as the afterburner lights (kick); a ride beside the take-off run; a camera on the ground ahead of the jet as it lifts off
// and roars overhead with the gear folding (kick); a chase into the sunset with wing-tip vapour.
// 'prop:jet' / 'prop:cockpit' / 'prop:tail' move with the jet (stage.props).
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
import {PARK} from './stage';
export const PROPS: Props = {
  jet: [[PARK[0] - 1, 1.5, PARK[2] + 0.95], [5.3, 1.8, 3.4]], cockpit: [[PARK[0] - 3.28, 2.0, PARK[2] + 0.4], [0.8, 0.55, 0.45]], tail: [[PARK[0] + 3.6, 1.45, PARK[2] + 0.95], [1.6, 0.9, 1.0]],
};
export const TAKES: Take[] = [
  {name: 'apron', why: 'establishing in golden light, low front quarter; push to the pilot waving', keys: [
    K(R.apron, 'prop:jet', 'FS', -58, 4, 46, {push: 1.05}),
    K(1.6, 'prop:cockpit', 'MS', -50, 8, 40, {move: 'pullpush', lead: 0.3, dur: 0.9, push: 1.04})]},
  {name: 'canopy', why: 'the canopy closes over the pilot', keys: [
    K(R.canopy, 'prop:cockpit', 'MCU', 30, 14, 40, {push: 1.05})]},
  {name: 'ignite', why: 'low beside the tail: the afterburner lights, the runway glows orange, brake release', keys: [
    K(R.ignite, 'prop:tail', 'MS', 58, 2, 48, {pan: true})]},
  {name: 'roll', why: 'riding beside the take-off run, low over the runway', keys: [
    K(R.roll, 'prop:tail', 'MS', 40, 3, 46, {track: 4}),
    K(7.5, 'prop:cockpit', 'MS', 16, 8, 42, {move: 'pullpush', lead: 0.3, dur: 0.8, track: 2})]},
  {name: 'flyby', why: 'a camera on the ground ahead: lift-off, the jet roars overhead, gear folding', keys: [
    K(R.flyby, 'prop:jet', 'WS', -80, -4, 40, {pan: true, track: 3})]},
  {name: 'climb', why: 'chase into the sunset: wing-tip vapour, the jet banks toward the camera', keys: [
    K(R.climb, 'prop:jet', 'FS', 34, 6, 42, {track: 4}),
    K(12.0, 'prop:jet', 'FS', 62, 12, 44, {move: 'arc', lead: 0.3, dur: 1.2, track: 4})]},
];
export const KICKS: Kick[] = [{t: 5.08, a: 1.2, z: 0.012}, {t: 9.45, a: 1.6, z: 0.015}];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];

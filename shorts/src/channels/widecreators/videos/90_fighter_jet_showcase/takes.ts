// 90 camera: the jet on the flight line (front quarter), the pilot's wave, the canopy closing, the hot nozzle; a low fixed camera at
// the runway edge pans with the afterburner take-off; an air-to-air chase as the gear folds and the jet banks away.
// 'prop:jet' / 'prop:cockpit' / 'prop:tail' move with the jet (stage.props).
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
import {PARK} from './stage';
export const PROPS: Props = {
  jet: [[PARK[0] - 1, 1.5, PARK[2] + 0.95], [5.3, 1.8, 3.4]], cockpit: [[PARK[0] - 3.28, 2.0, PARK[2] + 0.4], [0.8, 0.55, 0.45]], tail: [[PARK[0] + 3.6, 1.45, PARK[2] + 0.95], [1.6, 0.9, 1.0]],
};
export const TAKES: Take[] = [
  {name: 'apron', why: 'establishing: the Kestrel on the flight line, hangar + tower behind; push to the pilot waving', keys: [
    K(R.apron, 'prop:jet', 'FS', -56, 10, 46, {push: 1.04}),
    K(1.9, 'prop:cockpit', 'MS', -52, 9, 40, {move: 'pullpush', lead: 0.3, dur: 0.9, push: 1.04})]},
  {name: 'canopy', why: 'the canopy closes over the pilot; the nozzle starts to glow', keys: [
    K(R.canopy, 'prop:cockpit', 'MCU', 28, 16, 40, {push: 1.04}),
    K(4.75, 'prop:tail', 'MS', 62, 6, 42, {move: 'pullpush', lead: 0.3, dur: 0.8, push: 1.03})]},
  {name: 'takeoff', why: 'full afterburner lights up close behind the wing; the camera rides beside the jet down the runway to the rotation', keys: [
    K(R.takeoff, 'prop:tail', 'MS', 50, 5, 46, {push: 1.03}),
    K(7.3, 'prop:jet', 'FS', 24, 4, 44, {move: 'pullpush', lead: 0.3, dur: 1.1, push: 1.02})]},
  {name: 'climb', why: 'air-to-air chase: lift-off, the gear folds away, the jet banks off', keys: [
    K(R.climb, 'prop:jet', 'FS', 32, -2, 44, {track: 4})]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];

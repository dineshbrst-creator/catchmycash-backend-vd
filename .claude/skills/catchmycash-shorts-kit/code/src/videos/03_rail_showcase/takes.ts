// 03 camera: arrival from the platform, the drivers rolling to a stop, a low hero of the engine, pull back to the whole train.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {
  loco: [[-2.9, 1.2, 3.0], [3.3, 1.6, 1.0]], front: [[-5.7, 1.3, 3.0], [0.85, 1.3, 0.95]],
  coach: [[10.0, 1.4, 3.0], [5.1, 1.3, 1.0]], consist: [[4.25, 1.2, 3.0], [10.85, 1.5, 1.0]],
};
export const TAKES: Take[] = [
  {name: 'arrive', why: 'from the platform: the train rolls in behind the waving passengers', keys: [
    K(R.arrive, ['lady', 'tyke'], 'FS', -50, 8, 50, {push: 1.04})]},
  {name: 'wheels', why: 'the red drivers and rods roll into frame and stop, steam from the cylinders', keys: [
    K(R.wheels, 'pt:-2.6,1.05,3.5,0.95', 'MCU', 0, 4, 40, {push: 1.05})]},
  {name: 'loco', why: 'low hero of the engine, push to the headlamp and stack', keys: [
    K(R.loco, 'prop:loco', 'FS', -38, 5, 44, {push: 1.04}),
    K(7.2, 'prop:front', 'MS', -48, 10, 40, {move: 'pullpush', lead: 0.3, dur: 0.9, push: 1.04})]},
  {name: 'coach', why: 'the conductor calls them aboard, pull back to the whole station', keys: [
    K(R.coach, ['lady', 'tyke', 'officer'], 'MS', 4, 8, 40, {push: 1.03}),
    K(9.2, 'prop:consist', 'FS', -35, 10, 50, {move: 'pullpush', lead: 0.3, dur: 1.0, push: 1.02})]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];

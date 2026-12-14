// 03 camera: arrival from the platform, the drivers rolling to a stop, a low hero of the engine, pull back to the whole train.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {
  loco: [[-3.3, 1.2, 3.0], [2.8, 1.5, 1.1]], drivers: [[-3.0, 0.45, 3.85], [1.3, 0.75, 0.2]], front: [[-5.6, 1.3, 3.0], [0.8, 1.3, 1.0]],
  coach: [[6.6, 1.4, 3.0], [3.5, 1.3, 1.0]], consist: [[2.3, 1.2, 3.0], [8.3, 1.5, 1.1]],
};
export const TAKES: Take[] = [
  {name: 'arrive', why: 'from the platform: the train rolls in behind the waving passengers', keys: [
    K(R.arrive, ['lady', 'tyke'], 'FS', -50, 8, 50, {push: 1.04})]},
  {name: 'wheels', why: 'the red drivers and rods roll into frame and stop, steam from the cylinders', keys: [
    K(R.wheels, 'pt:-3.0,1.05,3.85,0.95', 'MCU', 8, 4, 40, {push: 1.05})]},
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

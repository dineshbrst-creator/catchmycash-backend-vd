// 04 camera: the bazaar under prayer flags with the peaks behind, momos steaming, over the parapet to the river + bridge, the temple.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {
  street: [[-14, 3.0, 1.5], [6, 2.5, 2.5]], steamer: [[-6.05, 1.15, 3.3], [0.45, 0.45, 0.45]], valley: [[15, 8, 45], [12, 10, 10]],
  temple: [[-47, 4.0, -2.6], [5, 4.5, 1]],
};
export const TAKES: Take[] = [
  {name: 'street', why: 'establishing: bazaar, balconies, tin roofs, prayer flags, snow peaks; granny + kid walk in', keys: [
    K(R.street, 'prop:street', 'FS', 62, 5, 50, {push: 1.03}),
    K(2.2, ['granny', 'tyke'], 'FS', 58, 5, 46, {move: 'pullpush', lead: 0.3, dur: 0.9, push: 1.04})]},
  {name: 'momo', why: 'momo stall: the steamer, the vendor and his customer', keys: [
    K(R.momo, ['worker', 'dandy'], 'MS', 70, 6, 42, {push: 1.04}),
    K(5.1, 'prop:steamer', 'MCU', 60, 14, 40, {move: 'pullpush', lead: 0.3, dur: 0.8, push: 1.04})]},
  {name: 'river', why: 'two friends at the parapet; the river, the footbridge, orchards and the peaks', keys: [
    K(R.river, ['lady', 'officer'], 'MS', 80, 7, 44, {push: 1.03}),
    K(7.7, 'pt:-10,6,18,10', 'FS', 86, 3, 50, {move: 'pullpush', lead: 0.3, dur: 1.2, push: 1.02})]},
  {name: 'temple', why: 'the wooden temple among the deodars', keys: [
    K(R.temple, ['parson', 'tinker'], 'FS', 62, 8, 46, {push: 1.03}),
    K(10.6, 'pt:-47,4.0,-3.8,4.5', 'FS', 70, 9, 50, {move: 'pullpush', lead: 0.3, dur: 1.0, push: 1.02})]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];

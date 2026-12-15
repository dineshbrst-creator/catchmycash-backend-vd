// 90 camera: wide on the plaza and the market row, the chai cart up close, along the arcade, the chowk with the avenue behind.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {
  market: [[0, 4.2, -0.4], [12, 4.5, 0.4]], plaza: [[-3, 3.0, 2.0], [7, 2.8, 2.5]], kettle: [[8.55, 1.25, 3.6], [0.5, 0.5, 0.5]], avenue: [[46, 2.5, -14], [6, 4, 14]],
};
export const TAKES: Take[] = [
  {name: 'plaza', why: 'establishing: the market row, plaza and fountain; mother and kid walk in', keys: [
    K(R.plaza, 'prop:plaza', 'FS', -16, 6, 50, {push: 1.03}),
    K(1.8, ['lady', 'tyke'], 'FS', -12, 8, 46, {move: 'pullpush', lead: 0.3, dur: 1.0, push: 1.04})]},
  {name: 'chai', why: 'chai break at the cart: steam, the umbrella, the chaiwala and his customer', keys: [
    K(R.chai, ['worker', 'owner'], 'MS', 22, 6, 42, {push: 1.04}),
    K(5.0, 'prop:kettle', 'MCU', 30, 10, 40, {move: 'pullpush', lead: 0.3, dur: 0.8, push: 1.04})]},
  {name: 'arcade', why: 'along the arcade: signboards, piers, fans, shop windows', keys: [
    K(R.arcade, ['miss', 'granny'], 'FS', -35, 6, 46, {push: 1.04})]},
  {name: 'chowk', why: 'the roundabout officer, the sculpture and the amaltas avenue to the hills', keys: [
    K(R.chowk, 'officer', 'MS', 26, 5, 44, {push: 1.03}),
    K(10.2, 'prop:avenue', 'FS', 14, 7, 50, {move: 'pullpush', lead: 0.3, dur: 1.2, push: 1.02})]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];

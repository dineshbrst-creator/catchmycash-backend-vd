// 02 camera: one continuous take per beat; keys land on the narration word (push-in default, pull-back as a reveal,
// arcs/pans travel between subjects). Cuts only at location / time changes (03_CAMERA_GRAMMAR).
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {
  cashier: [[0.6, 1.09, -6.47], [0.24, 0.34, 0.17]], dial: [[0.6, 1.13, -6.44], [0.15, 0.15, 0.04]], plate: [[0.6, 0.82, -6.35], [0.16, 0.05, 0.02]],
  counter: [[-11.65, 1.12, -13.6], [0.27, 0.27, 0.12]], machine: [[12, 0.95, -11.9], [0.3, 0.34, 0.22]],
  ncrsign: [[0, 3.6, 4.25], [2.7, 0.55, 0.05]], saloonsign: [[0, 3.6, 4.25], [2.0, 0.5, 0.05]], cigar: [[-2.2, 0.8, -6.55], [0.16, 0.08, 0.11]],
};
export const TAKES: Take[] = [
  {name: 'hook', why: 'wide of the busy bar, fast push onto the bartender as he pockets the coin', keys: [
    K(R.hook, ['youngman', 'rancher', 'bartender'], 'FS', -12, 10, 56, {push: 1.04, fov1: 50}),
    K(T('hook', 'stealing'), 'arms:youngman', 'MS', -8, 8, 40, {move: 'pullpush', lead: 0.25, dur: 0.7, push: 1.06})]},
  {name: 'bar', why: 'dusk street: the saloon front, push in on Ritty at the door', keys: [
    K(R.bar, ['goldman', 'prop:saloonsign'], 'FS', 10, 6, 52, {push: 1.05}),
    K(T('bar', 'busiest'), 'goldman', 'MS', 6, 4, 38, {move: 'pullpush', lead: 0.3, dur: 0.9, push: 1.05})]},
  {name: 'short', why: 'the full room, then push to Ritty and the cigar box on "short"', keys: [
    K(R.short, ['goldman', 'youngman', 'bartender'], 'FS', 8, 12, 56, {push: 1.04}),
    K(T('short', 'every', 2), 'arms:goldman', 'MS', 12, 10, 40, {move: 'pullpush', lead: 0.3, dur: 0.9, push: 1.06})]},
  {name: 'shrug', why: 'one bartender shrugs, arc to the other who says the line', keys: [
    K(R.shrug, 'arms:bartender', 'MS', 14, 8, 40, {push: 1.04}),
    K(T('shrug', 'slow'), 'youngman', 'MCU', -10, 6, 38, {move: 'arc', lead: 0.3, dur: 0.8, push: 1.06})]},
  {name: 'ship', why: 'golden hour at sea: wide of the steamship deck, push to Ritty at the rail', keys: [
    K(R.ship, 'goldman', 'WS', 25, 14, 42, {push: 1.06}),
    K(T('ship', 'steamship'), 'goldman', 'MS', 18, 6, 38, {move: 'pullpush', lead: 0.3, dur: 0.9, push: 1.05})]},
  {name: 'engine', why: 'deep in the engine room: Ritty walks in, push onto the counter on "counter", creep on "nobody could cheat it"', keys: [
    K(R.engine, ['goldman', 'man'], 'FS', 10, 10, 50, {push: 1.04}),
    K(T('engine', 'counter'), 'prop:counter', 'CU', -25, 4, 36, {move: 'pullpush', lead: 0.3, dur: 0.8, push: 1.08}),
    K(T('engine', 'nobody'), ['goldman', 'prop:counter'], 'MS', 20, 6, 40, {move: 'arc', lead: 0.3, dur: 0.9, push: 1.05})]},
  {name: 'idea', why: 'close on Ritty thinking, the bulb pops on "dime"', keys: [
    K(R.idea, 'goldman', 'MCU', 12, 4, 38, {push: 1.06}),
    K(T('idea', 'dime') - 0.15, ['goldman', 'pt:-10.7,1.78,-12.45,0.22'], 'MS', 10, 6, 38, {move: 'pullpush', lead: 0.2, dur: 0.5, push: 1.03})]},
  {name: 'work', why: 'the brothers at the work table; the machine on each beat; pull back on "worked"', keys: [
    K(R.work, ['goldman', 'mechanic'], 'MS', 0, 10, 40, {push: 1.04}),
    K(T('work', 'first'), 'prop:machine', 'MCU', 6, 14, 38, {move: 'pullpush', lead: 0.3, dur: 0.7, push: 1.06}),
    K(T('work', 'third'), 'prop:machine', 'CU', -6, 10, 36, {move: 'arc', lead: 0.3, dur: 0.7, push: 1.06}),
    K(T('work', 'worked'), ['goldman', 'mechanic', 'prop:machine'], 'MS', 0, 8, 40, {move: 'pullpush', lead: 0.2, dur: 0.7, push: 1.04})]},
  {name: 'keys', why: 'macro on the Cashier: key, dial, tab; pull back to the customer watching', keys: [
    K(R.keys, 'prop:cashier', 'CU', -18, 12, 36, {push: 1.08}),
    K(T('keys', 'number'), 'prop:dial', 'CU', -6, 6, 34, {move: 'arc', lead: 0.25, dur: 0.6, push: 1.06}),
    K(T('keys', 'customer'), ['prop:cashier', 'rancher'], 'MS', 18, 6, 40, {move: 'pullpush', lead: 0.3, dur: 0.8, push: 1.03})]},
  {name: 'laugh', why: 'the bartenders laugh at the machine, push onto "boss"', keys: [
    K(R.laugh, ['youngman', 'bartender'], 'MS', 0, 8, 42, {push: 1.04}),
    K(T('laugh', 'good'), 'youngman', 'MCU', -8, 6, 38, {move: 'pullpush', lead: 0.3, dur: 0.7, push: 1.05})]},
  {name: 'matched', why: 'Ritty and the Cashier; the calendar flips each night; push on the third', keys: [
    K(R.matched, ['goldman', 'prop:cashier'], 'MS', -10, 8, 42, {push: 1.05}),
    K(T('matched', 'next', 2), 'goldman', 'MCU', -12, 6, 38, {move: 'pullpush', lead: 0.25, dur: 0.6, push: 1.05})]},
  {name: 'name', why: 'push in on the name plate', keys: [K(R.name, 'prop:plate', 'CU', 0, 6, 34, {push: 1.15})]},
  {name: 'sold', why: 'tired Ritty, pan to the buyer as the papers change hands', keys: [
    K(R.sold, 'goldman', 'MS', 14, 5, 38, {push: 1.04}),
    K(T('sold', 'sold'), ['goldman', 'shopper2'], 'MS', 4, 5, 40, {move: 'pan', lead: 0.3, dur: 0.8, push: 1.03})]},
  {name: 'ncr', why: 'the big NCR sign, pull back to Patterson in front of it', keys: [
    K(R.ncr, 'prop:ncrsign', 'FS', 0, -4, 56, {push: 1.03}),
    K(T('ncr', 'john'), ['banker', 'prop:ncrsign'], 'FS', 6, 4, 56, {move: 'pullpush', lead: 0.3, dur: 0.9, push: 1.03})]},
  {name: 'ending', why: 'the bartenders stand stiff; travel to Ritty, push on "anymore"', keys: [
    K(R.ending, ['youngman', 'bartender'], 'MS', 0, 8, 42, {push: 1.03}),
    K(T('ending', 'went'), 'goldman', 'MS', 10, 8, 40, {move: 'arc', lead: 0.3, dur: 0.8, push: 1.04}),
    K(T('ending', 'anymore'), 'goldman', 'MCU', 8, 6, 36, {move: 'pullpush', lead: 0.2, dur: 0.5, push: 1.05})]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];

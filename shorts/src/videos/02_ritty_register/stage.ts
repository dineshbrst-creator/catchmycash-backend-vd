// 02 "Ritty's Incorruptible Cashier" - staging: who / what is where per frame (identity timeline: old frame = real frame).
// Sets (engine/kits/saloon): saloon interior (bar along x at z -6.5, bartenders behind at z -7.3, customers in front at z -5.55),
// street front (z 4.12), ship deck (x -11, z 12), engine room (x -12, z -6), workshop (x 12, z -6).
import {TOTAL, shotAt, SHOT_REAL, cl, type V3} from '../../engine/core/clock';
import {T} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import type {CashP, SaloonS, WorkS} from '../../engine/kits/saloon/saloon';
export {TOTAL, shotAt};
export type Env = 'saloon' | 'street' | 'ncr' | 'ship' | 'engine' | 'work';
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number;
  env: Env; sal: SaloonS; cash: CashP | null; work: WorkS; turns: number; bulb: {p: V3; k: number} | null};

/** local frame (in `shot`) where the n-th `word` of that shot starts */
const wf = (shot: string, word: string, n = 1) => Math.round((T(shot, word, n) - SHOT_REAL[shot]) * 30);
const BAR: V3 = [0, 0, -7.3];                       // behind the bar
const bz = BAR[2], fz = -5.55;                      // behind / in front of the bar
export const CASH_P: V3 = [0.6, 0.75, -6.5];        // the Cashier on the bar top
const CHAIRS: [number, number, number][] = [[-3.1, -2.2, Math.PI / 2], [3.1, -1.6, -Math.PI / 2]];
const seated = (who: PersonP['who'], i: number, expr: PersonP['expr'] = 'happy'): PersonP => ({who, p: [CHAIRS[i][0], 0, CHAIRS[i][1]], sit: true, act: 'idle', expr, bg: false});
/** a key press at local frame `at`: key index, dial target (cents), tab index */
type Press = [number, number, number, number];
function cashAt(lf: number, presses: Press[], base: Partial<CashP> = {}): CashP {
  const c: CashP = {p: CASH_P, sc: 0.75, amt: 0, ...base}; let prevAmt = base.amt ?? 0;
  for (const [at, key, amt, tab] of presses) {
    if (lf < at) break;
    const u = lf - at; c.key = key; c.k = u < 3 ? u / 3 : u < 9 ? 1 : Math.max(0, 1 - (u - 9) / 3);
    c.amt = prevAmt + (amt - prevAmt) * cl(u / 10); c.tab = tab; c.tabK = cl((u - 4) / 8); c.ring = u > 6 && u < 22 ? 1 - (u - 6) / 16 : 0; prevAmt = amt;
  }
  return c;
}
const lin = (a: V3, b: V3, t: number): V3 => { t = cl(t); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; };
const walk = (who: PersonP['who'], a: V3, b: V3, lf: number, len: number, bg = true): PersonP => {
  const t = cl(lf / len); return {who, p: lin(a, b, t), act: t < 1 ? 'walk' : 'idle', expr: 'neutral', bg};
};

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [];
  const st: Stage = {people: P, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 9, nStoryCars: 0,
    env: 'saloon', sal: {chairs: CHAIRS}, cash: null, work: {phase: 1, t: 0}, turns: 0, bulb: null};
  const tShot = lf / 30;
  switch (s.name) {
    case 'hook': {   // a bartender pockets a customer's coin
      const a = wf('hook', 'catch'), b = wf('hook', 'stealing') + 8;
      P.push({who: 'youngman', p: [0.2, 0, bz], ...seq(lf, [[0, 'idle', 'neutral'], [wf('hook', 'stealing'), 'wink', 'smirk']])});
      P.push({who: 'bartender', p: [-1.9, 0, bz], act: 'idle', expr: 'neutral'});
      P.push({who: 'rancher', p: [1.5, 0, fz], act: 'idle', expr: 'happy', gaze: [0.2, 1.5, bz]});
      P.push(seated('magee', 0), seated('man', 1));
      if (lf < b) st.sal.coin = lf < a ? [1.25, 0.77, -6.2] : lin([1.25, 0.77, -6.2], [0.3, 0.62, -7.05], (lf - a) / (b - a));
      break; }
    case 'bar': {    // dusk, the saloon front on the busy street
      st.env = 'street';
      P.push({who: 'goldman', p: [0.4, 0, 5.5], ...seq(lf, [[0, 'idle', 'happy'], [wf('bar', 'busiest'), 'present', 'proud']]), gaze: 'cam'});
      P.push(walk('shopper2', [-9, 0, 6.7], [-1.6, 0, 6.7], lf, 140), walk('preacher', [8, 0, 7.2], [2.6, 0, 7.2], lf, 130));
      P.push({who: 'youngwoman', p: [-6.2, 0, 5.2], act: 'idle', expr: 'happy', bg: true});
      break; }
    case 'short': {  // the till comes up short
      P.push({who: 'goldman', p: [-2.2, 0, bz], ...seq(lf, [[0, 'think', 'worried'], [wf('short', 'short'), 'slump', 'sad']]), gaze: [-2.2, 0.8, -6.5]});
      P.push({who: 'youngman', p: [0.3, 0, bz], act: 'idle', expr: 'happy'}, {who: 'bartender', p: [1.5, 0, bz], act: 'idle', expr: 'neutral'});
      P.push({who: 'rancher', p: [2.6, 0, fz], act: 'talk', expr: 'happy', talk: true}, {who: 'shopper2', p: [0.9, 0, fz], act: 'idle', expr: 'happy'});
      P.push(seated('magee', 0), seated('man', 1));
      st.sal.cigar = true;
      break; }
    case 'shrug': {  // "Slow night, boss."
      const sh = wf('shrug', 'shrugged'), sl = wf('shrug', 'slow');
      P.push({who: 'bartender', p: [1.5, 0, bz], ...seq(lf, [[0, 'idle', 'neutral'], [Math.max(0, sh - 8), 'shrug', 'fake']])});
      P.push({who: 'youngman', p: [0.3, 0, bz], ...seq(lf, [[0, 'idle', 'neutral'], [sh, 'shrug', 'fake']]), talk: lf >= sl, gaze: [-2.2, 1.5, bz]});
      P.push({who: 'goldman', p: [-2.2, 0, bz], act: 'cross', expr: 'angry', gaze: [0.3, 1.5, bz]});
      P.push(seated('magee', 0));
      st.sal.cigar = true;
      break; }
    case 'ship': {   // on deck, golden hour at sea
      st.env = 'ship';
      P.push({who: 'goldman', p: [-12.6, 0, 9.85], ...seq(lf, [[0, 'idle', 'happy'], [wf('ship', 'europe'), 'present', 'grin']]), gaze: [-20, 1.6, 10.5]});
      break; }
    case 'engine': { // the propeller-turn counter
      st.env = 'engine'; st.turns = tShot * 2;
      const sw = wf('engine', 'saw'), ct = wf('engine', 'counter');
      P.push({who: 'man', p: [-13.0, 0, -12.2], act: 'idle', expr: 'tired', sweat: true});
      const g = walk('goldman', [-10.1, 0, -10.2], [-10.7, 0, -12.5], lf, 40, false);
      P.push({who: 'goldman', p: g.p, ...seq(lf, [[0, 'walk', 'neutral'], [40, 'idle', 'neutral'], [sw, 'idle', 'surprised'], [ct, 'point', 'shock'], [wf('engine', 'nobody'), 'think', 'smirk']]), gaze: [-11.65, 1.12, -13.6]});
      break; }
    case 'idea': {   // "it can count a dime"
      st.env = 'engine'; st.turns = (SHOT_REAL.idea - SHOT_REAL.engine + tShot) * 2;
      const d = wf('idea', 'dime') - 4;
      P.push({who: 'man', p: [-13.0, 0, -12.2], act: 'idle', expr: 'tired', sweat: true});
      P.push({who: 'goldman', p: [-10.7, 0, -12.5], ...seq(lf, [[0, 'think', 'worried'], [wf('idea', 'he'), 'think', 'smirk'], [d, 'eureka', 'grin']]), gaze: lf < d ? [-11.65, 1.12, -13.6] : 'cam'});
      if (lf >= d) st.bulb = {p: [-10.7, 1.78, -12.45], k: (lf - d) / 8};
      break; }
    case 'work': {   // failed, failed, worked
      st.env = 'work';
      const a = wf('work', 'failed'), b = wf('work', 'second'), c = wf('work', 'third'), w = wf('work', 'worked');
      st.work = lf < b ? {phase: 1, t: lf < a ? 0 : 0.4 + (lf - a) / 30} : lf < c ? {phase: 2, t: (lf - b) / 30} : {phase: 3, t: (lf - c) / 30};
      st.cash = cashAt(lf, [[w, 2, 25, 2]], {p: [12, 0.63, -11.9]});
      P.push({who: 'goldman', p: [11.45, 0, -12.85], ...seq(lf, [[0, 'present', 'proud'], [a, 'slump', 'sad'], [b, 'cross', 'angry'], [c, 'think', 'worried'], [w, 'cheer', 'grin']])});
      P.push({who: 'mechanic', p: [12.6, 0, -12.85], ...seq(lf, [[0, 'idle', 'happy'], [a + 3, 'shrug', 'worried'], [b + 3, 'tired', 'tired'], [c, 'idle', 'worried'], [w + 3, 'cheer', 'happy']]), sweat: lf >= b && lf < w});
      break; }
    case 'keys': {   // every sale, a key; every key, a number
      st.cash = cashAt(lf, [[wf('keys', 'sale'), 2, 25, 2], [wf('keys', 'key', 2), 1, 10, 1], [wf('keys', 'number'), 3, 50, 3]]);
      P.push({who: 'youngman', p: [0.15, 0, bz], ...seq(lf, [[0, 'point', 'neutral'], [wf('keys', 'popping'), 'idle', 'worried']]), gaze: [0.6, 1.0, -6.5]});
      P.push({who: 'rancher', p: [1.95, 0, -5.4], ...seq(lf, [[0, 'idle', 'neutral'], [wf('keys', 'number'), 'idle', 'surprised'], [wf('keys', 'customer'), 'point', 'happy']]), gaze: [0.6, 1.12, -6.45]});
      P.push(seated('magee', 0));
      break; }
    case 'laugh': {  // "A clock that watches us? Good luck, boss."
      st.cash = cashAt(lf, [], {amt: 50, tab: 3, tabK: 1});
      const c = wf('laugh', 'a');
      P.push({who: 'youngman', p: [-0.05, 0, bz], ...seq(lf, [[0, 'bounce', 'grin'], [c, 'point', 'grin']]), talk: lf >= c, gaze: lf >= wf('laugh', 'good') ? [-2.2, 1.5, bz] : [0.6, 1.1, -6.5]});
      P.push({who: 'bartender', p: [1.35, 0, bz], act: 'bounce', expr: 'happy', gaze: [-0.05, 1.5, bz]});
      P.push({who: 'goldman', p: [-2.2, 0, bz], act: 'cross', expr: 'smug', gaze: [0, 1.5, bz]});
      break; }
    case 'matched': { // the money matched, x3
      const n1 = wf('matched', 'next'), n2 = wf('matched', 'next', 2);
      st.cash = cashAt(lf, [], {amt: 50, tab: 3, tabK: 1}); st.sal.cal = lf < n1 ? 1 : lf < n2 ? 2 : 3;
      P.push({who: 'goldman', p: [-0.25, 0, bz], ...seq(lf, [[0, 'think', 'neutral'], [wf('matched', 'matched'), 'present', 'happy'], [n1, 'proud', 'proud'], [n2, 'cheer', 'grin']]), gaze: [0.6, 1.1, -6.5]});
      st.sal.cigar = true;
      break; }
    case 'name': {   // Ritty's Incorruptible Cashier
      st.cash = cashAt(lf, [], {amt: 50, tab: 3, tabK: 1});
      P.push({who: 'goldman', p: [-0.25, 0, bz], act: 'proud', expr: 'proud', gaze: 'cam'});
      break; }
    case 'sold': {   // too much for one man: sold in 1881
      const sd = wf('sold', 'sold');
      P.push({who: 'goldman', p: [-0.55, 0, -3.4], ...seq(lf, [[0, 'tired', 'tired'], [sd - 3, 'present', 'sad']]), sweat: lf < sd});
      P.push({who: 'shopper2', p: [0.65, 0, -3.3], ...seq(lf, [[0, 'idle', 'neutral'], [sd + 6, 'proud', 'happy']])});
      st.sal.papers = lf < sd ? [-0.3, 0.72, -3.15] : lin([-0.3, 0.72, -3.15], [0.42, 0.72, -3.05], (lf - sd) / 12);
      break; }
    case 'ncr': {    // three years later: the National Cash Register Company
      st.env = 'ncr';
      P.push({who: 'banker', p: [0.3, 0, 5.6], ...seq(lf, [[0, 'idle', 'neutral'], [wf('ncr', 'renamed'), 'proud', 'smug']]), gaze: lf >= wf('ncr', 'renamed') ? 'cam' : [0, 3.6, 4.25]});
      P.push(walk('shopper', [-8, 0, 6.8], [-2.2, 0, 6.8], lf, 150), walk('cop', [7.5, 0, 7.1], [3.2, 0, 7.1], lf, 140));
      break; }
    case 'ending': { // nobody was shrugging anymore
      st.cash = cashAt(lf, [[wf('ending', 'went'), 2, 25, 2]], {amt: 50, tab: 3, tabK: 1});
      const an = wf('ending', 'anymore');
      P.push({who: 'youngman', p: [-0.05, 0, bz], act: 'idle', expr: 'worried'}, {who: 'bartender', p: [1.35, 0, bz], act: 'idle', expr: 'worried'});
      P.push({who: 'goldman', p: [-2.2, 0, bz], ...seq(lf, [[0, 'cross', 'smug'], [an - 4, 'wink', 'smug']]), gaze: lf >= wf('ending', 'where') ? 'cam' : [0.6, 1.5, bz]});
      P.push(seated('magee', 0), seated('man', 1));
      break; }
  }
  autoGaze(P, st.meters);
  return st;
}

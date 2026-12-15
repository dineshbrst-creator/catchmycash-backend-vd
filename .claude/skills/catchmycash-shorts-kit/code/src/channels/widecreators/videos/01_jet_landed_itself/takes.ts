// 01 camera: 28 takes, one per line of the voice (2.1 s average). In the air the jets turn, so angles are given RELATIVE to the jet
// (azJ: 0 = off the port side, 90 = ahead of the nose, 180 = behind) and turned into the world az at the key time.
// 'prop:jet' / 'cockpit' / 'tail' / 'nozzle' / 'jetB' / 'cockpitB' / 'gary' / 'chute' / 'seat' / 'sleds' move with the story (stage.props).
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
import {airA, airB, REST, MUSJ, BASEJ} from './stage';
import {Z, MUS} from './world';
type V3 = [number, number, number];
const o = (p: V3, d: V3): V3 => [p[0] + d[0], p[1] + d[1], p[2] + d[2]];
/** world az (deg) of a camera at angle a (deg) around a jet of yaw `yaw`: 0 port side, 90 nose, 180 tail, -90 starboard */
const azJ = (yaw: number, a: number) => { const r = (a * Math.PI) / 180, x = -Math.sin(r), z = Math.cos(r);
  return (Math.atan2(x * Math.cos(yaw) + z * Math.sin(yaw), -x * Math.sin(yaw) + z * Math.cos(yaw)) * 180) / Math.PI; };
const yA = (t: number) => airA(t).yaw ?? 0, yB = (t: number) => airB(t).yaw ?? 0;
export const PROPS: Props = {
  jet: [o(REST, [-1, 1.5, 0.95]), [5.3, 1.8, 3.4]], cockpit: [o(REST, [-3.28, 2.0, 0.4]), [0.8, 0.55, 0.45]], tail: [o(REST, [3.6, 1.45, 0.95]), [1.6, 0.9, 1.0]],
  nozzle: [o(REST, [4.7, 1.27, 0.3]), [0.7, 0.6, 0.7]], jetB: [Z.air, [5.3, 1.8, 3.4]], cockpitB: [Z.air, [0.8, 0.55, 0.45]], gary: [Z.air, [0.45, 0.8, 0.45]],
  chute: [Z.air, [3, 1.6, 3]], seat: [Z.air, [0.6, 0.9, 0.6]], sleds: [Z.mtn, [2.4, 0.8, 2.6]],
  mjet: [o(MUSJ, [-1, 1.5, 0.95]), [5.3, 1.8, 3.4]], plaque: [o(Z.museum, [MUS.plaque[0], 1.08, MUS.plaque[2] + 0.1]), [0.6, 0.42, 0.25]],
  bjet: [o(BASEJ, [-1, 1.5, 0.95]), [5.3, 1.8, 3.4]], bcockpit: [o(BASEJ, [-3.28, 2.0, 0.4]), [0.8, 0.55, 0.45]],
};
export const TAKES: Take[] = [
  // ---- farm: the result first
  {name: 'hook', why: 'the impossible picture: a fighter jet sitting in a snowy wheat field, engine idling, snow blowing back', keys: [
    K(R.hook, 'prop:jet', 'MS', -50, 6, 40, {push: 1.12})]},
  {name: 'empty', why: 'down into the cockpit: no canopy, no seat, nobody', keys: [K(R.empty, 'pt:-3.3,1.25,0,1.1', 'MS', -60, 45, 40, {push: 1.08})]},
  {name: 'where', why: 'v2: low behind it, down its own furrow: the jet alone at the end of the track, no one anywhere (v1 showed the air intake)', keys: [
    K(R.where, 'prop:jet', 'WS', 65, 9, 40, {push: 1.05})]},
  // ---- air: the dogfight, the spin, the ejection, the jet saves itself
  {name: 'dogfight', why: 'nearly head-on to Gary\'s jet in the turn, the other jet behind; then B in the turn with vapour', keys: [
    K(R.dogfight, 'prop:jet', 'FS', azJ(yA(R.dogfight), 70), 6, 40, {track: 4})]},
  // v2: a hard cut on "Two" (v1 travelled 80 m between the jets and showed 0.6 s of empty sky)
  {name: 'dogfight_b', why: 'cut to the wingman in the turn, vapour off his wing tips', keys: [K(7.19, 'prop:jetB', 'MS', azJ(yB(7.19), 50), 5, 40, {track: 3})]},
  {name: 'plains', why: 'high and wide: Gary\'s jet banking over the snowy plains (the other jet behind it)', keys: [K(R.plains, 'prop:jet', 'WS', azJ(yA(R.plains), -20), 34, 46, {track: 4})]},
  {name: 'spin', why: 'it departs into a flat spin; the camera follows it down, rolling', keys: [K(R.spin, 'prop:jet', 'FS', azJ(yA(R.spin), 30), 24, 42, {track: 2, roll: 6, roll1: -8})]},
  {name: 'tries', why: 'cockpit-locked: the world whirls behind Gary as he fights the controls', keys: [K(R.tries, 'prop:cockpit', 'MS', azJ(yA(R.tries), 75), 10, 42, {track: 1, push: 1.06, roll: -4, roll1: 5})]},
  {name: 'eject', why: 'from below: the canopy blows off, the seat rockets out (flash + kick), the camera tilts up after it', keys: [
    K(R.eject, 'prop:jet', 'FS', azJ(yA(R.eject), 20), -8, 48, {track: 2})]},
  // v2: v1 kept the camera on the jet, so the seat left the frame as a dot. Now: a side WS with the jet in the lower third
  // (the canopy goes at 17.05, the seat fires at 17.39 and rises through the frame), then a quick tilt up onto the seat.
  {name: 'eject_b', why: 'side on: the canopy blows off, the seat rockets up out of the jet; the camera tilts up after it', keys: [
    K(17.0, 'prop:jet', 'FS', 0, -14, 46, {track: 2, sy: -0.28}),
    K(17.62, ['prop:jet', 'prop:seat'], 'FS', 0, -14, 46, {move: 'dolly', lead: 0.08, dur: 0.45, track: 2})]},
  {name: 'twist', why: 'looking up: the canopy blooms open over Gary', keys: [K(R.twist, ['prop:chute', 'prop:gary'], 'FS', 30, -28, 46, {track: 3})]},
  {name: 'recover', why: 'over Gary\'s shoulder, down at his jet: it stops spinning; then beside it as it dives and levels off', keys: [
    K(R.recover, 'prop:jet', 'FS', azJ(yA(R.recover), -30), 52, 46, {track: 3}),
    K(21.83, 'prop:jet', 'FS', azJ(yA(21.83), 10), 8, 40, {move: 'pullpush', lead: 0.3, dur: 0.6, track: 3})]},
  {name: 'alone', why: 'a still camera: the empty jet flies away into the distance', keys: [K(R.alone, 'prop:jet', 'FS', azJ(yA(R.alone), 160), 6, 38, {pan: true})]},
  {name: 'radio', why: 'the other pilot on the radio; then Gary dangling under his canopy', keys: [
    K(R.radio, 'prop:jetB', 'FS', azJ(yB(R.radio), 55), 6, 38, {track: 0})]},
  {name: 'radio_b', why: 'v2 hard cut on "Gary,": Gary dangling under his canopy', keys: [K(25.91, ['prop:chute', 'prop:gary'], 'FS', 50, -8, 42, {track: 2})]},
  // ---- farm: the landing
  {name: 'glide', why: 'riding beside the empty jet as it glides down over the snowy farm', keys: [K(R.glide, 'prop:jet', 'FS', -35, 8, 42, {track: 3})]},
  {name: 'land', why: 'a low still camera beside the field: belly touchdown, snow spray', keys: [K(R.land, 'prop:jet', 'WS', -55, 4, 44, {pan: true})]},
  // v2: v1 stayed on the first tripod while the jet slid away from it, so the lens looked through the spray wake
  {name: 'land_b', why: 'side tripod: it slides past right to left, the spray trailing behind it', keys: [K(31.3, 'prop:jet', 'MS', -20, 5, 44, {pan: true})]},
  {name: 'damage', why: 'front quarter: it grinds to a stop, nose first, intact', keys: [K(R.damage, 'prop:jet', 'MCU', -25, 6, 40, {track: 6})]},
  {name: 'rehook', why: 'quiet beat on the nozzle', keys: [K(R.rehook, 'prop:nozzle', 'MCU', 120, 8, 40, {push: 1.08})]},
  {name: 'engine', why: 'low behind the tail: the idling engine blows a stream of snow across the field', keys: [K(R.engine, 'prop:nozzle', 'MS', 140, 5, 46, {push: 1.05})]},
  {name: 'sheriff', why: 'the sheriff on the radio by his car, the jet in the field behind him', keys: [K(R.sheriff, 'officer', 'MS', -24, 4, 40, {push: 1.04})]},
  {name: 'answer', why: 'close: "don\'t. just wait."', keys: [K(R.answer, 'officer', 'MCU', -16, 3, 38, {push: 1.06})]},
  {name: 'wait', why: 'time-lapse by jump cuts: he waits, and waits', keys: [K(R.wait, 'officer', 'FS', 35, 6, 44)]},
  {name: 'fuel', why: 'the nozzle glow dies, the snow settles: silence', keys: [K(R.fuel, 'prop:nozzle', 'MCU', 40, 10, 40, {push: 1.05})]},
  // ---- mountains
  {name: 'gary', why: 'Gary drifts down into a snowy clearing in the mountains; touches down', keys: [
    K(R.gary, 'prop:chute', 'WS', 20, 6, 44, {track: 8}), K(47.3, 'pt:-0.6,1.9,-5996,2.9', 'FS', 25, 6, 42, {move: 'arc', lead: 0.3, dur: 0.6})]},
  {name: 'rescue', why: 'locals arrive on snowmobiles, Gary waves (v2: a fixed frame on where they stop, they drive in)', keys: [
    K(R.rescue, 'pt:-4.3,0.9,-5995.3,2.6', 'FS', 80, 9, 42)]},
  // ---- after
  {name: 'repair', why: 'repaired, flying again over the clouds', keys: [K(R.repair, 'prop:jet', 'FS', -35, 8, 40, {track: 3})]},
  {name: 'museum', why: 'the same jet in a museum hall, visitors pointing', keys: [K(R.museum, ['prop:mjet', 'dandy', 'tyke'], 'FS', -10, 7, 44, {push: 1.04})]},
  {name: 'favorite', why: 'push in on the plaque', keys: [K(R.favorite, 'prop:plaque', 'MCU', 20, 10, 38, {push: 1.08})]},
  {name: 'nine', why: 'nine years later: the same jet on a flight line, Gary in the seat', keys: [
    K(R.nine, 'prop:bjet', 'FS', -55, 6, 42, {push: 1.04}), K(56.0, 'prop:bcockpit', 'MS', -45, 8, 40, {move: 'pullpush', lead: 0.3, dur: 0.6})]},
  {name: 'back', why: 'he looks at us and waves: he finally got back in it (rhymes with the empty cockpit at 0:02)', keys: [K(R.back, 'prop:bcockpit', 'MCU', -40, 10, 38, {push: 1.06})]},
];
export const KICKS: Kick[] = [{t: 17.39, a: 1.4, z: 0.015}, {t: 30.85, a: 1.8, z: 0.02}, {t: 44.45, a: 0.5, z: 0.005}];
export const WHIPS: Whip[] = [{t: R.dogfight, s: 1}];
export const FLASHES: Flash[] = [{t: 17.39, a: 0.8}];

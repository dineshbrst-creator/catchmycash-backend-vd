// 00 CAST SHEET camera: one locked wide on the two rows.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {};
export const TAKES: Take[] = [{name: 'intro', why: 'cast line-up', keys: [K(R.intro, ['owner', 'officer', 'fixer', 'tycoon'], 'FS', 0, 16, 44, {push: 1.0})]}];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];

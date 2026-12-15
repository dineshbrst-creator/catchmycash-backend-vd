// 00 CAST · fourthalphaprofile camera: one locked wide on the line-up.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../../../engine/camera/takes_api';
import {lineupCorners} from '../../../../engine/library/lineup';
import {SHOT_REAL as R} from './timeline';
import {CAST} from './stage';
export const PROPS: Props = {};
export const TAKES: Take[] = [{name: 'intro', why: 'main cast line-up', keys: [K(R.intro, lineupCorners(CAST), 'FS', 0, 16, 44, {push: 1.0})]}];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];

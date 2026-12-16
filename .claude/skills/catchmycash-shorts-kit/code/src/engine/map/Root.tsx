// MAP ENGINE: the Remotion root for map videos (a video folder whose KIND file says "map"). remotion.config.ts swaps
// src/Root.tsx for this file, so the composition ids stay "Video" (1080×1920) and "Preview" (540×960) and
// cloud_render.sh, sheet.py and the other tools work unchanged.
import {Composition} from 'remotion';
import {MapVideo, FPS} from './MapVideo';
import {END_REAL} from '@story/timeline';
const TOTAL = Math.round(END_REAL * FPS);
export const Root = () => (<>
  <Composition id="Video" component={MapVideo} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
  <Composition id="Preview" component={MapVideo} durationInFrames={TOTAL} fps={FPS} width={540} height={960} />
</>);

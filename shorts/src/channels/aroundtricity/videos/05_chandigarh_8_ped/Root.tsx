// The Remotion root of this reel (KIND = "edit": remotion.config.ts loads this file instead of the 3D engine's root).
// Compositions: Video / Preview with burned captions, VideoClean / PreviewClean without them..
import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {END} from './edit';
const C = (id: string, w: number, captions: boolean) => <Composition id={id} component={Reel} defaultProps={{captions}} durationInFrames={END} fps={30} width={w} height={(w * 16) / 9} />;
export const Root = () => <>{C('Video', 1080, true)}{C('Preview', 540, true)}{C('VideoClean', 1080, false)}{C('PreviewClean', 540, false)}</>;

// The Remotion root of this reel (KIND = "edit": remotion.config.ts loads this file instead of the 3D engine's root).
// Hook1 / Hook2: the drafts of the two hooks, cut out of the reel (540 x 960). Video / Preview: story + follow card (55 s). Video50 / Preview50: the story alone. ...Clean: without captions (the labels that say what a picture is stay).
import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {CARD_LEN, HOOK1, HOOK2, STORY} from './edit';
const C = (id: string, w: number, captions: boolean, card: boolean, from = 0, n = card ? STORY + CARD_LEN : STORY) => <Composition id={id} component={Reel} defaultProps={{captions, card, from}} durationInFrames={n} fps={30} width={w} height={(w * 16) / 9} />;
export const Root = () => <>{C('Hook1', 540, true, false, HOOK1[0], HOOK1[1])}{C('Hook2', 540, true, false, HOOK2[0], HOOK2[1])}{C('Video', 1080, true, true)}{C('Preview', 540, true, true)}{C('VideoClean', 1080, false, true)}{C('PreviewClean', 540, false, true)}{C('Video50', 1080, true, false)}{C('Preview50', 540, true, false)}{C('Video50Clean', 1080, false, false)}{C('Preview50Clean', 540, false, false)}</>;

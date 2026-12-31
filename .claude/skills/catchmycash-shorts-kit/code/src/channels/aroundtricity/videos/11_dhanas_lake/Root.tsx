// The Remotion root of this reel (KIND = "edit": remotion.config.ts loads this file instead of the 3D engine's root).
// Hook1 / Hook2: the drafts of the two hooks, cut out of the reel (540 x 960). Video / Preview: story + follow scene (60 s). VideoStory / PreviewStory: the story alone (54.7 s). ...Clean: without captions (the labels that say what a picture is stay).
import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {CARD_LEN, HOOK1, HOOK2, STORY} from './edit';
const C = (id: string, w: number, captions: boolean, card: boolean, from = 0, n = card ? STORY + CARD_LEN : STORY) => <Composition id={id} component={Reel} defaultProps={{captions, card, from}} durationInFrames={n} fps={30} width={w} height={(w * 16) / 9} />;
export const Root = () => <>{C('Hook1', 540, true, false, HOOK1[0], HOOK1[1])}{C('Hook2', 540, true, false, HOOK2[0], HOOK2[1])}{C('Video', 1080, true, true)}{C('Preview', 540, true, true)}{C('VideoClean', 1080, false, true)}{C('PreviewClean', 540, false, true)}{C('VideoStory', 1080, true, false)}{C('PreviewStory', 540, true, false)}{C('VideoStoryClean', 1080, false, false)}{C('PreviewStoryClean', 540, false, false)}</>;

// The Remotion root of this reel (KIND = "edit": remotion.config.ts loads this file instead of the 3D engine's root).
// Hook1 / Hook2: the drafts of the two hooks, cut out of the reel (540 x 960). Video / Preview: story + follow scene (60 s). VideoStory / PreviewStory: the story alone (54.7 s). ...Clean: without captions (the labels that say what a picture is stay).
import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {CARD_LEN, HOOK1, HOOK2, STORY} from './edit';
import {LEN as SHORT} from './v2/edit';
import {Short} from './v2/Short';
const C = (id: string, w: number, captions: boolean, card: boolean, from = 0, n = card ? STORY + CARD_LEN : STORY) => <Composition id={id} component={Reel} defaultProps={{captions, card, from}} durationInFrames={n} fps={30} width={w} height={(w * 16) / 9} />;
// Short / ShortClean: the short version "Raaz" (v2/, 35.2 s, PUBLIC_DIR=public/ges/dhanas_v2); ...Preview: half size
const S = (id: string, w: number, captions: boolean) => <Composition id={id} component={Short} defaultProps={{captions}} durationInFrames={SHORT} fps={30} width={w} height={(w * 16) / 9} />;
export const Root = () => <>{S('Short', 1080, true)}{S('ShortClean', 1080, false)}{S('ShortPreview', 540, true)}{C('Hook1', 540, true, false, HOOK1[0], HOOK1[1])}{C('Hook2', 540, true, false, HOOK2[0], HOOK2[1])}{C('Video', 1080, true, true)}{C('Preview', 540, true, true)}{C('VideoClean', 1080, false, true)}{C('PreviewClean', 540, false, true)}{C('VideoStory', 1080, true, false)}{C('PreviewStory', 540, true, false)}{C('VideoStoryClean', 1080, false, false)}{C('PreviewStoryClean', 540, false, false)}</>;

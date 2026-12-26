// The Remotion root of this reel (KIND = "edit": remotion.config.ts loads this file instead of the 3D engine's root).
// Video / Preview: story + follow card (63 s). Video58 / Preview58: the kit's exact 1,740 frames. ...Clean: without captions (the labels that say what a picture is stay).
import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {CARD_LEN, STORY} from './edit';
const C = (id: string, w: number, captions: boolean, card: boolean) => <Composition id={id} component={Reel} defaultProps={{captions, card}} durationInFrames={card ? STORY + CARD_LEN : STORY} fps={30} width={w} height={(w * 16) / 9} />;
export const Root = () => <>{C('Video', 1080, true, true)}{C('Preview', 540, true, true)}{C('VideoClean', 1080, false, true)}{C('PreviewClean', 540, false, true)}{C('Video58', 1080, true, false)}{C('Preview58', 540, true, false)}{C('Video58Clean', 1080, false, false)}{C('Preview58Clean', 540, false, false)}</>;

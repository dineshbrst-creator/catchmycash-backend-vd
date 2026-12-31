// The Remotion root of this reel (KIND = "edit": remotion.config.ts loads this file instead of the 3D engine's root).
// Video / Preview: story + follow card (55 s). Video50 / Preview50: the kit's exact 1,500 frames. ...Clean: without captions (the labels that say what a picture is stay).
import React from 'react';
import {Composition, Still} from 'remotion';
import {Cover, Reel} from './Reel';
import {CARD_LEN, STORY} from './edit';
const C = (id: string, w: number, captions: boolean, card: boolean) => <Composition id={id} component={Reel} defaultProps={{captions, card}} durationInFrames={card ? STORY + CARD_LEN : STORY} fps={30} width={w} height={(w * 16) / 9} />;
export const Root = () => <>{C('Video', 1080, true, true)}{C('Preview', 540, true, true)}{C('VideoClean', 1080, false, true)}{C('PreviewClean', 540, false, true)}{C('Video50', 1080, true, false)}{C('Preview50', 540, true, false)}{C('Video50Clean', 1080, false, false)}{C('Preview50Clean', 540, false, false)}<Still id="Cover" component={Cover} width={1080} height={1920} /></>;

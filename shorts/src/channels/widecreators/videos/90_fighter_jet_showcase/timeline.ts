// 90 FIGHTER JET SHOWCASE timeline: no narration (an object demo). Shots: apron, canopy, takeoff, climb.
export const FPS = 30;
export const OLD_TOTAL = 360;
export const WORDS: [string, number, number][] = [['Ready', 0.2, 0.6], ['to', 0.6, 0.7], ['fly!', 0.7, 1.1]];
export const CAPS: [number, number][] = [];
export const SHOT_START: Record<string, number> = {apron: 0, canopy: 102, takeoff: 174, climb: 282};   // frames
export const SHOT_REAL: Record<string, number> = {apron: 0, canopy: 3.4, takeoff: 5.8, climb: 9.4};   // seconds
export const WORDS_REAL = WORDS;
export const END_REAL = 12.0;
export const VOICE_END = 12.0;
export const WARP: [number, number][] = [[0, 0], [12, 12]];
export const warp = (t: number) => t;

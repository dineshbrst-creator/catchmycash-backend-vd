// 04 HIMACHAL SHOWCASE timeline: no narration (a kit demo). Shots: street, momo, river, temple.
export const FPS = 30;
export const OLD_TOTAL = 360;
export const WORDS: [string, number, number][] = [['Momos', 0.2, 0.6], ['time!', 0.6, 1.0]];
export const CAPS: [number, number][] = [];
export const SHOT_START: Record<string, number> = {street: 0, momo: 102, river: 192, temple: 282};   // frames
export const SHOT_REAL: Record<string, number> = {street: 0, momo: 3.4, river: 6.4, temple: 9.4};   // seconds
export const WORDS_REAL = WORDS;
export const END_REAL = 12.0;
export const VOICE_END = 12.0;
export const WARP: [number, number][] = [[0, 0], [12, 12]];
export const warp = (t: number) => t;

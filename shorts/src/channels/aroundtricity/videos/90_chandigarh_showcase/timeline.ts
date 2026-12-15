// 90 CHANDIGARH SHOWCASE timeline: no narration (a kit demo). Shots: plaza, chai, arcade, chowk.
export const FPS = 30;
export const OLD_TOTAL = 360;
export const WORDS: [string, number, number][] = [['Chai', 0.2, 0.5], ['time!', 0.5, 0.9]];
export const CAPS: [number, number][] = [];
export const SHOT_START: Record<string, number> = {plaza: 0, chai: 96, arcade: 186, chowk: 270};   // frames
export const SHOT_REAL: Record<string, number> = {plaza: 0, chai: 3.2, arcade: 6.2, chowk: 9.0};   // seconds
export const WORDS_REAL = WORDS;
export const END_REAL = 12.0;
export const VOICE_END = 12.0;
export const WARP: [number, number][] = [[0, 0], [12, 12]];
export const warp = (t: number) => t;

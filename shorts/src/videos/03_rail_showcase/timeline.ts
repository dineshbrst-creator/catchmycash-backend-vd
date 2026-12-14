// 03 RAIL SHOWCASE timeline: no narration (a kit demo). Shots: arrive, wheels, loco, coach.
export const FPS = 30;
export const OLD_TOTAL = 315;
export const WORDS: [string, number, number][] = [['All', 0.2, 0.4], ['aboard!', 0.4, 0.9]];
export const CAPS: [number, number][] = [];
export const SHOT_START: Record<string, number> = {arrive: 0, wheels: 108, loco: 180, coach: 249};   // frames
export const SHOT_REAL: Record<string, number> = {arrive: 0, wheels: 3.6, loco: 6.0, coach: 8.3};   // seconds
export const WORDS_REAL = WORDS;
export const END_REAL = 10.5;
export const VOICE_END = 10.5;
export const WARP: [number, number][] = [[0, 0], [10.5, 10.5]];
export const warp = (t: number) => t;

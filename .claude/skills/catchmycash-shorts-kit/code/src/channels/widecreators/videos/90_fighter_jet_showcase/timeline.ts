// 90 FIGHTER JET SHOWCASE v2 timeline: no narration (an object demo). Golden hour.
// Shots: apron (pilot waves), canopy (closes), ignite (afterburner lights), roll (take-off run), flyby (lift-off over the camera),
// climb (chase with vapour trails, bank into the sunset).
export const FPS = 30;
export const OLD_TOTAL = 402;
export const WORDS: [string, number, number][] = [['Ready', 0.2, 0.6], ['to', 0.6, 0.7], ['fly!', 0.7, 1.1]];
export const CAPS: [number, number][] = [];
export const SHOT_START: Record<string, number> = {apron: 0, canopy: 90, ignite: 144, roll: 192, flyby: 258, climb: 318};   // frames
export const SHOT_REAL: Record<string, number> = {apron: 0, canopy: 3.0, ignite: 4.8, roll: 6.4, flyby: 8.6, climb: 10.6};  // seconds
export const WORDS_REAL = WORDS;
export const END_REAL = 13.4;
export const VOICE_END = 13.4;
export const WARP: [number, number][] = [[0, 0], [13.4, 13.4]];
export const warp = (t: number) => t;

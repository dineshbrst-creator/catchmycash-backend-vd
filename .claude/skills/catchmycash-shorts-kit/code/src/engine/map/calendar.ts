// MAP ENGINE: the clock of the `calendar` item (C3.4). Where the hand is, whose half it reads, and when the owner changes.
// Pure (no React), so the picture (extras.tsx CalendarC) and the sound cues (scripts/map_cues.ts) use the same times.
// Positions are in months from 1 January (1 = 1 Feb, 7 = 1 Aug, 13 = 1 Feb of the next year); the hand turns clockwise.
export type Hand = [number, number][];   // [video time s, position]
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const easeHand = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
export const handAt = (hand: Hand, t: number) => {
  if (t <= hand[0][0]) return hand[0][1];
  for (let i = 1; i < hand.length; i++) if (t <= hand[i][0]) {
    const [t0, p0] = hand[i - 1], [t1, p1] = hand[i];
    return p0 + (p1 - p0) * easeHand(clamp01((t - t0) / Math.max(1e-6, t1 - t0)));
  }
  return hand[hand.length - 1][1];
};
// The position the owner is read from, kept 0.02 month inside a half: a moving hand reads the half it is in, never the end
// it leaves or reaches; a resting hand reads the half it came from, or, before its first move, the half it goes into.
// (C3.4 v2 read `pos − 0.02` and shrank the flag only while moving: the flag jumped when the hand started or stopped.)
export const ownerPos = (hand: Hand, t: number) => {
  let i = 0;
  while (i < hand.length - 1 && t >= hand[i + 1][0]) i++;   // segment i: hand[i] → hand[i + 1]
  const [t0, p0] = hand[i], next = hand[i + 1];
  if (next && t > t0 && next[1] !== p0) {
    const lo = Math.min(p0, next[1]) + 0.02, hi = Math.max(p0, next[1]) - 0.02;
    return Math.min(hi, Math.max(lo, handAt(hand, t)));
  }
  for (let j = i; j > 0; j--) if (hand[j][1] !== hand[j - 1][1]) return hand[j][1] - 0.02 * Math.sign(hand[j][1] - hand[j - 1][1]);
  for (let j = 1; j < hand.length; j++) if (hand[j][1] !== hand[j - 1][1]) return hand[j - 1][1] + 0.02 * Math.sign(hand[j][1] - hand[j - 1][1]);
  return p0;
};
// true while the first owner (`a`, the half from `s0` of length `half`) holds the hand
export const ownerA = (hand: Hand, t: number, s0: number, half: number) => ((((ownerPos(hand, t) - s0) % 12) + 12) % 12) < half;
// The frame times at which the owner changes (the first frame with the new owner), on the video's frame grid.
export const ownerSwaps = (hand: Hand, s0: number, half: number, fps = 30) => {
  const out: number[] = [], f0 = Math.floor((hand[0][0] - 0.5) * fps), f1 = Math.ceil((hand[hand.length - 1][0] + 0.5) * fps);
  let prev = ownerA(hand, f0 / fps, s0, half);
  for (let f = f0 + 1; f <= f1; f++) { const o = ownerA(hand, f / fps, s0, half); if (o !== prev) out.push(f / fps); prev = o; }
  return out;
};
// The hub flag's size, 0…1: it shrinks into each change of owner and grows back with the new flag (`w` s each way).
export const flipAt = (swaps: number[], t: number, fps = 30, w = 0.22) =>
  swaps.reduce((m, s) => { const u = clamp01(Math.abs(t - (s - 0.5 / fps)) / w); return Math.min(m, u * u * (3 - 2 * u)); }, 1);

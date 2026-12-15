/**
 * Syllable-level lyric synchronization helpers (seconds on the song timeline).
 *
 * Rules:
 * - Every word/syllable timestamp MUST match its exact vocal onset in `public/audio.mp3` (zero early text!).
 * - For held/sustained notes, use `stretch(char, startSec, endSec, count)` with ~0.10-0.12s per char
 *   so elongated vowels ("hatimuuuuu", "cintamuuuuuuuuu") flow smoothly at constant velocity.
 */
export type Syllable = readonly [text: string, sec: number];

export const FPS = 60;

/** Generate evenly spaced stretched vowel syllables across [startSec, endSec]. */
export const stretch = (
  char: string,
  startSec: number,
  endSec: number,
  count: number
): Syllable[] => {
  if (count <= 1) return [[char, startSec]];
  const step = (endSec - startSec) / (count - 1);
  return Array.from({ length: count }, (_, i) => [
    char,
    Number((startSec + i * step).toFixed(3)),
  ]);
};

export const syllableText = (syls: readonly Syllable[]): string =>
  syls.map(([t]) => t).join('');

/** Per-character start frames, local to a scene starting at `sceneFrom`. */
export const syllableCharFrames = (
  syls: readonly Syllable[],
  sceneFrom: number,
  intraGapFrames = 2.6
): number[] => {
  const out: number[] = [];
  syls.forEach(([text, sec]) => {
    const base = sec * FPS - sceneFrom;
    Array.from(text).forEach((_, i) => out.push(base + i * intraGapFrames));
  });
  return out;
};

/** Local frame at which a word (first syllable) starts. */
export const wordStartFrame = (
  syls: readonly Syllable[],
  sceneFrom: number
): number => Math.round(syls[0][1] * FPS - sceneFrom);

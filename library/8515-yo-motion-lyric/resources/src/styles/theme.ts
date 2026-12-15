import { continueRender, delayRender, Easing, staticFile } from 'remotion';
import timing from '../data/timing.json';

/**
 * Loads bundled local woff2 fonts from `public/fonts/` (instant, offline-safe,
 * zero Google Fonts delayRender timeouts). Customize or add additional local fonts
 * in `public/fonts/` whenever a song calls for a different typographic voice.
 */
if (typeof document !== 'undefined' && typeof FontFace !== 'undefined') {
  const handle = delayRender('Loading bundled local fonts');
  Promise.all([
    new FontFace('InterLocal', `url(${staticFile('fonts/Inter.woff2')}) format('woff2')`, {
      style: 'normal',
      weight: '100 900',
    })
      .load()
      .then((f) => document.fonts.add(f)),
    new FontFace(
      'PlusJakartaLocal',
      `url(${staticFile('fonts/PlusJakartaSans.woff2')}) format('woff2')`,
      { style: 'normal', weight: '200 800' }
    )
      .load()
      .then((f) => document.fonts.add(f)),
    new FontFace(
      'InstrumentSerifLocal',
      `url(${staticFile('fonts/InstrumentSerif-Italic.woff2')}) format('woff2')`,
      { style: 'italic', weight: '400' }
    )
      .load()
      .then((f) => document.fonts.add(f)),
  ])
    .catch(() => {
      // Gracefully fall back to system UI fonts if custom font files were removed
    })
    .finally(() => continueRender(handle));
}

export const FONTS = {
  sans: '"InterLocal", "Segoe UI", system-ui, sans-serif',
  display: '"PlusJakartaLocal", "InterLocal", "Segoe UI", sans-serif',
  serif: '"InstrumentSerifLocal", Georgia, serif',
} as const;

export const FPS = 60;

/** Driven dynamically by `timing.durationInSeconds` so ANY song length works seamlessly. */
export const TOTAL_FRAMES = Math.max(60, Math.round(timing.durationInSeconds * FPS));

export const VIDEO_CONFIG = {
  width: 1080,
  height: 1350, // 4:5 vertical social-media feed (switch to 1080x1920 for 9:16 Reels/TikTok if requested)
  fps: FPS,
  durationInFrames: TOTAL_FRAMES,
} as const;

/** Replace with a custom 3-4 color palette tailored to the current song's mood & lyrics. */
export const COLORS = {
  offWhite: '#F4F7FA',
  iceBlue: '#D8E8F8',
  deepCharcoal: '#0F1115',
  crimsonAlert: '#E11D48',
  glassBg: 'rgba(244, 247, 250, 0.72)',
  glassBorder: 'rgba(15, 17, 21, 0.08)',
  textMuted: 'rgba(15, 17, 21, 0.56)',
} as const;

export const EXPO_OUT = Easing.bezier(0.16, 1, 0.3, 1);

export interface SceneWindow {
  id: string;
  from: number;
  durationInFrames: number;
}

/**
 * Flexible timeline builder for songs of ANY duration.
 * Pass ordered scene breakpoints in seconds (starting at 0).
 * The final scene automatically extends to `totalFrames` so there are ZERO blank frames.
 */
export const buildSceneTimeline = (
  entries: readonly { id: string; startSec: number }[],
  totalFrames: number = TOTAL_FRAMES
): Record<string, SceneWindow> => {
  const out: Record<string, SceneWindow> = {};
  for (let i = 0; i < entries.length; i++) {
    const from =
      i === 0
        ? 0
        : Math.min(totalFrames - 1, Math.max(0, Math.round(entries[i].startSec * FPS)));
    const nextFrom =
      i < entries.length - 1
        ? Math.min(totalFrames, Math.max(from + 1, Math.round(entries[i + 1].startSec * FPS)))
        : totalFrames;
    out[entries[i].id] = {
      id: entries[i].id,
      from,
      durationInFrames: Math.max(1, nextFrom - from),
    };
  }
  return out;
};

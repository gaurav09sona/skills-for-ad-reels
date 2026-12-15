// Fixed design grid and safe zones. All drawing happens on a 380 x 676 grid (9:16)
// that is scaled uniformly to the output size.
export const GW = 380;
export const GH = 676;

// Safe area in grid units. At 1080x1920 (scale 2.84) this is about 68 px at the
// sides, 256 px at the top and 341 px at the bottom, which keeps content clear of
// the usual Reels / Shorts / TikTok interface overlays. Verify against the
// platform's current guide before publishing.
export const SAFE = { left: 24, right: 356, top: 90, bottom: 556 };

// Content region for scenes (above the caption pill and the disclaimer line).
export const CONTENT = { x: 26, y: 132, w: 328, h: 336 };

// Caption pill.
export const CAP = { x: 44, y: 490, w: 292, h: 62, maxText: 262, maxLines: 2, minSize: 11 };

export const DEFAULT_THEME = {
  bg: '#0E1A2B',
  ink: '#FFFFFF',
  dim: '#8EA2BC',
  accent: '#FFB020',
  good: '#2DBE7E',
  bad: '#E5484D',
  logo: 'assets/logo.png',
  logoPosition: 'top-right',
  font: 'Poppins, PoppinsDev, "Helvetica Neue", Arial, sans-serif',
  fontFiles: [],
};

export const DEFAULT_VIDEO = { width: 1080, height: 1920, fps: 30, tail: 1.2 };
export const DEFAULT_SYNC = { lead: 0.4, gap: 0.35, wps: 2.4, musicVolume: 0.18, loudness: -14 };

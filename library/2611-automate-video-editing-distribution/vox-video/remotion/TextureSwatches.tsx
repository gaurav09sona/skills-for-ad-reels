import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Surface } from './layers/Surface';
import { COLORS, FONTS } from './vox-theme';
import type { SurfaceTexture } from './textures';

/**
 * Stock comparison sheet — the tool for picking a surface (§2: "source textures
 * intentionally, like a chef picking the right ingredient").
 *
 * Identical content on every panel so the only variable is the stock. Render one
 * still and look at it at 100% — several stocks are deliberately subtle and
 * vanish in a downscaled contact sheet, which is exactly how you end up shipping
 * something indistinguishable from a flat fill.
 *
 * Pass `scanSrc` to drop YOUR sheet into the last panel and judge it against the
 * procedural set. Without it the sheet shows the six procedural stocks only, so
 * this renders on a fresh clone with no assets.
 *
 * Register at 1920×1080, 1 frame, then:
 *   npx remotion still TextureSwatches out/stocks.png
 */

type Panel = {
  id: string;
  label: string;
  texture: SurfaceTexture | 'scan' | 'none';
  strength?: number;
  src?: string;
  scanGrade?: string;
};

export const TextureSwatches: React.FC<{
  /** a staticFile() path to your own sheet, to compare against the set */
  scanSrc?: string;
  scanStrength?: number;
  scanGrade?: string;
}> = ({ scanSrc, scanStrength = 0.62, scanGrade }) => {
  const panels: Panel[] = [
    { id: 'none', label: 'none — flat', texture: 'none' },
    { id: 'fibre', label: 'fibre', texture: 'fibre' },
    { id: 'laid', label: 'laid + chain', texture: 'laid', strength: 0.1 },
    { id: 'kraft', label: 'kraft', texture: 'kraft', strength: 0.14 },
    { id: 'canvas', label: 'canvas weave', texture: 'canvas', strength: 0.1 },
    { id: 'mottle', label: 'mottle', texture: 'mottle', strength: 0.5 },
    { id: 'crumple', label: 'crumple', texture: 'crumple', strength: 0.45 },
  ];
  if (scanSrc) {
    panels.push({
      id: 'scan',
      label: 'scan — yours',
      texture: 'scan',
      src: scanSrc,
      strength: scanStrength,
      scanGrade,
    });
  }

  const cols = 4;
  const W = 1920 / cols;
  const H = 1080 / Math.ceil(panels.length / cols);

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.ink }}>
      {panels.map((p, i) => (
        <div
          key={p.id}
          style={{
            position: 'absolute',
            left: (i % cols) * W,
            top: Math.floor(i / cols) * H,
            width: W,
            height: H,
            overflow: 'hidden',
          }}
        >
          <Surface
            texture={p.texture}
            strength={p.strength}
            src={p.src}
            scanGrade={p.scanGrade}
            seed={7}
          />

          {/* the same content on every panel — a stock is judged by what sits
              on it, not on its own */}
          <div
            style={{
              position: 'absolute',
              left: 34,
              top: H * 0.28,
              color: COLORS.ink,
              fontFamily: FONTS.sans,
              fontWeight: FONTS.sansWeight,
              fontSize: 58,
              letterSpacing: '-0.01em',
            }}
          >
            74 times
          </div>
          <div
            style={{
              position: 'absolute',
              left: 36,
              top: H * 0.53,
              width: W - 72,
              height: 3,
              backgroundColor: COLORS.accentYellow,
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: 36,
              top: H * 0.58,
              color: COLORS.inkSoft,
              fontFamily: FONTS.mono,
              fontWeight: FONTS.monoWeight,
              fontSize: 17,
            }}
          >
            Source: benchmark table, July 2026
          </div>
          <div
            style={{
              position: 'absolute',
              left: 36,
              bottom: 28,
              color: COLORS.ink,
              fontFamily: FONTS.mono,
              fontWeight: FONTS.monoWeight,
              fontSize: 19,
              letterSpacing: '0.06em',
            }}
          >
            {p.label.toUpperCase()}
          </div>
        </div>
      ))}
    </AbsoluteFill>
  );
};

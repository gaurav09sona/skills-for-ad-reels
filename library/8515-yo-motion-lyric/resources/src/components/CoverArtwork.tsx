import React, { useState } from 'react';
import { staticFile } from 'remotion';
import { COLORS, FONTS } from '../styles/theme';

/**
 * Reusable album cover component.
 * - Automatically renders `public/cover.jpg` when present.
 * - Falls back gracefully to a clean twilight procedural orb cover.
 * - When `title` is omitted/null (e.g. unrecognized remix, mashup, or unreleased track),
 *   renders a clean text-free glowing orb with zero placeholder text.
 */
export const CoverArtwork: React.FC<{
  title?: string | null;
  accentColor?: string;
  style?: React.CSSProperties;
  borderRadius?: number;
}> = ({
  title = null,
  accentColor = COLORS.crimsonAlert,
  style,
  borderRadius = 24,
}) => {
  const [imgMissing, setImgMissing] = useState(false);

  return (
    <div
      style={{
        position: 'relative',
        overflow: 'hidden',
        borderRadius,
        background:
          'radial-gradient(110% 90% at 25% 20%, #334155 0%, #1E293B 45%, #0F172A 100%)',
        ...style,
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(70% 70% at 78% 72%, rgba(225, 29, 72, 0.42) 0%, rgba(225, 29, 72, 0) 70%), radial-gradient(65% 65% at 22% 24%, rgba(56, 189, 248, 0.32) 0%, rgba(56, 189, 248, 0) 68%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 18,
          padding: 32,
        }}
      >
        <div
          style={{
            width: '44%',
            aspectRatio: '1',
            borderRadius: '50%',
            border: '2px solid rgba(255, 255, 255, 0.28)',
            background:
              'linear-gradient(135deg, rgba(255,255,255,0.16) 0%, rgba(255,255,255,0.03) 100%)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 20px 50px rgba(0, 0, 0, 0.35)',
          }}
        >
          <div
            style={{
              width: '36%',
              height: '36%',
              borderRadius: '50%',
              backgroundColor: accentColor,
              boxShadow: `0 0 28px ${accentColor}`,
            }}
          />
        </div>
        {title && (
          <span
            style={{
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontSize: 36,
              color: 'rgba(244, 247, 250, 0.9)',
              letterSpacing: '-0.02em',
              textAlign: 'center',
            }}
          >
            {title}
          </span>
        )}
      </div>

      <img
        src={staticFile('cover.jpg')}
        alt={title ?? 'Album cover'}
        onError={() => setImgMissing(true)}
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          display: imgMissing ? 'none' : 'block',
        }}
      />
    </div>
  );
};

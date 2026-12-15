import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Surface } from './layers/Surface';
import { Finish } from './layers/Finish';

/**
 * The frame stack (§0b): five layers, five grammars, painted bottom to top.
 *
 *   1 Surface  — warm off-white + paper texture (this component)
 *   2 Evidence — <Evidence> children: photos/documents/charts, physical grammar
 *   3 Gesture  — <MarkerCircle>/<HighlighterSwipe> children: accent draw-ons
 *   4 Voice    — <Voice> children: set type, orthogonal, lands last
 *   5 Finish   — grain + vignette + ambient drift + gate weave (this component)
 *
 * Wrap every scene in <VoxFrame> so no scene ships without the pass (§12).
 * The layers never mix: type doesn't get paper shadows, photos don't pop like
 * UI, hand marks are never perfectly straight. Enforce via the child components,
 * not by hand-styling divs in scene files.
 */
export const VoxFrame: React.FC<{
  children: React.ReactNode;
  surfaceColor?: string;
  /** stock for layer 1 — see Surface. One per piece (§0 "one system"). */
  surfaceTexture?: React.ComponentProps<typeof Surface>['texture'];
  /** required when surfaceTexture="scan" — a staticFile() path */
  surfaceSrc?: string;
  surfaceStrength?: number;
  surfaceSeed?: number;
  surfaceScanGrade?: string;
  grain?: number;
  vignette?: number;
  gateWeave?: boolean;
  /** weave amplitude in px — see Finish */
  weaveAmp?: number;
  /** frames between weave re-seeds — see Finish */
  weavePeriod?: number;
  /** exposure flicker amplitude — see Finish */
  flickerAmp?: number;
  /** radial chromatic aberration — see Finish */
  ca?: number;
  /** film dust density — see Finish */
  dust?: number;
  drift?: boolean;
  seed?: number;
}> = ({
  children, surfaceColor, surfaceTexture, surfaceSrc, surfaceStrength,
  surfaceSeed, surfaceScanGrade,
  grain, vignette, gateWeave,
  weaveAmp, weavePeriod, flickerAmp, ca, dust, drift, seed,
}) => {
  return (
    <AbsoluteFill>
      <Finish
        grain={grain}
        vignette={vignette}
        gateWeave={gateWeave}
        weaveAmp={weaveAmp}
        weavePeriod={weavePeriod}
        flickerAmp={flickerAmp}
        ca={ca}
        dust={dust}
        drift={drift}
        seed={seed}
      >
        <Surface
          color={surfaceColor}
          texture={surfaceTexture}
          src={surfaceSrc}
          strength={surfaceStrength}
          seed={surfaceSeed}
          scanGrade={surfaceScanGrade}
        />
        <AbsoluteFill>{children}</AbsoluteFill>
      </Finish>
    </AbsoluteFill>
  );
};

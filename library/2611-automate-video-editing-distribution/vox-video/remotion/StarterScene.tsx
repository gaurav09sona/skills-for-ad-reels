import React from 'react';
import { AbsoluteFill } from 'remotion';
import { VoxFrame } from './VoxFrame';
import { Staged } from './layers/Staged';
import { Voice } from './layers/Voice';
import { Callout } from './components/Callout';
import { MarkerCircle } from './components/MarkerCircle';
import { VoxBarChart } from './components/VoxBarChart';
import { VoxMap } from './components/VoxMap';

/**
 * Starter scene — renders on a fresh clone with ZERO assets.
 *
 * Nothing here loads a file. The map comes from `world-atlas` (an npm package,
 * no API key), the chart from an array, the stock is procedural, and the type
 * and markup are drawn. That is the premise of the whole skill: the visual that
 * explains a thing usually does not exist yet, so you draw it — and a piece
 * built that way is on-brand by construction and tweakable to the pixel.
 *
 * It is also the default assembly demonstrated: ONE page, no camera moves,
 * objects arriving and leaving via <Staged>. Read it as the template.
 *
 * Register it with fps 30, 1920×1080, 280 frames, then:
 *   npx remotion render StarterScene out/check.mp4
 *
 * If that renders, your install is correct. Then delete this file and build
 * something with receipts in it.
 */

const DATA = [
  { label: 'Series A', value: 1760 },
  { label: 'Series B', value: 1668, accent: true },
  { label: 'Series C', value: 1600 },
  { label: 'Series D', value: 1494 },
];

export const StarterScene: React.FC = () => (
  <VoxFrame
    seed={19}
    // procedural stock — no texture file needed. Swap to texture="scan" once
    // you have a real sheet (see SKILL.md "Surface stocks").
    surfaceTexture="mottle"
    surfaceStrength={0.5}
    weaveAmp={1.1}
    weavePeriod={11}
    flickerAmp={0.011}
    ca={0.0022}
    dust={0.5}
  >
    <AbsoluteFill>
      <Staged x={120} y={92} enterAt={2} from="bottom" travel={24} exitAt={244} exitTo="top">
        <Voice register="mono" x={0} y={0} size={26} maxWidth={900}>
          STARTER SCENE · NO ASSETS REQUIRED
        </Voice>
      </Staged>

      {/* ---- geography, from free geo data ---------------------------- */}
      <Staged x={0} y={0} enterAt={8} from="bottom" travel={40} exitAt={120} exitTo="left">
        <div style={{ width: 1920, height: 1080 }}>
          <VoxMap
            width={1920}
            height={1080}
            fitTo={['China', 'United States of America']}
            rotate={[-170, 0]}
            highlight={['China']}
            markers={[{ at: [116.4, 39.9], label: 'Beijing', enterAt: 38 }]}
            routes={[{ from: [-122.4, 37.8], to: [116.4, 39.9], enterAt: 52, dashed: true }]}
            enterAt={0}
          />
        </div>
      </Staged>

      {/* ---- data, from an array -------------------------------------- */}
      <Staged x={200} y={280} enterAt={120} from="bottom" travel={40}>
        <VoxBarChart
          data={DATA}
          x={0}
          y={0}
          width={1520}
          enterAt={12}
          title="Illustrative series"
          source="Source: replace with a real one"
        />
      </Staged>

      {/* the hand: circle the row, then say what it MEANS (§7, §8b) */}
      <MarkerCircle cx={760} cy={428} rx={300} ry={34} enterAt={172} strokeWidth={6} />
      <Callout
        from={{ x: 1120, y: 800 }}
        to={{ x: 900, y: 470 }}
        text="This is the one that matters."
        enterAt={188}
        size={33}
        maxWidth={420}
      />

      <Staged x={200} y={860} enterAt={232} from="bottom" travel={34}>
        <Voice register="sans" x={0} y={0} size={80} maxWidth={1400}>
          And that's the argument.
        </Voice>
      </Staged>
    </AbsoluteFill>
  </VoxFrame>
);

export const STARTER_FRAMES = 280;

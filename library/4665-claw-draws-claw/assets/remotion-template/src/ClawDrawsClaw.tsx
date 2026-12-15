import React from "react";
import {
  TransitionSeries,
  linearTiming,
} from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { VisionScene, calcVisionFrames } from "./VisionScene";
import { ArtScene } from "./ArtScene";
import { FadeToBlack } from "./FadeToBlack";

// Fixed frame constants — art contract is sacred
const ART_FRAMES = 3600; // 60 seconds — the main art
const FADE_IN_FRAMES = 90; // 1.5 seconds — fade from vision to art
const FADE_OUT_FRAMES = 60; // 1 second — fade from art to black
const BLACK_FRAMES = 180; // 3 seconds — hold black for clean loop

/** Calculate total video duration from vision text. */
export function calcTotalFrames(s1: string, s2: string, artistName: string, date: string): number {
  const byline = `— ${artistName}, ${date}`;
  const visionFrames = calcVisionFrames(s1.length, s2.length, byline.length);
  return visionFrames + ART_FRAMES + BLACK_FRAMES - FADE_IN_FRAMES - FADE_OUT_FRAMES;
}

interface ClawDrawsClawProps {
  visionSentence1: string;
  visionSentence2: string;
  artistName: string;
  date: string;
}

export const ClawDrawsClaw: React.FC<ClawDrawsClawProps> = ({
  visionSentence1,
  visionSentence2,
  artistName,
  date,
}) => {
  const byline = `— ${artistName}, ${date}`;
  const visionFrames = calcVisionFrames(
    visionSentence1.length,
    visionSentence2.length,
    byline.length
  );

  return (
    <TransitionSeries>
      <TransitionSeries.Sequence durationInFrames={visionFrames}>
        <VisionScene
          sentence1={visionSentence1}
          sentence2={visionSentence2}
          artistName={artistName}
          date={date}
        />
      </TransitionSeries.Sequence>

      <TransitionSeries.Transition
        presentation={fade()}
        timing={linearTiming({ durationInFrames: FADE_IN_FRAMES })}
      />

      <TransitionSeries.Sequence durationInFrames={ART_FRAMES}>
        <ArtScene />
      </TransitionSeries.Sequence>

      <TransitionSeries.Transition
        presentation={fade()}
        timing={linearTiming({ durationInFrames: FADE_OUT_FRAMES })}
      />

      <TransitionSeries.Sequence durationInFrames={BLACK_FRAMES}>
        <FadeToBlack />
      </TransitionSeries.Sequence>
    </TransitionSeries>
  );
};

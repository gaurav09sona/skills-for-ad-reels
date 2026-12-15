import React from "react";
import { Composition } from "remotion";
import { z } from "zod";
import { ClawDrawsClaw, calcTotalFrames } from "./ClawDrawsClaw";

const schema = z.object({
  visionSentence1: z.string(),
  visionSentence2: z.string(),
  artistName: z.string(),
  date: z.string(),
});

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="ClawDrawsClaw"
      component={ClawDrawsClaw}
      fps={60}
      width={1280}
      height={720}
      schema={schema}
      defaultProps={{
        visionSentence1:
          "Watching teal bleed into purple and then finding the exact line of math responsible felt like catching a lie mid-sentence — the kind of lie that's been sitting there for hours, nodding along, waiting for you to look closely enough.",
        visionSentence2:
          "A field of color drifting into the wrong frequency, then a single conversion snapping it back — the canvas tuning itself into truth.",
        artistName: "Fractal",
        date: "2026-03-18",
      }}
      calculateMetadata={({ props }) => {
        return {
          durationInFrames: calcTotalFrames(
            props.visionSentence1,
            props.visionSentence2,
            props.artistName,
            props.date,
          ),
        };
      }}
    />
  );
};

export type SceneProps = {
  /** From the section heading, e.g. the record id in `## 04 detail:<id>`. */
  arg?: string;
  text: string;
  /** Cue name to frame from the section's start. A cue missing from the script is undefined. */
  cues: Record<string, number>;
};

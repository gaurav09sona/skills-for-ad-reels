// The edit decision list. Everything (shots, stage scenes, captions, SFX) is timed in SOURCE
// seconds and mapped through here, so re-trimming a take never desyncs the graphics.
import cut from './data/cut.json';

export type Clip = {name: string; start: number; end: number; punch: number; zoomAt?: number; punches?: [number, number][]};
export const FPS = cut.fps;
export const HOLD = cut.holdFrames;

export const CLIPS = (cut.clips as Clip[]).reduce<(Clip & {trimBefore: number; dur: number; from: number})[]>((acc, c) => {
  const prev = acc[acc.length - 1];
  const from = prev ? prev.from + prev.dur : 0;
  const trimBefore = Math.round(c.start * FPS);
  acc.push({...c, trimBefore, dur: Math.round(c.end * FPS) - trimBefore, from});
  return acc;
}, []);

const last = CLIPS[CLIPS.length - 1];
export const SPEECH_END = last.from + last.dur;
export const TOTAL = SPEECH_END + HOLD;

// Source seconds -> output seconds. A time inside a removed gap snaps to the next kept clip.
export const out = (src: number): number => {
  for (const c of CLIPS) {
    const s = c.trimBefore / FPS;
    if (src < s) return c.from / FPS;
    if (src < s + c.dur / FPS) return (c.from + (src - s) * FPS) / FPS;
  }
  return (last.from + last.dur) / FPS;
};
export const outF = (src: number) => Math.round(out(src) * FPS);

// Frame where clip i starts, and the frame span of clips i..j.
export const clipF = (i: number) => CLIPS[i].from;
export const spanF = (i: number, j: number) => CLIPS[j].from + CLIPS[j].dur - CLIPS[i].from;

// Scene clock: source seconds -> seconds local to a scene that starts on clip `first`.
export const sceneClock = (first: number) => (src: number) => out(src) - clipF(first) / FPS;

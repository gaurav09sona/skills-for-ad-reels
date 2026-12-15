import type { Seam } from "./seams";
import voJson from "./vo.json";

export type Move = { from: [number, number, number]; to: [number, number, number]; hold?: number };
export type Portrait = {
  focus: [number, number];
  scale?: number;
  move?: Move;
  letterbox?: boolean;
  crop2?: { at: number; focus: [number, number] };
};
export type Grade = "neutral" | "cold" | "tense" | "warm";
export type Stems = "mix" | "music" | "vo" | "room";

type Common = {
  id: string;
  seconds: number;
  seam?: Seam;
  vo?: string;
  caption?: string;
  text?: string;
  shot?: "wide" | "medium" | "close" | "insert";
  enter?: "enter" | "append" | "swap" | "hold";
  payoff?: string;
  cause?: string;
  endHold?: boolean;
  voAt?: number;
  music?: number;
  room?: number;
  turn?: boolean;
};

export type Scene = Common &
  (
    | { kind: "title"; kicker: string; headline: string }
    | { kind: "point"; headline: string; keywords: string[] }
    | { kind: "screen"; headline: string; image: string; label?: string }
    | { kind: "plate"; image: string; move: Move; grade?: Grade; overlay?: string; portrait?: Portrait }
    | { kind: "end"; cta: string; url: string; fine?: string[] }
  );

export type VideoProps = {
  scenes: Scene[];
  captions: boolean;
  music?: string;
  room?: string;
  stems?: Stems;
};

export const FPS = 30;
export const TRANSITION_FRAMES = 18;
export const VO_DELAY = 12;
export const END_STILL_FROM = 45;
export const DEFAULT_MUSIC = 0.3;
export const DEFAULT_ROOM = 0.2;

export type VoTake = number | { seconds: number; lead?: number; speech?: number };
const voTakes: Record<string, VoTake> = voJson;

export const voSeconds: Record<string, number> = Object.fromEntries(
  Object.entries(voTakes).map(([id, take]) => [id, typeof take === "number" ? take : take.seconds]),
);

export const voSpeech: Record<string, { lead: number; speech: number }> = Object.fromEntries(
  Object.entries(voTakes).flatMap(([id, take]) =>
    typeof take === "object" && take.lead !== undefined && take.speech !== undefined ? [[id, { lead: take.lead, speech: take.speech }]] : [],
  ),
);

export const frames = (s: Scene) => Math.round(s.seconds * FPS);

export const sceneStarts = (scenes: Scene[]) =>
  scenes.reduce<number[]>((acc, s, i) => {
    acc.push(i === 0 ? 0 : acc[i - 1] + frames(scenes[i - 1]) - (s.seam === "cut" ? 0 : TRANSITION_FRAMES));
    return acc;
  }, []);

export const totalFrames = (scenes: Scene[]) => {
  const starts = sceneStarts(scenes);
  return starts[starts.length - 1] + frames(scenes[scenes.length - 1]);
};

export const visibleCut = (s: Scene, start: number) => start + (s.seam === "cut" ? 0 : TRANSITION_FRAMES / 2);

export const demo: VideoProps = {
  captions: true,
  scenes: [
    {
      id: "hook",
      kind: "title",
      seconds: 4,
      music: 0.2,
      kicker: "ucast.me",
      headline: "Speech, written and translated.",
      vo: "You talk. Everyone reads it.",
    },
    {
      id: "problem",
      kind: "point",
      seam: "left",
      seconds: 5,
      music: 0.1,
      room: 0.5,
      headline: "Half the room misses the talk",
      keywords: ["Other language", "Bad audio", "No subtitles"],
      vo: "In every talk, part of the room never follows.",
    },
    {
      id: "demo",
      kind: "screen",
      seam: "left",
      seconds: 5,
      music: 0.15,
      headline: "Subtitles on the big screen and on every phone",
      image: "screen.png",
      label: "ucast.me Live",
      enter: "swap",
      vo: "The translated subtitle, on the big screen and on every phone.",
    },
    {
      id: "room",
      kind: "plate",
      seam: "cut",
      seconds: 4.5,
      image: "plates/demo.jpg",
      grade: "warm",
      turn: true,
      enter: "hold",
      cause: "the translated line types onto the projector screen",
      payoff: "the room heads lift to the screen as the subtitle types on",
      music: 0.8,
      room: 0.3,
      overlay: "subtitle",
      move: { from: [1.6, 50, 32], to: [1.0, 50, 40], hold: 0.25 },
      portrait: { focus: [50, 30], letterbox: true },
      vo: "Now the whole room reads along.",
    },
    {
      id: "end",
      kind: "end",
      seam: "pull",
      seconds: 4,
      music: 0.4,
      room: 0,
      cta: "Try it for 7 days",
      url: "ucast.me",
      vo: "Try it free for seven days at ucast.me.",
    },
  ],
};

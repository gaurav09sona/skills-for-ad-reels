import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Camera, type Shot } from "../Camera";
import { Cursor, type CursorKey } from "./Cursor";
import { KaraokeLine, type TimedWord } from "./KaraokeLine";
import { c } from "./keys";
import { layoutAt, Morph, type Layout } from "./Morph";
import { Player, playheadAt, type Box, type PlayKey } from "./Player";
import { Toggle } from "./Toggle";
import { Window } from "./Window";
import { slotAt, WordCard, WordList, type ListBox } from "./WordCard";

export const KIT_DEMO_FRAMES = 300;

const LENGTH = 70;
const T = { drag1: 30, drag2: 80, toggle: 128, pause: 150, click: 180, fly: 198, land: 226, morph: 246 };

const TIMELINE: PlayKey[] = [
  { at: 0, t: 52 },
  { at: T.drag1, t: 53 },
  { at: T.drag1 + 14, t: 47, scrub: true },
  { at: T.drag2, t: 48.2 },
  { at: T.drag2 + 14, t: 46, scrub: true },
  { at: T.pause, t: 47.9 },
  { at: T.pause, t: 47.9 },
  { at: KIT_DEMO_FRAMES, t: 47.9 },
];

const WORDS: TimedWord[] = [
  { word: "Épluchez", start: 0, end: 0.6 },
  { word: "les", start: 0.6, end: 0.8 },
  { word: "pommes", start: 0.8, end: 1.2 },
  { word: "de", start: 1.2, end: 1.35 },
  { word: "terre.", start: 1.35, end: 2 },
];

const layouts = (portrait: boolean) => {
  const player: Box = portrait ? { x: 60, y: 260, w: 960, h: 540 } : { x: 150, y: 140, w: 1200, h: 675 };
  const list: ListBox = portrait ? { x: 100, y: 950, w: 880 } : { x: 1434, y: 210, w: 332 };
  const panel: Layout = portrait ? { at: 0, x: 60, y: 880, w: 960, h: 360 } : { at: 0, x: 1400, y: 140, w: 400, h: 675 };
  const small = portrait ? { ...player, y: 360, h: 420 } : { ...player, x: 220, y: 200, w: 1060, h: 596 };
  const morph: Layout[] = [
    { at: 0, ...player },
    { at: T.morph, ...player },
    { at: T.morph + 24, ...small },
  ];
  const panels: Layout[] = [
    { ...panel, at: 0, h: 0, y: panel.y + panel.h / 2 },
    { ...panel, at: T.toggle, h: 0, y: panel.y + panel.h / 2 },
    { ...panel, at: T.toggle + 20 },
  ];
  return { player, list, morph, panels };
};

const wordAt = (box: Box) => ({ x: box.x + box.w / 2 - 290, y: box.y + box.h - 200 });

const cursorKeys = (box: Box, list: ListBox): CursorKey[] => {
  const head = (t: number) => playheadAt(box, t, LENGTH);
  const toggle = { x: box.x + box.w - 150, y: box.y + box.h - 32 };
  const word = wordAt(box);
  const slot = slotAt(list, 0);
  return [
    { at: 0, x: box.x + box.w * 0.6, y: box.y + box.h * 0.5 },
    { at: T.drag1 - 10, ...head(53) },
    { at: T.drag1, ...head(53), dragTo: { ...head(47), frames: 14 } },
    { at: T.drag2 - 12, ...head(48.2) },
    { at: T.drag2, ...head(48.2), dragTo: { ...head(46), frames: 14 } },
    { at: T.toggle - 14, ...toggle },
    { at: T.toggle, ...toggle, click: true },
    { at: T.toggle + 12, ...toggle },
    { at: T.click - 14, ...word },
    { at: T.click, ...word, click: true },
    { at: T.click, ...word },
    { at: T.click + 10, ...word },
    { at: T.land + 10, x: slot.x + 80, y: slot.y + 50 },
  ];
};

const shots = (width: number, height: number, box: Box): Shot[] => {
  const bar = { x: box.x + box.w / 2, y: box.y + box.h - 150 };
  return [
    { at: 0, x: width / 2, y: height / 2, zoom: 1 },
    { at: T.drag1 - 12, ...bar, zoom: 1.5 },
    { at: T.drag2 + 24, ...bar, zoom: 1.5 },
    { at: T.drag2 + 44, x: width / 2, y: height / 2, zoom: 1 },
  ];
};

const Scene = ({ t }: { t: number }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, #0c1a22, #1b3b46 70%, #5a4a3a)` }}>
    <div style={{ position: "absolute", left: `${(t - 44) * 9}%`, top: "18%", width: 90, height: 90, borderRadius: 45, background: c.amber }} />
  </AbsoluteFill>
);

export const KitDemo = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const portrait = height > width;
  const { player, list, morph, panels } = layouts(portrait);
  const box = layoutAt(frame, morph);
  const from = { x: wordAt(player).x, y: wordAt(player).y - 120 };
  return (
    <AbsoluteFill style={{ background: c.screen }}>
      <Camera shots={shots(width, height, player)}>
        <Morph layouts={panels} style={{ border: "none", background: "none" }}>
          <Window title="Langwave" />
        </Morph>
        {frame >= T.toggle + 16 ? <WordList list={list} items={[{ l2: "épluchez", l1: "peel", meta: "French · cooking · 0:52", at: T.land }]} /> : null}
        <Player
          box={box}
          timeline={TIMELINE}
          length={LENGTH}
          label="simulated interface"
          content={(t) => <Scene t={t} />}
          barRight={<Toggle at={T.toggle} label="Langwave" />}
          overlay={<KaraokeLine words={WORDS} startFrame={100} boxed l1={frame >= T.toggle + 6 ? "Peel the potatoes." : undefined} picked={frame >= T.click ? 0 : undefined} />}
        />
        <WordCard l2="épluchez" l1="peel" from={from} to={slotAt(list, 0)} openAt={T.click + 2} flyAt={T.fly} landAt={T.land} />
        <Cursor keys={cursorKeys(player, list)} />
      </Camera>
    </AbsoluteFill>
  );
};

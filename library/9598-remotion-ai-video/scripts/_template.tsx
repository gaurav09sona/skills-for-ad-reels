import React from "react";
import {AbsoluteFill, Audio, Easing, Img, Sequence, Series, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {BLUE, CaptionBar, FONT, GREEN, HandArrow, INK, ORANGE, PAPER, RED, Reveal, SketchBox, Underline, YELLOW, clamp} from "./CodexNovel";
import {__NAME_ID_UPPER___BEATS, __NAME_ID_UPPER___SPEED, __NAME_ID_UPPER___TOTAL_FRAMES} from "../data/__NAME__Beats";
import type {NovelBeat} from "../data/novelBeats";

// ----------------------------------------------------------------------------
//  Presenter: keep the host character consistent across every chapter.
//  Tune the `rightSide` array to match which chapters put 小C on the right.
// ----------------------------------------------------------------------------
const PRESENTER_BY_CHAPTER: Record<number, string[]> = {
  0: ["pose-think-strong2.png", "pose-book-strong2.png"],
  1: ["pose-book-strong2.png", "pose-write-strong2.png"],
  2: ["pose-push-strong2.png", "pose-magnifier-strong2.png"],
  3: ["pose-magnifier-strong2.png", "pose-write-strong2.png"],
  4: ["pose-write-strong2.png", "pose-magnifier-strong2.png"],
  5: ["pose-magnifier-strong2.png", "pose-point-strong2.png"],
  6: ["pose-point-strong2.png", "pose-book-strong2.png"],
  7: ["pose-think-strong2.png"],
};

const Presenter: React.FC<{beat: NovelBeat}> = ({beat}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const rightSide = [1, 2, 3, 5].includes(beat.chapter);
  const previous = __NAME_ID_UPPER___BEATS[Math.max(0, beat.id - 2)];
  const prevRight = [1, 2, 3, 5].includes(previous?.chapter ?? beat.chapter);
  const move = interpolate(frame, [0, fps * .55], [0, 1], {...clamp, easing: Easing.bezier(.16, 1, .3, 1)});
  const targetX = rightSide ? 1420 : 8;
  const x = interpolate(move, [0, 1], [prevRight ? 1420 : 8, targetX]);
  const poses = PRESENTER_BY_CHAPTER[beat.chapter] || PRESENTER_BY_CHAPTER[0];
  const asset = poses[beat.stage % poses.length];
  const enter = spring({frame, fps, config: {damping: 14, stiffness: 120, mass: .8}});
  const breathe = Math.sin(frame * .12 + beat.id) * 2.5;
  const lean = Math.sin(frame * .075 + beat.stage) * 1.2;
  return <div style={{position: "absolute", left: x, top: 380 + breathe, width: 480, height: 520, zIndex: 30, opacity: enter, transform: `scale(${rightSide ? 1 : -1}, 1) rotate(${lean}deg)`, transformOrigin: "50% 90%", willChange: "transform"}}>
    <Img src={staticFile(`presenter-minimax/${asset}`)} style={{width: "100%", height: "100%", objectFit: "contain"}}/>
  </div>;
};

// ----------------------------------------------------------------------------
//  Per-chapter visuals. ONE custom React component per chapter — that is the
//  single biggest quality lever. Each component fills the band y=170-730 with
//  hand-drawn elements specific to the beat's meaning; stage=0 should reveal
//  the headline + main visual, stage>=1 can add extra annotations.
//
//
//   Default fallbacks below are intentionally simple. Students should rewrite
//   every one of them for their own story; the canonical worked example lives
//   in `examples/codex-three-design-skills` (6 chapters, 12 beats).
// ----------------------------------------------------------------------------

const C0Open: React.FC<{stage: number}> = ({stage}) => <AbsoluteFill>
  <Reveal stage={stage} at={0} from="left" style={{position: "absolute", left: 170, top: 170}}>
    <div style={{fontFamily: FONT, fontSize: 96, fontWeight: 900, lineHeight: 1, color: INK}}>
      {__NAME__} <span style={{color: ORANGE}}>开场</span>
      <br/><span style={{fontSize: 38, fontWeight: 700, color: "#5b5960"}}>用一行字点出主题</span>
    </div>
  </Reveal>
  <Reveal stage={stage} at={0} from="up" style={{position: "absolute", left: 170, top: 420}}>
    <div style={{display: "flex", gap: 24}}>
      {["点 1", "点 2", "点 3"].map((s, i) => <SketchBox key={s} color={[ORANGE, BLUE, GREEN][i]} fill={i % 2 ? "#edf7ff" : "#fff4e0"} style={{fontSize: 36, padding: "22px 28px"}}>{s}</SketchBox>)}
    </div>
  </Reveal>
</AbsoluteFill>;

const C1Chapter: React.FC<{stage: number}> = ({stage}) => <AbsoluteFill>
  <Reveal stage={stage} at={0} from="left" style={{position: "absolute", left: 170, top: 170}}>
    <div style={{fontFamily: FONT, fontSize: 96, fontWeight: 900, color: INK}}>
      Chapter 1 <span style={{color: ORANGE}}>标题</span>
    </div>
  </Reveal>
  <Reveal stage={stage} at={0} from="up" style={{position: "absolute", left: 170, top: 430}}>
    <div style={{display: "flex", gap: 28, alignItems: "flex-end"}}>
      {["米白", "驼色", "雾蓝", "墨黑"].map((t, i) => <div key={t} style={{display: "flex", flexDirection: "column", alignItems: "center", gap: 10}}>
        <div style={{width: 110, height: 110 + i * 12, background: ["#f3e7d2", "#d8b58a", "#a8c1d4", "#2d2a26"][i], border: `4px solid ${INK}`, boxShadow: "5px 6px 0 rgba(32,33,39,.13)", borderRadius: 6}}/>
        <div style={{fontFamily: FONT, fontSize: 26, fontWeight: 900, color: INK}}>{t}</div>
      </div>)}
    </div>
  </Reveal>
</AbsoluteFill>;

const C2Chapter: React.FC<{stage: number}> = ({stage}) => <AbsoluteFill>
  <Reveal stage={stage} at={0} from="left" style={{position: "absolute", left: 170, top: 170}}>
    <div style={{fontFamily: FONT, fontSize: 96, fontWeight: 900, color: INK}}>
      Chapter 2 <span style={{color: BLUE}}>标题</span>
    </div>
  </Reveal>
  <Reveal stage={stage} at={0} from="pop" style={{position: "absolute", left: 220, top: 420}}>
    <div style={{display: "flex", gap: 60}}>
      {[ORANGE, BLUE, GREEN].map((c, i) => <div key={i} style={{display: "flex", flexDirection: "column", alignItems: "center"}}>
        <div style={{width: 160, height: 160, borderRadius: "50%", background: "#fff", border: `8px solid ${c}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONT, fontSize: 110, fontWeight: 900, color: c, boxShadow: "6px 7px 0 rgba(32,33,39,.14)"}}>?</div>
        <div style={{fontFamily: FONT, fontSize: 36, fontWeight: 900, color: INK, marginTop: 14}}>点 {i + 1}</div>
      </div>)}
    </div>
  </Reveal>
</AbsoluteFill>;

const C3Chapter: React.FC<{stage: number}> = ({stage}) => <AbsoluteFill>
  <Reveal stage={stage} at={0} from="left" style={{position: "absolute", left: 170, top: 170}}>
    <div style={{fontFamily: FONT, fontSize: 96, fontWeight: 900, color: INK}}>
      Chapter 3 <span style={{color: GREEN}}>标题</span>
    </div>
  </Reveal>
  <Reveal stage={stage} at={0} from="left" style={{position: "absolute", left: 170, top: 410}}>
    <div style={{width: 720, border: `5px solid ${INK}`, background: "#fff", padding: 28, boxShadow: "6px 7px 0 rgba(32,33,39,.13)", display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20}}>
      <div style={{height: 140, background: "#f4f1ea", border: `3px dashed ${ORANGE}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONT, fontSize: 22, fontWeight: 900, color: "#a59c8a"}}>局部配图</div>
      <div style={{display: "flex", flexDirection: "column", justifyContent: "center", gap: 10}}>
        <div style={{fontFamily: FONT, fontSize: 38, fontWeight: 900, color: INK, lineHeight: 1}}>唯一主标题</div>
        <div style={{fontFamily: FONT, fontSize: 22, fontWeight: 700, color: "#5b5960"}}>一句正文 · 不多不少</div>
      </div>
    </div>
  </Reveal>
</AbsoluteFill>;

const C4Connect: React.FC<{stage: number}> = ({stage}) => <AbsoluteFill>
  <Reveal stage={stage} at={0} from="left" style={{position: "absolute", left: 170, top: 170}}>
    <div style={{fontFamily: FONT, fontSize: 96, fontWeight: 900, color: INK}}>三个要点 <span style={{color: ORANGE}}>接力</span></div>
  </Reveal>
  <Reveal stage={stage} at={0} from="pop" style={{position: "absolute", left: 220, top: 430}}>
    <div style={{display: "flex", alignItems: "center", gap: 24}}>
      {[ORANGE, BLUE, GREEN].map((c, i) => <React.Fragment key={i}>
        <div style={{width: 220, height: 220, borderRadius: "50%", background: ["#fff4e0", "#edf7ff", "#eff9f1"][i], border: `8px solid ${c}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: FONT, fontWeight: 900, color: c, boxShadow: "6px 7px 0 rgba(32,33,39,.14)"}}>
          <div style={{fontSize: 36}}>点 {i + 1}</div>
          <div style={{fontSize: 50, color: INK, marginTop: 4}}>标题</div>
        </div>
        {i < 2 && <HandArrow x={0} y={60} w={140} h={100} color={INK} progress={1}/>}
      </React.Fragment>)}
    </div>
  </Reveal>
</AbsoluteFill>;

const C5Plus: React.FC<{stage: number}> = ({stage}) => <AbsoluteFill>
  <Reveal stage={stage} at={0} from="left" style={{position: "absolute", left: 170, top: 170}}>
    <div style={{fontFamily: FONT, fontSize: 96, fontWeight: 900, color: INK}}>
      收尾 <span style={{color: RED}}>总结</span>
    </div>
  </Reveal>
  <Reveal stage={stage} at={0} from="pop" style={{position: "absolute", left: 170, top: 430}}>
    <SketchBox color={ORANGE} fill="#fff4e0" style={{fontSize: 38, padding: "22px 30px"}}>下一步动作 →</SketchBox>
  </Reveal>
  <Reveal stage={stage} at={1} from="up" style={{position: "absolute", left: 170, top: 660}}>
    <div style={{display: "flex", gap: 20}}>
      {["标签 1", "标签 2", "标签 3"].map((s, i) => <div key={s} style={{fontFamily: FONT, fontSize: 28, fontWeight: 900, color: [ORANGE, BLUE, GREEN][i], padding: "10px 18px", border: `4px solid ${[ORANGE, BLUE, GREEN][i]}`, borderRadius: 8, background: "#fff", boxShadow: "4px 5px 0 rgba(32,33,39,.12)"}}>{s}</div>)}
    </div>
  </Reveal>
</AbsoluteFill>;

// ----------------------------------------------------------------------------
//  Visual dispatcher: one component per chapter.
//  Add more C6/C7/C8 here if your story needs them.
// ----------------------------------------------------------------------------
const Visual: React.FC<{beat: NovelBeat}> = ({beat}) => {
  const c = beat.chapter;
  if (c === 0) return <C0Open stage={beat.stage}/>;
  if (c === 1) return <C1Chapter stage={beat.stage}/>;
  if (c === 2) return <C2Chapter stage={beat.stage}/>;
  if (c === 3) return <C3Chapter stage={beat.stage}/>;
  if (c === 4) return <C4Connect stage={beat.stage}/>;
  return <C5Plus stage={beat.stage}/>;
};

const __NAME_CAP__Scene: React.FC<{beat: NovelBeat}> = ({beat}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = interpolate(frame, [0, fps * .28], [0, 1], {...clamp, easing: Easing.bezier(.16, 1, .3, 1)});
  return <AbsoluteFill style={{background: PAPER, overflow: "hidden"}}>
    <div style={{position: "absolute", inset: 0, backgroundImage: "radial-gradient(circle at 12px 12px, rgba(32,33,39,.045) 1.3px, transparent 1.4px)", backgroundSize: "28px 28px", opacity: .7}}/>
    <div style={{position: "absolute", left: 34, top: 26, fontFamily: FONT, color: "#aaa39a", fontSize: 22, fontWeight: 700}}>__NAME_UPPER__ · {String(beat.id).padStart(2, "0")}</div>
    <div style={{position: "absolute", inset: "0 0 176px 0", opacity: enter, transform: `scale(${0.985 + enter * .015})`}}>
      <Visual beat={beat}/>
      <Presenter beat={beat}/>
    </div>
    <CaptionBar text={beat.caption}/>
  </AbsoluteFill>;
};

export const __NAME_CAP__Horizontal: React.FC = () => <AbsoluteFill style={{background: PAPER}}>
  <Series>
    {__NAME_ID_UPPER___BEATS.map((beat) => <Series.Sequence key={beat.id} durationInFrames={Math.ceil(beat.durationSec * 30)}>
      <__NAME_CAP__Scene beat={beat}/>
      <Audio src={staticFile(`audio-__NAME__/beat-${String(beat.id).padStart(2, "0")}.mp3`)} playbackRate={__NAME_ID_UPPER___SPEED}/>
    </Series.Sequence>)}
  </Series>
  <Sequence from={0} durationInFrames={__NAME_ID_UPPER___TOTAL_FRAMES} layout="none">
    <Audio src={staticFile("bgm/default-tutorial-bgm.mp3")} loop volume={(f) => {
      const fi = interpolate(f, [0, 24], [0, 1], clamp);
      const fo = interpolate(f, [__NAME_ID_UPPER___TOTAL_FRAMES - 45, __NAME_ID_UPPER___TOTAL_FRAMES], [1, 0], clamp);
      return Math.min(fi, fo);
    }}/>
  </Sequence>
</AbsoluteFill>;
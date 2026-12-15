import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring } from "remotion";
import { STORYBOARD, META, KEYWORDS, getScene, getActive, SCENES_HIDING_CAPTION, accentFor } from "./lib";
import { BG, ChapterChip, HostHeadshot, Brand, AmbientBg, TikTokCaption, ReactionPop } from "./scenes/common";
import { TitleScene, BulletsScene, QuoteHighlightScene, SpeakerCardScene, QuestionScene, ChatScene, TimelineScene, BigQuoteScene, CodeScene, HookScene, CounterScene, ProgressBarsScene, DonutScene, ArrowFlowScene, CtaScene, ReactionScene, LogoFlashScene } from "./scenes/Templates";

const CROSSFADE = 8;

export const Storyboarded: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const scene = getScene(t);
  const seg = getActive(t);
  const aspect = META.aspect || "16:9";

  const sceneIdx = scene ? STORYBOARD.indexOf(scene) : 0;
  const accent = scene ? accentFor(scene, sceneIdx) : "#a855f7";

  // Crossfade scene content in/out
  const sceneOpacity = scene ? interpolate(
    frame,
    [scene.start * fps, scene.start * fps + CROSSFADE, scene.end * fps - CROSSFADE, scene.end * fps],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  ) : 1;

  const hideCaption = scene ? SCENES_HIDING_CAPTION.has(scene.template) : false;

  // Scene-internal sub-cuts (reaction emojis pop at specified times)
  const subCutEmojis = scene?.cuts?.filter(c => c.kind === "reaction" && c.emoji) || [];

  return (
    <AbsoluteFill style={{ background: BG }}>
      <Audio src={staticFile("dialogue.wav")} />

      {/* SFX cues — Sequence positions each clip at the right frame */}
      {STORYBOARD.flatMap((sc, si) => (sc.sfx || []).map((cue, i) => {
        const cueFrame = Math.round((sc.start + cue.at) * fps);
        return (
          <Sequence key={`sfx-${si}-${i}`} from={cueFrame} durationInFrames={fps * 2}>
            <Audio src={staticFile(`sfx/${cue.name}.wav`)} volume={cue.volume ?? 0.35} />
          </Sequence>
        );
      }))}

      {/* dynamic background */}
      <AmbientBg accent={accent} />

      {/* main scene */}
      <div style={{ position: "absolute", inset: 0, opacity: sceneOpacity }}>
        {scene && renderScene(scene, accent)}
      </div>

      {/* sub-cut reaction emojis */}
      {scene && subCutEmojis.map((c, i) => (
        <ReactionPop key={i} emoji={c.emoji!} atFrame={(scene.start + c.at) * fps} />
      ))}

      {/* persistent UI */}
      {scene && <ChapterChip label={scene.chapter} accent={accent} />}
      {META.headshot && <HostHeadshot src={META.headshot} />}
      {seg && !hideCaption && (
        <TikTokCaption
          text={seg.text_zh}
          segmentIdx={seg.idx}
          segmentStart={seg.start}
          keywords={KEYWORDS[seg.idx] || []}
          accent={accent}
          aspect={aspect}
        />
      )}
      {META.brand && <Brand label={META.brand} />}
    </AbsoluteFill>
  );
};

const renderScene = (s: any, accent: string) => {
  const baseProps = { start: s.start, end: s.end, accent };
  switch (s.template) {
    case "title": return <TitleScene {...baseProps} {...s.props} />;
    case "bullets": return <BulletsScene {...baseProps} {...s.props} />;
    case "quote_highlight": return <QuoteHighlightScene {...baseProps} {...s.props} />;
    case "speaker_card": return <SpeakerCardScene {...baseProps} {...s.props} />;
    case "question": return <QuestionScene {...baseProps} {...s.props} />;
    case "chat": return <ChatScene {...baseProps} {...s.props} />;
    case "timeline": return <TimelineScene {...baseProps} {...s.props} />;
    case "bigquote": return <BigQuoteScene {...baseProps} {...s.props} />;
    case "code": return <CodeScene {...baseProps} {...s.props} />;
    case "hook": return <HookScene {...baseProps} {...s.props} />;
    case "counter": return <CounterScene {...baseProps} {...s.props} />;
    case "progress_bars": return <ProgressBarsScene {...baseProps} {...s.props} />;
    case "donut": return <DonutScene {...baseProps} {...s.props} />;
    case "arrow_flow": return <ArrowFlowScene {...baseProps} {...s.props} />;
    case "cta": return <CtaScene {...baseProps} {...s.props} />;
    case "reaction": return <ReactionScene {...baseProps} {...s.props} />;
    case "logo_flash": return <LogoFlashScene {...baseProps} {...s.props} />;
    default: return null;
  }
};

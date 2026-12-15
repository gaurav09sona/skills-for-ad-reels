import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {C, FONT, card, ChapterStrip} from './index';
import {SceneEntrance} from './Enhancements';
import {DialogueAvatar} from './DialogueAvatar';

/**
 * 可复用的场景外壳。只负责版式与结构，标题、字幕、素材路径和帧号均由项目传入。
 */

export type TimedText = {text: string; startFrame: number; endFrame: number};

/** 取章节局部帧对应的字幕文本。 */
export const subtitleAt = (subtitles: TimedText[], frame: number): string =>
  subtitles.find((s) => frame >= s.startFrame && frame < s.endFrame)?.text ?? '';

export type SceneEntry = [startFrame: number, Scene: React.FC];

/** 按起点列表挂载场景，每个场景自动持续到下一个场景起点。 */
export const SceneChain: React.FC<{scenes: SceneEntry[]; totalFrames: number}> = ({scenes, totalFrames}) => (
  <>
    {scenes.map(([from, Scene], i) => {
      const until = i + 1 < scenes.length ? scenes[i + 1][0] : totalFrames;
      return (
        <Sequence key={i} from={from} durationInFrames={Math.max(1, until - from)}>
          <Scene />
        </Sequence>
      );
    })}
  </>
);

export type ChapterRange = {startFrame: number; endFrame: number};

export interface ChapterShellProps {
  /** 当前章索引（从 0 开始）。 */
  index: number;
  chapters: string[];
  brand: React.ReactNode;
  subtitle: string;
  /** 本章音频切片，建议带版本哈希参数方便 Remotion Studio 刷新缓存。 */
  audio?: {
    src: string;
    startFrom: number;
    endAt: number;
    acceptableTimeShiftInSeconds?: number;
    pauseWhenBuffering?: boolean;
  };
  /** 是否显示顶部章节导航条（对话开场等占用顶部的场景可暂隐）。 */
  showStrip?: boolean;
  /** 全片各章绝对帧区间；传入后在字幕下方渲染按章分段的进度条。 */
  progress?: ChapterRange[];
  background?: string;
  children: React.ReactNode;
}

const PROGRESS = {bottom: 30, height: 6, gap: 10, side: 96};

/** 按章节时长比例分段的底部进度条。 */
export const ChapterProgress: React.FC<{chapters: ChapterRange[]; globalFrame: number; active: number}> = ({
  chapters,
  globalFrame,
  active,
}) => {
  const total = Math.max(1, chapters[chapters.length - 1].endFrame - chapters[0].startFrame);
  return (
    <div
      style={{
        position: 'absolute',
        left: PROGRESS.side,
        right: PROGRESS.side,
        bottom: PROGRESS.bottom,
        height: PROGRESS.height,
        zIndex: 30,
        display: 'flex',
        gap: PROGRESS.gap,
      }}
    >
      {chapters.map((c, i) => {
        const span = Math.max(1, c.endFrame - c.startFrame);
        const fill = i < active ? 1 : i > active ? 0 : Math.min(1, Math.max(0, (globalFrame - c.startFrame) / span));
        return (
          <div key={i} style={{flex: `${span / total} 1 0`, height: '100%', background: C.line, overflow: 'hidden'}}>
            <div style={{width: `${fill * 100}%`, height: '100%', background: i === active ? C.blue : C.soft}} />
          </div>
        );
      })}
    </div>
  );
};

/** 公共章节外壳：背景、音频、顶部章节导航、底部单行字幕和分段进度条。 */
export const ChapterShell: React.FC<ChapterShellProps> = ({
  index,
  chapters,
  brand,
  subtitle,
  audio,
  showStrip = true,
  progress,
  background = C.bg,
  children,
}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background, color: C.ink, fontFamily: FONT}}>
      {audio && <Audio {...audio} />}
      {children}
      {showStrip && (
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            height: 134,
            zIndex: 20,
            background,
            transform: 'translateZ(0)',
            pointerEvents: 'none',
          }}
        >
          <ChapterStrip brand={brand} chapters={chapters} active={index} />
        </div>
      )}
      {subtitle && (
        <div
          style={{
            position: 'absolute',
            bottom: progress ? 58 : 42,
            left: 72,
            right: 72,
            zIndex: 30,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <div
            style={{
              background: C.ink,
              color: 'white',
              padding: '15px 30px',
              borderRadius: 18,
              fontSize: 39,
              fontWeight: 600,
              lineHeight: 1.45,
              whiteSpace: 'nowrap',
            }}
          >
            {subtitle}
          </div>
        </div>
      )}
      {progress && <ChapterProgress chapters={progress} globalFrame={progress[index].startFrame + frame} active={index} />}
    </AbsoluteFill>
  );
};

export interface FigureCardProps {
  /** public/ 下的相对路径，例如 'images/figure-1.png'。 */
  file: string;
  /** 终端暗色截图使用深色卡片底。 */
  dark?: boolean;
  box?: {left: number; top: number; width: number; height: number};
  /** 默认直接放在画布底色上，不额外套卡片边框。 */
  plain?: boolean;
}

export const FIGURE_BOX = {left: 285, top: 157, width: 1350, height: 760};

/** 原稿配图展示：完整保持比例，默认无多余外框。 */
export const FigureCard: React.FC<FigureCardProps> = ({file, dark = false, box = FIGURE_BOX, plain = !dark}) => (
  <SceneEntrance>
    <div
      style={
        plain
          ? {...box, position: 'absolute'}
          : {
              ...card,
              ...box,
              position: 'absolute',
              overflow: 'hidden',
              background: dark ? '#050505' : C.card,
            }
      }
    >
      <Img src={staticFile(file)} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
    </div>
  </SceneEntrance>
);

export interface DialogueRole {
  /** 可选自定义头像路径（相对 public/）；省略时使用内置通用 SVG 头像。 */
  src?: string;
  name?: string;
  role?: string;
}

export interface DialogueStageProps {
  /** 左上角简短场景标题，如「问题引入」或「面试情境」。 */
  title: React.ReactNode;
  leftActive: boolean;
  rightActive: boolean;
  /** 0 = 右侧角色在场，1 = 右侧角色向右离场。 */
  rightExit?: number;
  left?: DialogueRole;
  right?: DialogueRole;
  /** 中央核心机制或问题演示区，建议放在 x: 470–1450 范围内。 */
  children: React.ReactNode;
}

/** 通用对话开场台：左侧提问者与右侧回答者相对而立，中央留给核心问题与错误猜测演示。 */
export const DialogueStage: React.FC<DialogueStageProps> = ({
  title,
  leftActive,
  rightActive,
  rightExit = 0,
  left = {},
  right = {},
  children,
}) => (
  <>
    <div style={{position: 'absolute', left: 112, top: 75, fontSize: 30, fontWeight: 850, color: C.ink}}>{title}</div>
    <div style={{position: 'absolute', left: 115, top: 348}}>
      <DialogueAvatar
        src={left.src}
        name={left.name ?? '提问者'}
        role={left.role ?? '问题发起'}
        active={leftActive}
        accent={C.blue}
        facing="right"
      />
    </div>
    <div
      style={{
        position: 'absolute',
        right: 115,
        top: 348,
        opacity: 1 - rightExit,
        transform: `translateX(${rightExit * 180}px)`,
      }}
    >
      <DialogueAvatar
        src={right.src}
        name={right.name ?? '回答者'}
        role={right.role ?? '常见思路'}
        active={rightActive}
        accent={C.rust}
        facing="left"
      />
    </div>
    {children}
  </>
);

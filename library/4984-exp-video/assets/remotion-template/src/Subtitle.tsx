import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

// 字幕段：时间单位秒。由 reviewed_narration 逐字原文 + media_probe 实测时长生成
// subtitles.json（见 references/remotion-guide.md「字幕」节）。文本必须与
// reviewed_narration 逐字一致，绝不可使用 tts_narration 的发音改写版。
export interface SubtitleSegment {
  start: number;
  end: number;
  text: string;
}

// 复古拼贴主题色（与 theme.ts 对齐：芥末黄 / 墨黑 / 牛皮纸米）
const MUSTARD = '#E8B931';
const INK = '#1A1A1A';

export const Subtitle: React.FC<{segments: SubtitleSegment[]}> = ({segments}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const seg = segments.find((s) => t >= s.start && t < s.end);
  if (!seg) return null;

  // 定格弹入：每段开头 4 帧从 92% 弹到 100%（steps 感，无缓动过冲）
  const segFrame = Math.round((t - seg.start) * fps);
  const scale = segFrame < 4 ? 0.92 + (segFrame / 4) * 0.08 : 1;

  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', pointerEvents: 'none'}}>
      <div
        style={{
          marginBottom: 56,
          transform: `scale(${scale}) rotate(-0.5deg)`,
          background: MUSTARD,
          color: INK,
          fontFamily: 'Microsoft YaHei, sans-serif',
          fontWeight: 900,
          fontSize: 44,
          lineHeight: 1.35,
          padding: '10px 26px',
          maxWidth: 1500,
          textAlign: 'center',
          boxShadow: '4px 4px 0 rgba(26,26,26,0.55)',
          clipPath:
            'polygon(1% 6%, 99% 0%, 100% 88%, 97% 100%, 2% 97%, 0% 12%)', // 撕纸边
        }}
      >
        {seg.text}
      </div>
    </AbsoluteFill>
  );
};

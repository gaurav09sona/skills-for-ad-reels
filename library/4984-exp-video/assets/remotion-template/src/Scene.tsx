import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {WatermarkTape} from './WatermarkTape';

export type KenBurns =
  | {kind: 'zoomIn'} // 1.00 -> 1.06
  | {kind: 'zoomOut'} // 1.06 -> 1.01
  | {kind: 'panLeft'} // 缓慢左移 + 微推近
  | {kind: 'panRight'}; // 缓慢右移 + 微推近

/**
 * 单镜头场景：关键帧 Ken Burns + 左下纸胶带遮水印 + 底部图表叠加层
 * 旁白在场景开始后 0.3s（9 帧）进入
 */
export const Scene: React.FC<{
  image: string;
  audio: string;
  kenBurns: KenBurns;
  overlay?: React.ReactNode;
}> = ({image, audio, kenBurns, overlay}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();

  const t = interpolate(frame, [0, durationInFrames], [0, 1], {
    easing: Easing.inOut(Easing.quad),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // 克制的动感：缩放范围全部控制在 1.0 → 1.06 以内
  let scale = 1;
  let tx = 0;
  switch (kenBurns.kind) {
    case 'zoomIn':
      scale = 1 + 0.06 * t;
      break;
    case 'zoomOut':
      scale = 1.06 - 0.05 * t;
      break;
    case 'panLeft':
      scale = 1.06;
      tx = interpolate(t, [0, 1], [1.8, -1.8]); // 百分比横移
      break;
    case 'panRight':
      scale = 1.06;
      tx = interpolate(t, [0, 1], [-1.8, 1.8]);
      break;
  }

  return (
    <AbsoluteFill style={{background: '#111'}}>
      <AbsoluteFill style={{overflow: 'hidden'}}>
        <Img
          src={staticFile(image)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${scale}) translateX(${tx}%)`,
            transformOrigin: 'center center',
          }}
        />
      </AbsoluteFill>

      {/* 左下 "AI生成" 水印遮挡胶带 */}
      <WatermarkTape />

      {/* 底部图表叠加层（撕纸卡片） */}
      {overlay ? (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 56,
            display: 'flex',
            justifyContent: 'center',
            pointerEvents: 'none',
          }}
        >
          {overlay}
        </div>
      ) : null}

      {/* 旁白：场景开始后 0.3s 进入 */}
      <Sequence from={9}>
        <Audio src={staticFile(audio)} />
      </Sequence>
    </AbsoluteFill>
  );
};

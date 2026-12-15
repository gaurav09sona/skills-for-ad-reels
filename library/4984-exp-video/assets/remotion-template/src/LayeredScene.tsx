import React from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {WatermarkTape} from './WatermarkTape';

/**
 * 30s 版分层场景底板：
 * 背景缓推 1.0 → 1.02（克制），左下纸胶带盖 "AI生成" 水印
 */
export const LayeredScene: React.FC<{
  bg: string;
  children: React.ReactNode;
}> = ({bg, children}) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, 150], [1.0, 1.02], {
    easing: Easing.inOut(Easing.quad),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return (
    <AbsoluteFill style={{background: '#111'}}>
      <AbsoluteFill style={{overflow: 'hidden'}}>
        <Img
          src={staticFile(`layers/${bg}`)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${scale})`,
            transformOrigin: 'center center',
          }}
        />
      </AbsoluteFill>
      <WatermarkTape />
      {children}
    </AbsoluteFill>
  );
};

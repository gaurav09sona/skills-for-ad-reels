import React from 'react';
import {Img, staticFile, useCurrentFrame} from 'remotion';
import {popProgress} from './theme';

/**
 * 透明 PNG 元素层：
 * - delay 帧后 12 帧定格弹出（steps 量化）
 * - 视差：1.0 → parallax 缓推 + 水平漂移
 * - 微颤：量化到 0.5 档的正弦上下浮动（手工剪纸感）
 */
export const FloatLayer: React.FC<{
  src: string;
  left: number;
  top: number;
  width: number;
  delay?: number;
  rotate?: number;
  parallax?: number; // 缓推终点缩放，如 1.05
  driftX?: number; // 全场景水平漂移 px
  bobAmp?: number; // 微颤幅度 px
  bobPhase?: number;
  flipX?: boolean;
  opacity?: number;
  zIndex?: number;
}> = ({
  src,
  left,
  top,
  width,
  delay = 0,
  rotate = 0,
  parallax = 1.05,
  driftX = 20,
  bobAmp = 5,
  bobPhase = 0,
  flipX = false,
  opacity = 1,
  zIndex = 2,
}) => {
  const frame = useCurrentFrame();
  const p = popProgress(frame, delay);
  // 视差缓推（线性即可，幅度小）
  const push = 1 + (parallax - 1) * Math.min(1, frame / 150);
  const drift = (frame / 150) * driftX;
  // 量化微颤：0.5 档
  const bob = Math.round(Math.sin((frame + bobPhase) / 9) * 2) / 2 * bobAmp;

  return (
    <div
      style={{
        position: 'absolute',
        left,
        top,
        width,
        zIndex,
        opacity: p === 0 ? 0 : opacity,
        transform: `translateX(${drift}px) translateY(${bob}px) scale(${
          (0.55 + 0.45 * p) * push
        }) rotate(${rotate}deg) ${flipX ? 'scaleX(-1)' : ''}`,
        transformOrigin: 'center 80%',
        filter: 'drop-shadow(5px 7px 0 rgba(26,26,26,0.28))',
      }}
    >
      <Img src={staticFile(`layers/${src}`)} style={{width: '100%'}} />
    </div>
  );
};

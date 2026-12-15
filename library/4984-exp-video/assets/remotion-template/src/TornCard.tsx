import React from 'react';
import {useCurrentFrame} from 'remotion';
import {C, FONT, popProgress} from './theme';

// 不规则撕纸多边形（白色模切描边层，稍大一圈）
const OUTER_CLIP =
  'polygon(1% 4%, 5% 1%, 32% 2.5%, 60% 0.5%, 88% 2%, 98.5% 1%, 100% 8%, 99% 35%, 100% 62%, 98.5% 88%, 99.5% 97%, 90% 99.5%, 62% 98%, 34% 100%, 8% 98.5%, 1% 99%, 0% 90%, 1.2% 60%, 0% 32%, 0.8% 10%)';
// 内层纸面多边形（略不同形状，制造手撕感）
const INNER_CLIP =
  'polygon(1.5% 5%, 6% 1.5%, 33% 3%, 61% 1%, 87% 2.5%, 98% 1.5%, 99.5% 9%, 98.5% 36%, 99.5% 63%, 98% 87%, 99% 96.5%, 89% 99%, 63% 97.5%, 35% 99.5%, 9% 98%, 1.5% 98.5%, 0.5% 89%, 1.8% 59%, 0.5% 33%, 1.3% 11%)';

/**
 * 撕纸卡片：
 * - 不规则多边形 clip-path + 白色模切描边
 * - 半调网点纹理（radial-gradient 圆点）
 * - 轻微旋转，12 帧定格弹出入场（steps 量化）
 */
export const TornCard: React.FC<{
  rotate?: number; // -2 ~ 2 度
  delay?: number; // 入场延迟帧
  width?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({rotate = 0, delay = 0, width = 860, style, children}) => {
  const frame = useCurrentFrame();
  const p = popProgress(frame, delay);
  const scale = 0.55 + 0.45 * p;
  const rot = rotate * (2 - p) + (p < 1 ? (p % 0.34 < 0.17 ? -1.5 : 1.5) : 0);

  return (
    <div
      style={{
        transform: `scale(${scale}) rotate(${rot}deg)`,
        opacity: p === 0 ? 0 : 1,
        width,
        filter: 'drop-shadow(4px 6px 0 rgba(26,26,26,0.35))',
        ...style,
      }}
    >
      {/* 白色模切描边层 */}
      <div
        style={{
          background: C.white,
          clipPath: OUTER_CLIP,
          padding: 10,
        }}
      >
        {/* 牛皮纸面 + 半调网点 */}
        <div
          style={{
            background: C.kraft,
            backgroundImage: `radial-gradient(circle, rgba(26,26,26,0.10) 1.2px, transparent 1.4px)`,
            backgroundSize: '9px 9px',
            clipPath: INNER_CLIP,
            padding: '30px 44px',
            fontFamily: FONT,
            color: C.ink,
          }}
        >
          {children}
        </div>
      </div>
    </div>
  );
};

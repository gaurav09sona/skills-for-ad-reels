import React from 'react';
import {Img, staticFile, useCurrentFrame} from 'remotion';
import {C, popProgress, quantize} from './theme';

// 砸击时间轴（场景内帧）：锤子 f14 入场，f62–68 砸下，f68 命中
const IMPACT = 68;

// 撕裂纸片碎片（Remotion 形状替代碎裂帧）
const Shard: React.FC<{
  dx: number;
  dy: number;
  rot: number;
  size: number;
  color: string;
  delay: number;
}> = ({dx, dy, rot, size, color, delay}) => {
  const frame = useCurrentFrame();
  const t = quantize((frame - IMPACT - delay) / 40, 8); // 8 档定格飞出
  if (t <= 0 || t >= 1) return null;
  const x = dx * t;
  const y = dy * t + 260 * t * t; // 重力下坠
  return (
    <div
      style={{
        position: 'absolute',
        left: '50%',
        top: '50%',
        width: size,
        height: size * 0.7,
        background: color,
        opacity: 1 - t * 0.9,
        transform: `translate(${x - size / 2}px, ${y}px) rotate(${rot * t}deg)`,
        clipPath:
          'polygon(6% 12%, 88% 0, 100% 55%, 70% 100%, 10% 88%, 0 40%)',
        boxShadow: '2px 2px 0 rgba(26,26,26,0.25)',
      }}
    />
  );
};

/**
 * 镜头4 动作编排：空白价签弹入 → 锤子弹入 → 砸下（定格）→
 * 价签抖动+下沉 + 碎片飞出
 */
export const HammerSmash: React.FC = () => {
  const frame = useCurrentFrame();

  // 锤子：f14 定格弹入（举起到 -28°），f62 后 6 帧砸到 +14°
  const hp = popProgress(frame, 14);
  const slam = quantize((frame - 62) / 6, 3); // 3 档砸落
  const hammerRot = -28 + 42 * slam;
  const hammerY = -30 + 55 * slam;

  // 价签：f6 弹入；命中后 6 帧抖动，随后下沉+旋转+渐隐
  const tp = popProgress(frame, 6);
  const hit = frame - IMPACT;
  const shake =
    hit >= 0 && hit < 12 ? (hit % 4 < 2 ? -2.5 : 2.5) : 0; // 定格抖动
  const sink = quantize(Math.max(0, hit - 4) / 30, 6);
  const tagY = sink * 90;
  const tagRot = shake + sink * 9;
  const tagOpacity = tp === 0 ? 0 : 1 - quantize(Math.max(0, hit - 20) / 24, 4);

  return (
    <>
      {/* 空白价签（画面中心偏右） */}
      <div
        style={{
          position: 'absolute',
          left: 730,
          top: 350,
          width: 560,
          zIndex: 2,
          opacity: tagOpacity,
          transform: `translateY(${tagY}px) scale(${0.55 + 0.45 * tp}) rotate(${-2 + tagRot}deg)`,
          transformOrigin: 'center 80%',
          filter: 'drop-shadow(5px 7px 0 rgba(26,26,26,0.28))',
        }}
      >
        <Img src={staticFile('layers/pricetag.png')} style={{width: '100%'}} />
      </div>

      {/* 碎片（命中后从价签中心飞出） */}
      <div
        style={{
          position: 'absolute',
          left: 730 + 220,
          top: 350 + 160,
          width: 0,
          height: 0,
          zIndex: 3,
        }}
      >
        <Shard dx={-190} dy={-140} rot={-160} size={52} color={C.kraft} delay={0} />
        <Shard dx={160} dy={-180} rot={200} size={44} color={C.white} delay={2} />
        <Shard dx={-90} dy={-220} rot={140} size={36} color={C.mustard} delay={4} />
        <Shard dx={230} dy={-60} rot={-220} size={40} color={C.kraft} delay={1} />
        <Shard dx={-240} dy={-30} rot={260} size={34} color={C.white} delay={3} />
      </div>

      {/* 锤子（上方砸向价签） */}
      <div
        style={{
          position: 'absolute',
          left: 790,
          top: 30 + hammerY,
          width: 540,
          zIndex: 4,
          opacity: hp === 0 ? 0 : 1,
          transform: `scale(${0.55 + 0.45 * hp}) rotate(${hammerRot}deg)`,
          transformOrigin: '70% 20%',
          filter: 'drop-shadow(6px 8px 0 rgba(26,26,26,0.3))',
        }}
      >
        <Img src={staticFile('layers/hammer.png')} style={{width: '100%'}} />
      </div>
    </>
  );
};

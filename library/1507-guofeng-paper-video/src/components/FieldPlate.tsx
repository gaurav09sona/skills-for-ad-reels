import React from 'react';
import {AbsoluteFill, Img} from 'remotion';
import {C} from '../style/palette';

/**
 * 背景大图层：一张墨线山水 plate + 轻微推镜 + 干/暖两种色调。
 *
 * - src：背景图地址，传 staticFile('...') 后的字符串（每条片自带自己的 plate）
 * - mood：'warm' 常规 /'dry' 荒芜·收束段（去饱和 + 压暗）
 * - camera：0→1 缓推近，配 clamp 用
 * - shade：干燥模式下再压暗的量
 */
export const FieldPlate: React.FC<{
  src: string;
  mood?: 'warm' | 'dry';
  camera?: number;
  shade?: number;
}> = ({src, mood = 'warm', camera = 0, shade = 0}) => (
  <AbsoluteFill style={{overflow: 'hidden', background: C.redDark}}>
    <Img
      src={src}
      style={{
        position: 'absolute',
        inset: -30,
        width: 1980,
        height: 1140,
        objectFit: 'cover',
        transform: `translate(${camera * -18}px, ${camera * -8}px) scale(${1.02 + camera * 0.025})`,
        filter:
          mood === 'dry'
            ? `grayscale(.62) sepia(.34) saturate(.58) brightness(${0.86 - shade * 0.08}) contrast(1.08)`
            : 'saturate(.9) contrast(1.025)',
      }}
    />
    <AbsoluteFill
      style={{
        background:
          mood === 'dry'
            ? 'linear-gradient(180deg, rgba(68,48,35,.13), rgba(62,34,25,.24))'
            : 'linear-gradient(90deg, rgba(78,35,18,.06), transparent 32%, transparent 72%, rgba(83,31,18,.08))',
      }}
    />
  </AbsoluteFill>
);

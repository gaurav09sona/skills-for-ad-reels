import React from 'react';
import {useCurrentFrame} from 'remotion';
import {C} from '../style/palette';
import {clamp} from '../lib/anim';

/**
 * 撕边纸标签：宋体大标题 + 苹方小注，从下方淡入、微微一转。
 * 国风片里给一幕"贴个说明"的通用元件。
 *
 * - title：大字标题（≤4 字自动加宽字距）
 * - note：底下一行小注（可空）
 * - from：第几帧开始淡入
 * - x/y/width：绝对定位与宽度
 */
export const PaperTag: React.FC<{
  title: string;
  note?: string;
  from?: number;
  x?: number;
  y?: number;
  width?: number;
  align?: 'left' | 'center';
}> = ({title, note, from = 0, x = 112, y = 82, width = 520, align = 'left'}) => {
  const frame = useCurrentFrame();
  const reveal = clamp(frame, [from, from + 18], [0, 1]);
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width,
        zIndex: 45,
        padding: '22px 34px 20px',
        boxSizing: 'border-box',
        textAlign: align,
        color: C.ink,
        background: C.paperLight,
        border: `3px solid ${C.ink}`,
        clipPath:
          'polygon(1% 8%, 10% 3%, 26% 6%, 42% 1%, 59% 5%, 78% 2%, 99% 7%, 97% 91%, 82% 97%, 65% 94%, 47% 99%, 29% 95%, 13% 99%, 2% 90%)',
        boxShadow: '10px 12px 0 rgba(49,26,18,.2)',
        opacity: reveal,
        transform: `translateY(${22 * (1 - reveal)}px) rotate(${-1.4 * (1 - reveal)}deg)`,
      }}
    >
      <div
        style={{
          color: C.red,
          fontFamily: '"Songti SC", "STSong", serif',
          fontSize: 62,
          lineHeight: 1,
          fontWeight: 900,
          letterSpacing: title.length <= 4 ? 10 : 3,
        }}
      >
        {title}
      </div>
      {note ? (
        <div
          style={{
            marginTop: 11,
            fontFamily: '"PingFang SC", sans-serif',
            fontSize: 21,
            lineHeight: 1.2,
            fontWeight: 700,
            letterSpacing: 2,
          }}
        >
          {note}
        </div>
      ) : null}
    </div>
  );
};

import React from 'react';
import {useCurrentFrame} from 'remotion';
import {clamp} from '../lib/anim';

/**
 * 底部字幕：四向墨色描边 + 淡入。
 * 中文由浏览器按系统字体渲染，写什么就是什么，不会像 AI 生图那样出错字。
 *
 * - from：第几帧开始淡入
 */
export const StoryCaption: React.FC<{children: React.ReactNode; from?: number}> = ({
  children,
  from = 12,
}) => {
  const frame = useCurrentFrame();
  const opacity = clamp(frame, [from, from + 10], [0, 1]);
  return (
    <div
      style={{
        position: 'absolute',
        left: 130,
        right: 130,
        bottom: 34,
        zIndex: 80,
        textAlign: 'center',
        color: '#fff8e9',
        fontFamily: '"PingFang SC", sans-serif',
        fontSize: 40,
        lineHeight: 1.2,
        fontWeight: 760,
        letterSpacing: 1.2,
        opacity,
        transform: `translateY(${13 * (1 - opacity)}px)`,
        textShadow:
          '-3px -3px 0 #211713, 3px -3px 0 #211713, -3px 3px 0 #211713, 3px 3px 0 #211713, 0 8px 14px rgba(0,0,0,.55)',
      }}
    >
      {children}
    </div>
  );
};

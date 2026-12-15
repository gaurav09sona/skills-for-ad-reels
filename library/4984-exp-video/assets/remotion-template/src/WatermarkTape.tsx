import React from 'react';
import {C} from './theme';

// 做旧纸胶带：盖住关键帧左下角约 120x40px 的 "AI生成" 水印
// 源图 2048x1152 缩放到 1920x1080 后水印约 112x37px，胶带做更大一圈稳妥覆盖
export const WatermarkTape: React.FC = () => (
  <div
    style={{
      position: 'absolute',
      left: 4,
      bottom: 10,
      width: 190,
      height: 66,
      opacity: 0.96,
      transform: 'rotate(-3.5deg)',
      clipPath:
        'polygon(2% 8%, 12% 2%, 45% 5%, 78% 1%, 97% 6%, 100% 30%, 98% 62%, 100% 92%, 80% 98%, 50% 94%, 18% 99%, 2% 93%, 0% 60%, 2% 30%)',
      boxShadow: '2px 3px 0 rgba(26,26,26,0.25)',
      // 芥末黄底 + 胶带纸纹（合并为一个 backgroundImage，避免简写被覆盖）
      backgroundImage: `radial-gradient(circle, rgba(26,26,26,0.08) 1px, transparent 1.2px), linear-gradient(175deg, ${C.mustard} 0%, #D9A92B 100%)`,
      backgroundSize: '7px 7px, 100% 100%',
    }}
  />
);

# 脱敏版对话开场台使用说明

模板提供了通用组件 `DialogueStage`（位于 `src/components/Scenes.tsx`）和 `DialogueAvatar`（位于 `src/components/DialogueAvatar.tsx`），适用于稿件本身带有「提问 → 常见错误思路 → 纠偏追问」开场结构的知识类视频。

普通科普稿件若没有对话情节，从核心问题或机制动画开场即可，不要为了套用组件额外补写对话台词。

## 默认行为与自定义头像

- **零素材开箱即用**：不传 `src` 时，左右两侧自动使用内置的几何 SVG 角色头像，左侧蓝色面向右（提问者），右侧铁锈橙面向左（回答者）。
- **替换为用户自己的头像**：将图片放到项目 `public/images/` 后，在 `left.src` 或 `right.src` 传入相对路径（例如 `'images/host.png'`），组件会自动按圆形居中裁切并保留头顶空间。
- 说话高亮靠外圈光晕和边框颜色变化表达，不做无音素依据的假口型动画。

## 使用示例

中央演示区建议放在 `x: 470–1450` 之间，避开左右两侧头像区域：

```tsx
import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {C, card} from './components';
import {DialogueStage} from './components/Scenes';

export const OpeningScene: React.FC<{
  events: {guess: number; reject: number; why: number};
}> = ({events}) => {
  const f = useCurrentFrame();
  const guessing = f >= events.guess && f < events.reject;
  const rejected = f >= events.reject;
  const exit = interpolate(f, [events.reject + 6, events.reject + 28], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <DialogueStage
      title="问题引入"
      leftActive={!guessing}
      rightActive={guessing}
      rightExit={exit}
      left={{name: '提问者', role: '抛出问题'}}
      right={{name: '回答者', role: '常见思路'}}
    >
      <div
        style={{
          ...card,
          position: 'absolute',
          left: 520,
          width: 880,
          top: 340,
          padding: '36px 44px',
          borderColor: rejected ? C.rust : C.blue,
          textAlign: 'center',
        }}
      >
        <div style={{fontSize: 40, fontWeight: 700, color: rejected ? C.rust : C.ink}}>
          {rejected ? '仅靠黑名单过滤无法防住绕过' : '如何隔离 Agent 执行环境？'}
        </div>
      </div>
    </DialogueStage>
  );
};
```

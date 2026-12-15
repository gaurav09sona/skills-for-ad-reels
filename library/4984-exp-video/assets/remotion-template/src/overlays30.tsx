import React from 'react';
import {C} from './theme';
import {TornCard} from './TornCard';

// 30s 版镜头2 文字卡："140万亿 token/日" + "三年 ×1000 · 调用量反超美国"
export const Overlay2b: React.FC = () => (
  <TornCard rotate={1.4} width={980}>
    <div style={{display: 'flex', alignItems: 'baseline', gap: 20}}>
      <span
        style={{
          fontSize: 110,
          fontWeight: 900,
          color: C.ink,
          lineHeight: 1,
          letterSpacing: -2,
        }}
      >
        140<span style={{fontSize: 60}}>万亿</span>
      </span>
      <span style={{fontSize: 48, fontWeight: 900, color: C.teal}}>
        token/日
      </span>
    </div>
    <div
      style={{
        fontSize: 38,
        fontWeight: 900,
        color: C.brick,
        marginTop: 14,
      }}
    >
      三年 ×1000 · 调用量反超美国
    </div>
    <div style={{fontSize: 22, fontWeight: 400, opacity: 0.72, marginTop: 10}}>
      来源：国金证券 / 虎嗅
    </div>
  </TornCard>
);

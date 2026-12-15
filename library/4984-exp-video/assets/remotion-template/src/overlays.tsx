import React from 'react';
import {useCurrentFrame} from 'remotion';
import {C, FONT, popProgress, quantize} from './theme';
import {TornCard} from './TornCard';

const Source: React.FC<{text: string}> = ({text}) => (
  <div style={{fontSize: 22, fontWeight: 400, opacity: 0.72, marginTop: 10}}>
    {text}
  </div>
);

// ── 镜头1：大数字卡片 2.7% ─────────────────────────────
export const Overlay1: React.FC = () => (
  <TornCard rotate={-1.6} width={760}>
    <div
      style={{
        fontSize: 150,
        fontWeight: 900,
        color: C.brick,
        lineHeight: 1,
        letterSpacing: -2,
      }}
    >
      2.7%
    </div>
    <div style={{fontSize: 32, fontWeight: 700, marginTop: 12}}>
      中美顶级模型性能差距
    </div>
    <Source text="来源：斯坦福 HAI《2026 年 AI 指数报告》" />
  </TornCard>
);

// ── 镜头2：风格化上升曲线 + 140万亿 token/日 ───────────
const RiseCurve: React.FC = () => {
  const frame = useCurrentFrame();
  // 曲线绘制进度，10 档定格
  const p = quantize((frame - 6) / 40, 10);
  return (
    <svg width={520} height={190} viewBox="0 0 520 190">
      <path
        d="M 10 170 C 120 165, 200 150, 270 120 C 340 90, 420 55, 505 12"
        fill="none"
        stroke={C.brick}
        strokeWidth={10}
        strokeLinecap="round"
        strokeDasharray={600}
        strokeDashoffset={600 * (1 - p)}
      />
      {/* 箭头 */}
      <path
        d="M 505 12 L 470 14 M 505 12 L 492 44"
        stroke={C.brick}
        strokeWidth={10}
        strokeLinecap="round"
        opacity={p >= 1 ? 1 : 0}
      />
      {/* 装饰刻度点（无坐标轴） */}
      {[60, 160, 260, 360].map((x, i) => (
        <circle key={i} cx={x} cy={176} r={5} fill={C.ink} opacity={0.35} />
      ))}
    </svg>
  );
};

export const Overlay2: React.FC = () => (
  <TornCard rotate={1.4} width={900}>
    <div style={{display: 'flex', alignItems: 'center', gap: 36}}>
      <RiseCurve />
      <div>
        <div
          style={{
            fontSize: 76,
            fontWeight: 900,
            color: C.ink,
            lineHeight: 1.05,
          }}
        >
          140<span style={{fontSize: 44}}>万亿</span>{' '}
          <span style={{fontSize: 40, color: C.teal}}>token/日</span>
        </div>
        <div
          style={{
            fontSize: 46,
            fontWeight: 900,
            color: C.brick,
            marginTop: 8,
          }}
        >
          ×1000
          <span style={{fontSize: 26, fontWeight: 700, color: C.ink}}>
            （对比 2024 年初）
          </span>
        </div>
      </div>
    </div>
    <Source text="来源：国金证券" />
  </TornCard>
);

// ── 镜头3：双线收敛示意图 ─────────────────────────────
export const Overlay3: React.FC = () => {
  const frame = useCurrentFrame();
  const p = quantize((frame - 6) / 44, 11);
  return (
    <TornCard rotate={-1.2} width={920}>
      <div style={{position: 'relative'}}>
        {/* 角落"示意图"标注 */}
        <div
          style={{
            position: 'absolute',
            right: 0,
            top: -14,
            fontSize: 20,
            fontWeight: 700,
            color: C.white,
            background: C.ink,
            padding: '4px 14px',
            transform: 'rotate(2deg)',
          }}
        >
          示意图
        </div>
        <svg width={820} height={220} viewBox="0 0 820 220">
          <defs>
            <clipPath id="gap-reveal">
              {/* 定格生长揭示（避免与虚线图案冲突） */}
              <rect x={0} y={0} width={820 * p} height={220} />
            </clipPath>
          </defs>
          <g clipPath="url(#gap-reveal)">
            {/* 红线（上方收敛） */}
            <path
              d="M 20 30 C 260 34, 460 60, 640 96"
              fill="none"
              stroke={C.brick}
              strokeWidth={8}
              strokeDasharray="16 12"
              strokeLinecap="round"
            />
            {/* 墨线（下方收敛），末端与红线留小缝隙 */}
            <path
              d="M 20 190 C 260 186, 460 150, 640 122"
              fill="none"
              stroke={C.ink}
              strokeWidth={8}
              strokeDasharray="16 12"
              strokeLinecap="round"
            />
          </g>
          {/* 缝隙标注 3–6 个月 */}
          <g opacity={p >= 1 ? 1 : 0}>
            <line
              x1={648}
              y1={96}
              x2={648}
              y2={122}
              stroke={C.teal}
              strokeWidth={4}
            />
            <rect
              x={662}
              y={88}
              width={140}
              height={44}
              fill={C.mustard}
              transform="rotate(-1.5 732 110)"
            />
            <text
              x={732}
              y={118}
              textAnchor="middle"
              fontSize={26}
              fontWeight={900}
              fill={C.ink}
              fontFamily={FONT}
            >
              3–6 个月
            </text>
          </g>
        </svg>
        <div style={{display: 'flex', gap: 40, fontSize: 26, fontWeight: 700}}>
          <span style={{color: C.brick}}>— 美国顶级模型</span>
          <span>— 中国顶级模型</span>
        </div>
        <Source text="来源：DeepSeek 技术报告" />
      </div>
    </TornCard>
  );
};

// ── 镜头4：价格对比条 ─────────────────────────────────
export const Overlay4: React.FC = () => {
  const frame = useCurrentFrame();
  const p1 = quantize((frame - 8) / 18, 6);
  const p2 = quantize((frame - 16) / 24, 6);
  return (
    <TornCard rotate={1.8} width={940}>
      <div
        style={{
          fontSize: 64,
          fontWeight: 900,
          color: C.brick,
          lineHeight: 1,
          marginBottom: 22,
        }}
      >
        1/7 的价格
      </div>
      {/* DeepSeek V4 */}
      <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
        <div style={{width: 210, fontSize: 28, fontWeight: 700}}>
          DeepSeek V4
        </div>
        <div
          style={{
            height: 44,
            width: 118 * p1,
            background: C.teal,
            clipPath:
              'polygon(0 6%, 96% 0, 100% 22%, 97% 96%, 0 100%, 2% 50%)',
          }}
        />
        <div style={{fontSize: 34, fontWeight: 900, color: C.teal}}>
          ¥3<span style={{fontSize: 20}}> / 百万token</span>
        </div>
      </div>
      {/* Claude Opus */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 16,
          marginTop: 16,
        }}
      >
        <div style={{width: 210, fontSize: 28, fontWeight: 700}}>
          Claude Opus
        </div>
        <div
          style={{
            height: 44,
            width: 826 * p2 * 0.55,
            background: C.brick,
            clipPath:
              'polygon(0 0, 98% 4%, 100% 30%, 99% 100%, 0 94%, 1% 45%)',
          }}
        />
        <div style={{fontSize: 34, fontWeight: 900, color: C.brick}}>
          ≈$25<span style={{fontSize: 20}}> / 百万token</span>
        </div>
      </div>
      <Source text="来源：官方定价页" />
    </TornCard>
  );
};

// ── 镜头5：排名变化 + 涨价标签 ─────────────────────────
const PriceTag: React.FC<{
  pct: string;
  name: string;
  delay: number;
  rotate: number;
  color: string;
}> = ({pct, name, delay, rotate, color}) => {
  const frame = useCurrentFrame();
  const p = popProgress(frame, delay);
  return (
    <div
      style={{
        transform: `scale(${0.5 + 0.5 * p}) rotate(${rotate}deg)`,
        opacity: p === 0 ? 0 : 1,
        background: color,
        color: C.white,
        padding: '12px 18px',
        clipPath:
          'polygon(4% 0, 96% 3%, 100% 30%, 97% 100%, 3% 96%, 0 28%)',
        textAlign: 'center',
        boxShadow: '3px 4px 0 rgba(26,26,26,0.3)',
      }}
    >
      <div style={{fontSize: 40, fontWeight: 900, lineHeight: 1}}>{pct}</div>
      <div style={{fontSize: 24, fontWeight: 700, marginTop: 4}}>{name}</div>
    </div>
  );
};

export const Overlay5: React.FC = () => (
  <TornCard rotate={-1.8} width={1180}>
    <div style={{display: 'flex', alignItems: 'center', gap: 32}}>
      <div>
        <div
          style={{
            fontSize: 96,
            fontWeight: 900,
            color: C.ink,
            lineHeight: 1,
            whiteSpace: 'nowrap',
          }}
        >
          3 <span style={{color: C.brick}}>→</span> 17
        </div>
        <div style={{fontSize: 25, fontWeight: 700, marginTop: 8}}>
          OpenRouter 全球调用量排名
        </div>
      </div>
      <div style={{display: 'flex', gap: 14}}>
        <PriceTag pct="+83%" name="智谱" delay={10} rotate={-2} color={C.brick} />
        <PriceTag
          pct="+463%"
          name="腾讯混元"
          delay={18}
          rotate={1.5}
          color={C.ink}
        />
        <PriceTag
          pct="+34%"
          name="阿里云"
          delay={26}
          rotate={-1}
          color={C.teal}
        />
      </div>
    </div>
    <Source text="来源：虎嗅 / 公开报道" />
  </TornCard>
);

// ── 镜头6：片尾卡（定格弹出式逐行出现）─────────────────
export const Overlay6: React.FC = () => {
  const frame = useCurrentFrame();
  const lines: Array<{text: string; size: number; color: string; delay: number}> = [
    {text: '差距只剩 2.7%，', size: 84, color: C.ink, delay: 6},
    {text: '国产大模型', size: 84, color: C.brick, delay: 26},
    {text: '为什么还是不赚钱？', size: 84, color: C.brick, delay: 46},
  ];
  return (
    <TornCard rotate={-0.8} width={1240} style={{marginBottom: 40}}>
      <div style={{textAlign: 'center', padding: '10px 0'}}>
        {lines.map((l, i) => {
          const p = popProgress(frame, l.delay);
          return (
            <div
              key={i}
              style={{
                fontSize: l.size,
                fontWeight: 900,
                color: l.color,
                lineHeight: 1.3,
                transform: `scale(${0.6 + 0.4 * p})`,
                opacity: p === 0 ? 0 : 1,
              }}
            >
              {l.text}
            </div>
          );
        })}
        <div
          style={{
            marginTop: 22,
            fontSize: 24,
            fontWeight: 700,
            opacity: popProgress(frame, 68) * 0.7,
          }}
        >
          — 完 —
        </div>
      </div>
    </TornCard>
  );
};

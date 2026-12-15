import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import {LayeredScene} from './LayeredScene';
import {FloatLayer} from './FloatLayer';
import {HammerSmash} from './HammerSmash';
import {
  Overlay1,
  Overlay3,
  Overlay4,
  Overlay5,
  Overlay6,
} from './overlays';
import {Overlay2b} from './overlays30';

const SCENE = 150;

// 底部居中的文字卡容器（在 popAt 帧进入，定格弹出由卡片自身完成）
const BottomCard: React.FC<{popAt: number; children: React.ReactNode}> = ({
  popAt,
  children,
}) => (
  <Sequence from={popAt} durationInFrames={SCENE - popAt}>
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        bottom: 52,
        display: 'flex',
        justifyContent: 'center',
        pointerEvents: 'none',
        zIndex: 10,
      }}
    >
      {children}
    </div>
  </Sequence>
);

// ── 场景1 钩子：双人赛跑 → 2.7% 大数字卡 ──────────────
const Scene1 = () => (
  <LayeredScene bg="bg1.png">
    <FloatLayer
      src="runner_black.png"
      left={110}
      top={360}
      width={360}
      delay={6}
      rotate={-2}
      parallax={1.03}
      driftX={30}
      bobAmp={4}
    />
    <FloatLayer
      src="runner_red.png"
      left={600}
      top={310}
      width={430}
      delay={16}
      rotate={1.5}
      parallax={1.05}
      driftX={55}
      bobAmp={6}
      bobPhase={4}
    />
    <BottomCard popAt={55}>
      <Overlay1 />
    </BottomCard>
  </LayeredScene>
);

// ── 场景2 崛起：领奖台 → 140万亿 token/日 ─────────────
const Scene2 = () => (
  <LayeredScene bg="bg2.png">
    <FloatLayer
      src="podiums.png"
      left={420}
      top={230}
      width={900}
      delay={8}
      rotate={-1}
      parallax={1.04}
      driftX={12}
      bobAmp={4}
    />
    <BottomCard popAt={50}>
      <Overlay2b />
    </BottomCard>
  </LayeredScene>
);

// ── 场景3 差距收敛：放大镜悬在缝隙上 → 收敛示意卡 ─────
const Scene3 = () => (
  <LayeredScene bg="bg3.png">
    <FloatLayer
      src="magnifier.png"
      left={1120}
      top={110}
      width={340}
      delay={8}
      rotate={-6}
      parallax={1.05}
      driftX={-24}
      bobAmp={8}
    />
    <BottomCard popAt={50}>
      <Overlay3 />
    </BottomCard>
  </LayeredScene>
);

// ── 场景4 价格战：锤砸价签 → 价格对比条 ───────────────
const Scene4 = () => (
  <LayeredScene bg="bg4.png">
    <HammerSmash />
    <BottomCard popAt={88}>
      <Overlay4 />
    </BottomCard>
  </LayeredScene>
);

// ── 场景5 盈利危机：会计+账本 → 3→17 与涨价标签 ──────
const Scene5 = () => (
  <LayeredScene bg="bg5.png">
    <FloatLayer
      src="ledger.png"
      left={860}
      top={280}
      width={800}
      delay={8}
      rotate={1}
      parallax={1.04}
      driftX={-16}
      bobAmp={4}
    />
    <FloatLayer
      src="accountant.png"
      left={190}
      top={310}
      width={640}
      delay={18}
      rotate={-1.5}
      parallax={1.05}
      driftX={22}
      bobAmp={5}
      bobPhase={3}
    />
    <BottomCard popAt={58}>
      <Overlay5 />
    </BottomCard>
  </LayeredScene>
);

// ── 场景6 收尾：天平+主持人 → 片尾标题卡 ─────────────
const Scene6 = () => (
  <LayeredScene bg="bg6.png">
    <FloatLayer
      src="scale.png"
      left={700}
      top={100}
      width={640}
      delay={8}
      rotate={0}
      parallax={1.04}
      driftX={-12}
      bobAmp={5}
    />
    <FloatLayer
      src="presenter.png"
      left={120}
      top={310}
      width={640}
      delay={18}
      rotate={-1}
      parallax={1.05}
      driftX={18}
      bobAmp={4}
      bobPhase={5}
    />
    <BottomCard popAt={36}>
      <Overlay6 />
    </BottomCard>
  </LayeredScene>
);

const SCENES = [Scene1, Scene2, Scene3, Scene4, Scene5, Scene6];

export const TOTAL_30S = SCENE * SCENES.length; // 900

export const LlmmExplainer30s: React.FC = () => (
  <AbsoluteFill style={{background: '#111'}}>
    {SCENES.map((S, i) => (
      <Sequence key={i} from={i * SCENE} durationInFrames={SCENE}>
        <S />
      </Sequence>
    ))}

    {/* BGM：22s 循环铺满 30s，音量 0.25，结尾 1s 淡出 */}
    <Sequence from={0} durationInFrames={660}>
      <Audio src={staticFile('bgm.mp3')} volume={0.25} />
    </Sequence>
    <Sequence from={660} durationInFrames={240}>
      <Audio
        src={staticFile('bgm.mp3')}
        volume={(f) =>
          f < 210 ? 0.25 : 0.25 * Math.max(0, 1 - (f - 210) / 30)
        }
      />
    </Sequence>
  </AbsoluteFill>
);

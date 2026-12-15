import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
} from 'remotion';

/** 已发布的 88 秒横版《江雪》案例，沿用原成片的分镜、素材和音频时间轴。 */
export const POEM_JIANG_XUE_DURATION = 2640;

const C = {
  ink: '#211b18',
  inkSoft: '#47545a',
  paper: '#f5ead4',
  paperDark: '#d9c7a8',
  red: '#9b2d25',
  redDark: '#4f1e1a',
  snow: '#f7f4ec',
};

const clamp = (frame: number, input: number[], output: number[]) =>
  interpolate(frame, input, output, {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

const Snowfall: React.FC<{count?: number; speed?: number; opacity?: number}> = ({
  count = 52,
  speed = 1,
  opacity = 0.7,
}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{zIndex: 46, pointerEvents: 'none'}}>
      {Array.from({length: count}).map((_, index) => {
        const x = (index * 271 + 83) % 1980;
        const y0 = (index * 167 + 29) % 1170;
        const y = ((y0 + frame * speed * (1.1 + (index % 5) * 0.27)) % 1170) - 45;
        const drift = Math.sin(frame / 24 + index * 1.6) * (11 + (index % 4) * 6);
        const size = 3 + (index % 5) * 1.55;
        return (
          <div
            key={index}
            style={{
              position: 'absolute',
              left: x + drift,
              top: y,
              width: size,
              height: size,
              borderRadius: '50%',
              background: C.snow,
              opacity: opacity * (0.46 + (index % 4) * 0.14),
              boxShadow: '0 0 4px rgba(255,255,255,.52)',
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const BookPageOpenV5: React.FC = () => {
  const frame = useCurrentFrame();
  const pageTurn = spring({
    fps: 30,
    frame,
    durationInFrames: 38,
    config: {damping: 17, stiffness: 105, mass: 0.92},
  });
  const bookFade = 1 - clamp(frame, [22, 50], [0, 1]);
  return (
    <AbsoluteFill style={{zIndex: 150, pointerEvents: 'none', overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          opacity: bookFade,
          background:
            'linear-gradient(90deg, rgba(247,240,220,.05) 0%, rgba(247,240,220,.02) 42%, rgba(58,42,34,.11) 49.6%, rgba(247,240,220,.12) 50.4%, rgba(247,240,220,.03) 60%, rgba(247,240,220,.02) 100%)',
          boxShadow: 'inset 0 0 85px rgba(76,53,38,.12)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 954,
          top: -20,
          width: 12,
          height: 1120,
          opacity: bookFade * 0.7,
          background: 'linear-gradient(90deg, rgba(58,42,34,.22), rgba(247,240,220,.55), rgba(58,42,34,.12))',
          boxShadow: '18px 0 32px rgba(45,31,25,.13), -14px 0 28px rgba(45,31,25,.1)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 915 + pageTurn * 1120,
          top: -85 - pageTurn * 25,
          width: 390,
          height: 1260,
          opacity: 1 - clamp(frame, [28, 48], [0, 1]),
          background:
            'linear-gradient(90deg, rgba(42,30,25,.16) 0%, rgba(247,240,220,.76) 22%, rgba(247,240,220,.32) 48%, rgba(247,240,220,0) 100%)',
          filter: 'drop-shadow(-22px 8px 28px rgba(42,30,25,.18))',
          transformOrigin: '0 50%',
          transform: `skewY(${-2 + pageTurn * 5}deg) rotate(${pageTurn * 3}deg)`,
          clipPath: 'polygon(0 1%, 78% 0, 100% 3%, 91% 98%, 72% 100%, 0 99%)',
        }}
      />
    </AbsoluteFill>
  );
};

const SnowWorldV4: React.FC<{full?: boolean}> = ({full = false}) => {
  const frame = useCurrentFrame();
  const searchWhip =
    clamp(frame, [270, 300, 330], [0, -38, 0]) +
    clamp(frame, [342, 370, 398], [0, 42, 0]);
  const discoverZoom = clamp(frame, [685, 820, 965], [0, 0.17, 0.31]);
  const continuationZoom = clamp(
    frame,
    [965, 1110, 1320, 1460, 1600, 1760, 2050, 2280, 2640],
    [0.31, 0.42, 0.08, 0.14, 0.22, 0.38, 0.34, 0.18, 0.04],
  );
  const cameraZoom = full && frame > 965 ? continuationZoom : discoverZoom;
  const continuationX = full
    ? clamp(frame, [965, 1320, 1600, 1760, 2280, 2640], [0, 45, -30, -140, -80, 0])
    : 0;
  const quiet = Math.max(
    clamp(frame, [558, 690], [0, 1]),
    full ? clamp(frame, [1760, 2050, 2240, 2640], [0, 0.8, 0.72, 0.28]) : 0,
  );
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#cfdde0'}}>
      <Img
        src={staticFile('style/poem-jiang-xue/snow-river-plate.png')}
        style={{
          position: 'absolute',
          left: -46 + searchWhip - cameraZoom * 105 + continuationX,
          top: -30 - cameraZoom * 34,
          width: 2010,
          height: 1135,
          objectFit: 'cover',
          transform: `scale(${1.02 + cameraZoom})`,
          filter: `saturate(${0.8 - quiet * 0.08}) contrast(1.04) brightness(${0.99 - quiet * 0.08})`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, rgba(75,101,115,${0.13 + quiet * 0.1}), rgba(238,236,226,.04))`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: -80,
          right: -80,
          bottom: -135,
          height: 420,
          borderRadius: '52% 48% 0 0',
          background: 'rgba(247,244,236,.84)',
          boxShadow: 'inset 0 24px 34px rgba(102,122,132,.08)',
        }}
      />
    </AbsoluteFill>
  );
};

const readerAsset = (name: string) => `style/poem-jiang-xue/reader-v4/layers/${name}.png`;

const PaperReaderTrack: React.FC<{full?: boolean}> = ({full = false}) => {
  const frame = useCurrentFrame();
  const poses = [
    {src: 'reader-falling', from: 0, to: 158, x: 330, y: 410, width: 430, role: 'fall'},
    {src: 'reader-looking', from: 145, to: 282, x: 305, y: 355, width: 258, role: 'stand'},
    {src: 'reader-calling', from: 270, to: 412, x: 310, y: 355, width: 260, role: 'stand'},
    {src: 'reader-footprints', from: 400, to: 570, x: 260, y: 550, width: 365, role: 'crouch'},
    {src: 'reader-quiet', from: 558, to: 697, x: 322, y: 388, width: 235, role: 'stand'},
    {src: 'reader-pointing', from: 685, to: 810, x: 270, y: 428, width: 390, role: 'point'},
    {src: 'reader-quiet', from: 798, to: full ? 1340 : 990, x: 235, y: 472, width: 205, role: 'final'},
  ] as const;
  return (
    <>
      {poses.map((pose, index) => {
        const visible = clamp(
          frame,
          [pose.from, pose.from + 10, pose.to - 10, pose.to],
          [0, 1, 1, 0],
        );
        const local = Math.max(0, frame - pose.from);
        const entrance = full && pose.role === 'fall' ? clamp(frame, [28, 58], [0, 1]) : 1;
        const fallProgress = pose.role === 'fall' ? clamp(frame, [0, 105], [0, 1]) : 1;
        const x = pose.role === 'fall' ? -230 + fallProgress * 560 : pose.x;
        const y = pose.role === 'fall' ? -180 + fallProgress * 590 : pose.y;
        const settle = pose.role === 'fall' ? Math.sin(clamp(frame, [75, 135], [0, Math.PI * 2])) * 7 : 0;
        const idle = pose.role === 'fall' ? 0 : Math.sin(local / 20 + index) * 2.2;
        const rotate =
          pose.role === 'fall'
            ? -13 + fallProgress * 15 + settle * 0.2
            : (pose.role === 'point' ? -1.2 : pose.role === 'crouch' ? 0.8 : 0) + idle * 0.16;
        return (
          <Img
            key={`${pose.src}-${pose.from}`}
            src={staticFile(readerAsset(pose.src))}
            style={{
              position: 'absolute',
              left: x,
              top: y + idle + settle,
              zIndex: pose.role === 'final' ? 51 : 63,
              width: pose.width,
              height: 'auto',
              opacity: visible * entrance * (pose.role === 'final' ? 0.82 : 1),
              transformOrigin: '50% 100%',
              transform: `rotate(${rotate}deg) scale(${pose.role === 'fall' ? 0.9 + fallProgress * 0.1 : 1})`,
              filter:
                'drop-shadow(0 3px 0 rgba(250,241,218,.6)) drop-shadow(0 18px 14px rgba(40,51,55,.28))',
            }}
          />
        );
      })}
    </>
  );
};

const FootprintsV4: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <div style={{position: 'absolute', left: 455, top: 755, zIndex: 57, width: 680, height: 190}}>
      {Array.from({length: 8}).map((_, index) => {
        const entered = clamp(frame, [380 + index * 4, 400 + index * 4], [0, 1]);
        const covered = clamp(frame, [430 + index * 12, 454 + index * 12], [0, 1]);
        return (
          <div
            key={index}
            style={{
              position: 'absolute',
              left: index * 72,
              top: 91 - index * 6 + (index % 2) * 36,
              width: 27,
              height: 49,
              borderRadius: '54% 46% 60% 40%',
              background: C.inkSoft,
              opacity: entered * (1 - covered) * 0.5,
              transform: `rotate(${index % 2 ? 20 : -17}deg) scale(${1 - covered * 0.3})`,
              boxShadow: `0 0 0 ${covered * 18}px rgba(247,244,236,${covered * 0.88})`,
            }}
          />
        );
      })}
    </div>
  );
};

const DiscoveryV4: React.FC<{full?: boolean}> = ({full = false}) => {
  const frame = useCurrentFrame();
  const dot = clamp(frame, [700, 725], [0, 1]) * (1 - clamp(frame, [792, 825], [0, 1]));
  const boat = clamp(frame, [795, 925], [0, 1]);
  const continuationFade = full ? 1 - clamp(frame, [1185, 1305], [0, 1]) : 1;
  return (
    <>
      <div
        style={{
          position: 'absolute',
          left: 1370,
          top: 608,
          zIndex: 54,
          width: 24,
          height: 24,
          borderRadius: '50%',
          background: C.ink,
          opacity: dot,
          transform: `scale(${0.72 + Math.sin(frame / 6) * 0.08})`,
          boxShadow: `0 0 0 ${17 + Math.sin(frame / 6) * 6}px rgba(155,45,37,.11)`,
        }}
      />
      <Img
        src={staticFile('style/poem-jiang-xue/layers/fisherman-boat.png')}
        style={{
          position: 'absolute',
          left: 1354 - boat * 500,
          top: 598 - boat * 88,
          zIndex: 53,
          width: 60 + boat * 690,
          opacity: boat * continuationFade,
          filter: `drop-shadow(0 ${5 + boat * 10}px ${7 + boat * 8}px rgba(40,52,56,.3))`,
          transform: `translateY(${Math.sin(frame / 21) * (1 + boat * 1.4)}px)`,
        }}
      />
    </>
  );
};

const CaptionV4: React.FC = () => {
  const frame = useCurrentFrame();
  const captions = [
    {from: 8, to: 148, text: '一页书刚翻开，雪就从纸上落了下来。'},
    {from: 150, to: 266, text: '一个赶路的读书人，被风吹进了画里。'},
    {from: 270, to: 396, text: '他喊了一声。没有鸟，也没有人回答。'},
    {from: 400, to: 554, text: '就连身后的脚印，也被雪一枚一枚盖住。'},
    {from: 558, to: 681, text: '整个世界，安静得只剩风声。'},
    {from: 685, to: 795, text: '可江心那个黑点，还在动。'},
    {from: 798, to: 975, text: '不是石头。是一叶小船。船上，坐着一个人。'},
  ];
  const current = captions.find((item) => frame >= item.from && frame < item.to);
  if (!current) return null;
  const reveal = clamp(frame, [current.from, current.from + 9], [0, 1]);
  return (
    <div
      style={{
        position: 'absolute',
        left: 165,
        right: 165,
        bottom: 50,
        zIndex: 120,
        color: '#fffaf0',
        textAlign: 'center',
        fontFamily: '"PingFang SC", sans-serif',
        fontSize: 39,
        lineHeight: 1.25,
        fontWeight: 790,
        letterSpacing: 1.2,
        opacity: reveal,
        transform: `translateY(${13 * (1 - reveal)}px)`,
        textShadow:
          '-3px -3px 0 #211b18, 3px -3px 0 #211b18, -3px 3px 0 #211b18, 3px 3px 0 #211b18, 0 7px 16px rgba(0,0,0,.55)',
      }}
    >
      {current.text}
    </div>
  );
};

const InkBirdV5: React.FC<{x: number; y: number; scale: number; delay: number}> = ({
  x,
  y,
  scale,
  delay,
}) => {
  const frame = useCurrentFrame();
  const flight = clamp(frame, [1320 + delay, 1432 + delay], [0, 1]);
  const visible = clamp(
    frame,
    [1308 + delay, 1324 + delay, 1402 + delay, 1438 + delay],
    [0, 1, 1, 0],
  );
  const flap = Math.sin((frame + delay) / 6.5) * 10;
  return (
    <div
      style={{
        position: 'absolute',
        left: x + flight * 310,
        top: y - flight * 155,
        zIndex: 49,
        width: 86 * scale,
        height: 42 * scale,
        opacity: visible * 0.76,
        transform: `rotate(${-7 * flight}deg)`,
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 18 * scale,
          width: 47 * scale,
          height: 5 * scale,
          borderRadius: 8,
          background: C.ink,
          transformOrigin: '100% 50%',
          transform: `rotate(${20 + flap}deg)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          right: 0,
          top: 18 * scale,
          width: 47 * scale,
          height: 5 * scale,
          borderRadius: 8,
          background: C.ink,
          transformOrigin: '0 50%',
          transform: `rotate(${-20 - flap}deg)`,
        }}
      />
    </div>
  );
};

const SnowTrailV5: React.FC = () => {
  const frame = useCurrentFrame();
  const visible = clamp(frame, [1430, 1450, 1548, 1580], [0, 1, 1, 0]);
  const cover = clamp(frame, [1465, 1548], [0, 1]);
  return (
    <svg
      viewBox="0 0 1000 300"
      style={{
        position: 'absolute',
        left: 115,
        top: 565,
        zIndex: 52,
        width: 1030,
        height: 310,
        opacity: visible,
        overflow: 'visible',
      }}
    >
      <path
        d="M70 238 C 210 176, 332 205, 442 143 S 690 104, 884 39"
        fill="none"
        stroke="rgba(71,84,90,.45)"
        strokeWidth="18"
        strokeLinecap="round"
        strokeDasharray="5 39"
        opacity={1 - cover}
      />
    </svg>
  );
};

const FishermanStudyV5: React.FC = () => {
  const frame = useCurrentFrame();
  const entered = clamp(frame, [1520, 1555], [0, 1]);
  const focus = clamp(frame, [1530, 1740], [0, 1]);
  const closing = clamp(frame, [2320, 2580], [0, 1]);
  const exit = clamp(frame, [2580, 2635], [0, 1]);
  const width = 380 + focus * 520 - closing * 470;
  return (
    <Img
      src={staticFile('style/poem-jiang-xue/layers/fisherman-boat.png')}
      style={{
        position: 'absolute',
        left: 1070 - focus * 300 + closing * 390,
        top: 620 - focus * 105 + closing * 105,
        zIndex: 56,
        width,
        height: 'auto',
        opacity: entered * (1 - exit),
        transformOrigin: '50% 76%',
        transform: `translateY(${Math.sin(frame / 24) * (1.2 - closing * 0.5)}px) rotate(${Math.sin(frame / 37) * 0.15}deg)`,
        filter: 'drop-shadow(0 15px 12px rgba(40,52,56,.26))',
      }}
    />
  );
};

const PoemColumnsV5: React.FC = () => {
  const frame = useCurrentFrame();
  const lines = [
    {text: '千山鸟飞绝', from: 1350, right: 185},
    {text: '万径人踪灭', from: 1450, right: 385},
    {text: '孤舟蓑笠翁', from: 1550, right: 585},
    {text: '独钓寒江雪', from: 1650, right: 785},
  ];
  const groupFade = 1 - clamp(frame, [2435, 2510], [0, 1]);
  return (
    <>
      {lines.map((line, index) => {
        const reveal = clamp(frame, [line.from, line.from + 24], [0, 1]) * groupFade;
        return (
          <div
            key={line.text}
            style={{
              position: 'absolute',
              right: line.right,
              top: 94 + (index % 2) * 14,
              zIndex: 76,
              height: 500,
              color: index === 3 ? C.redDark : C.ink,
              fontFamily: '"STKaiti", "Kaiti SC", serif',
              fontSize: 76,
              lineHeight: 1.05,
              fontWeight: 900,
              letterSpacing: 9,
              writingMode: 'vertical-rl',
              whiteSpace: 'nowrap',
              opacity: reveal * 0.9,
              transform: `translateY(${22 * (1 - reveal)}px) rotate(${index % 2 ? 0.5 : -0.7}deg)`,
              textShadow: '0 3px 0 rgba(247,244,236,.82)',
            }}
          >
            {line.text}
          </div>
        );
      })}
    </>
  );
};

const ReaderFarewellV5: React.FC = () => {
  const frame = useCurrentFrame();
  const bow = clamp(frame, [2250, 2280, 2390, 2415], [0, 1, 1, 0]);
  const walk = clamp(frame, [2390, 2420, 2540, 2570], [0, 1, 1, 0]);
  const walkProgress = clamp(frame, [2390, 2570], [0, 1]);
  return (
    <>
      <Img
        src={staticFile(readerAsset('reader-bow'))}
        style={{
          position: 'absolute',
          left: 180,
          top: 310,
          zIndex: 66,
          width: 305,
          height: 'auto',
          opacity: bow,
          transformOrigin: '50% 100%',
          transform: `rotate(${Math.sin(frame / 18) * 0.25}deg)`,
          filter: 'drop-shadow(0 3px 0 rgba(250,241,218,.6)) drop-shadow(0 18px 14px rgba(40,51,55,.25))',
        }}
      />
      <Img
        src={staticFile(readerAsset('reader-walking'))}
        style={{
          position: 'absolute',
          left: 205 - walkProgress * 390,
          top: 302 - walkProgress * 92 + Math.sin(frame / 8) * 2,
          zIndex: 66,
          width: 305 - walkProgress * 40,
          height: 'auto',
          opacity: walk,
          transformOrigin: '50% 100%',
          transform: `rotate(${-1.2 + Math.sin(frame / 9) * 0.5}deg)`,
          filter: 'drop-shadow(0 3px 0 rgba(250,241,218,.55)) drop-shadow(0 16px 13px rgba(40,51,55,.22))',
        }}
      />
      {Array.from({length: 5}).map((_, index) => {
        const appeared = clamp(frame, [2415 + index * 19, 2430 + index * 19], [0, 1]);
        const covered = clamp(frame, [2480 + index * 16, 2510 + index * 16], [0, 1]);
        return (
          <div
            key={index}
            style={{
              position: 'absolute',
              left: 210 - index * 70,
              top: 808 - index * 17 + (index % 2) * 23,
              zIndex: 58,
              width: 22,
              height: 40,
              borderRadius: '54% 46% 60% 40%',
              background: C.inkSoft,
              opacity: appeared * (1 - covered) * 0.42,
              transform: `rotate(${index % 2 ? 20 : -17}deg)`,
              boxShadow: `0 0 0 ${covered * 16}px rgba(247,244,236,${covered * 0.9})`,
            }}
          />
        );
      })}
    </>
  );
};

const CaptionV5Continuation: React.FC = () => {
  const frame = useCurrentFrame();
  const captions = [
    {from: 990, to: 1195, text: '那老人披着蓑衣，戴着斗笠。一根钓线，垂进寒江。'},
    {from: 1200, to: 1338, text: '读书人站在岸边，忽然想起四句诗。'},
    {from: 1350, to: 1438, text: '千山鸟飞绝。'},
    {from: 1450, to: 1538, text: '万径人踪灭。'},
    {from: 1550, to: 1630, text: '孤舟蓑笠翁。'},
    {from: 1650, to: 1745, text: '独钓寒江雪。'},
    {from: 1770, to: 1980, text: '山空了，路也空了。天地之间，只剩下这一个老人。'},
    {from: 1995, to: 2260, text: '可他不像被风雪困住。倒像在一片寂静里，稳稳地，守住了自己。'},
    {from: 2265, to: 2470, text: '读书人没有再喊。他朝江心行了一礼，转身走回风雪。'},
    {from: 2485, to: 2610, text: '唐，柳宗元，《江雪》。'},
  ];
  const current = captions.find((item) => frame >= item.from && frame < item.to);
  if (!current) return null;
  const reveal = clamp(frame, [current.from, current.from + 9], [0, 1]);
  return (
    <div
      style={{
        position: 'absolute',
        left: 165,
        right: 165,
        bottom: 50,
        zIndex: 120,
        color: '#fffaf0',
        textAlign: 'center',
        fontFamily: '"PingFang SC", sans-serif',
        fontSize: 39,
        lineHeight: 1.25,
        fontWeight: 790,
        letterSpacing: 1.2,
        opacity: reveal,
        transform: `translateY(${13 * (1 - reveal)}px)`,
        textShadow:
          '-3px -3px 0 #211b18, 3px -3px 0 #211b18, -3px 3px 0 #211b18, 3px 3px 0 #211b18, 0 7px 16px rgba(0,0,0,.55)',
      }}
    >
      {current.text}
    </div>
  );
};

const FinalColophonV5: React.FC = () => {
  const frame = useCurrentFrame();
  const reveal = clamp(frame, [2480, 2520], [0, 1]);
  return (
    <div
      style={{
        position: 'absolute',
        right: 102,
        top: 82,
        zIndex: 95,
        display: 'flex',
        alignItems: 'flex-start',
        gap: 22,
        opacity: reveal,
        transform: `translateY(${20 * (1 - reveal)}px)`,
      }}
    >
      <div
        style={{
          marginTop: 25,
          padding: '13px 18px 14px',
          color: C.ink,
          background: 'rgba(247,240,220,.88)',
          border: `2px solid ${C.ink}`,
          fontFamily: '"STSong", "Songti SC", serif',
          fontSize: 28,
          fontWeight: 800,
          letterSpacing: 4,
          boxShadow: '6px 8px 0 rgba(33,27,24,.12)',
        }}
      >
        唐 · 柳宗元
      </div>
      <div
        style={{
          padding: '17px 29px 19px',
          color: C.paper,
          background: C.redDark,
          border: `4px solid ${C.paper}`,
          boxShadow: '9px 11px 0 rgba(33,27,24,.22)',
          fontFamily: '"STKaiti", "Kaiti SC", serif',
          fontSize: 66,
          fontWeight: 900,
          letterSpacing: 12,
          transform: 'rotate(1.5deg)',
        }}
      >
        江雪
      </div>
    </div>
  );
};

const PaperReaderAudioFull: React.FC = () => {
  const voiceStarts = [8, 150, 270, 400, 558, 685, 798, 990, 1200, 1350, 1450, 1550, 1650, 1770, 1995, 2265, 2485];
  return (
    <>
      <Audio
        src={staticFile('audio/poem-jiang-xue-v4-reader/music-bed-full.wav')}
        volume={(frame) => {
          if (frame < 545) return 0.7;
          if (frame < 590) return clamp(frame, [545, 590], [0.7, 0.16]);
          if (frame < 680) return 0.16;
          if (frame < 720) return clamp(frame, [680, 720], [0.16, 0.5]);
          if (frame < 1320) return 0.5;
          if (frame < 1760) return 0.36;
          if (frame < 1970) return 0.43;
          if (frame < 2260) return 0.27;
          if (frame < 2480) return 0.34;
          return 0.22;
        }}
      />
      {voiceStarts.map((from, index) => (
        <Sequence key={from} from={from} layout="none">
          <Audio
            src={staticFile(`audio/poem-jiang-xue-v4-reader/vo-${String(index + 1).padStart(2, '0')}.mp3`)}
            volume={1.07}
          />
        </Sequence>
      ))}
      <Audio src={staticFile('audio/idiom-shou-zhu-dai-tu/paper-whoosh.wav')} volume={1.18} />
      <Audio src={staticFile('audio/premium-motion-v2/paper-slide.wav')} volume={0.76} />
      <Sequence from={74} layout="none">
        <Audio src={staticFile('audio/premium-motion-v2/lock.wav')} volume={0.18} />
      </Sequence>
      {[445, 470, 495, 520].map((from) => (
        <Sequence key={from} from={from} layout="none">
          <Audio src={staticFile('audio/premium-motion-v2/magnetic.wav')} volume={2.1} />
        </Sequence>
      ))}
      <Sequence from={535} durationInFrames={2100} layout="none">
        <Audio
          src={staticFile('audio/poem-jiang-xue-mood-v2/quiet-wind.wav')}
          volume={(frame) => {
            const globalFrame = frame + 535;
            if (globalFrame < 690) return clamp(globalFrame, [535, 580], [0, 7]);
            if (globalFrame < 1760) return 4.3;
            if (globalFrame < 2260) return 7.4;
            return 4.6;
          }}
          loop
        />
      </Sequence>
      {[1350, 1450, 1550, 1650].map((from) => (
        <Sequence key={`poem-${from}`} from={from} layout="none">
          <Audio src={staticFile('audio/premium-motion-v2/magnetic.wav')} volume={0.72} />
        </Sequence>
      ))}
      <Sequence from={2250} layout="none">
        <Audio src={staticFile('audio/premium-motion-v2/paper-slide.wav')} volume={0.22} />
      </Sequence>
      <Sequence from={2390} layout="none">
        <Audio src={staticFile('audio/idiom-shou-zhu-dai-tu/paper-whoosh.wav')} volume={0.28} />
      </Sequence>
      <Sequence from={2580} layout="none">
        <Audio src={staticFile('audio/premium-motion-v2/paper-slide.wav')} volume={0.3} />
      </Sequence>
    </>
  );
};

export const PoemJiangXue: React.FC = () => (
  <AbsoluteFill style={{overflow: 'hidden', background: '#cfdde0'}}>
    <SnowWorldV4 full />
    <FootprintsV4 />
    <DiscoveryV4 full />
    <InkBirdV5 x={660} y={238} scale={0.88} delay={0} />
    <InkBirdV5 x={875} y={302} scale={0.65} delay={12} />
    <InkBirdV5 x={555} y={350} scale={0.52} delay={24} />
    <SnowTrailV5 />
    <FishermanStudyV5 />
    <PaperReaderTrack full />
    <ReaderFarewellV5 />
    <Snowfall count={48} opacity={0.66} speed={0.9} />
    <Sequence from={1960} durationInFrames={390} layout="none">
      <Snowfall count={76} opacity={0.58} speed={1.42} />
    </Sequence>
    <PoemColumnsV5 />
    <FinalColophonV5 />
    <CaptionV4 />
    <CaptionV5Continuation />
    <BookPageOpenV5 />
    <PaperReaderAudioFull />
  </AbsoluteFill>
);

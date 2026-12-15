import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {
  PaperCollageLayer,
  type PaperCollageLayerSpec,
} from '../components/PaperCollageLayer';
import {C} from '../style/palette';
import {clamp} from '../lib/anim';
import {FieldPlate} from '../components/FieldPlate';
import {PaperTag} from '../components/PaperTag';
import {StoryCaption} from '../components/StoryCaption';

export const IDIOM_SHOU_ZHU_DAI_TU_DURATION = 765;

const layer = (name: string) =>
  `style/idiom-shou-zhu-dai-tu/layers/${name}.png`;

const plate = staticFile('style/idiom-shou-zhu-dai-tu/field-plate.png');

const FarmerWorking: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const entered = spring({
    fps,
    frame,
    durationInFrames: 34,
    config: {damping: 17, stiffness: 150, mass: 0.9},
  });
  const work = Math.sin(frame / 8);
  return (
    <Img
      src={staticFile(layer('farmer-working'))}
      style={{
        position: 'absolute',
        left: 310,
        top: 350,
        width: 610,
        zIndex: 18,
        opacity: entered,
        transformOrigin: '50% 100%',
        transform: `translate(${-100 * (1 - entered)}px, ${50 * (1 - entered) + work * 4}px) rotate(${work * 0.8}deg) scale(${0.9 + entered * 0.1})`,
        filter:
          'drop-shadow(0 3px 0 rgba(250,241,218,.65)) drop-shadow(0 22px 16px rgba(43,25,18,.34))',
      }}
    />
  );
};

const OpeningScene: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <FieldPlate src={plate} camera={clamp(frame, [0, 120], [0, 1])} />
      <FarmerWorking />
      <PaperTag
        title="守株待兔"
        note="一个偶然，改变了一年的收成"
        x={1160}
        y={96}
        width={610}
        from={7}
      />
      <div
        style={{
          position: 'absolute',
          right: 78,
          top: 330,
          zIndex: 46,
          width: 62,
          height: 62,
          display: 'grid',
          placeItems: 'center',
          color: C.paperLight,
          background: C.red,
          border: `3px solid ${C.paperLight}`,
          fontFamily: '"STSong", serif',
          fontSize: 25,
          fontWeight: 900,
          transform: 'rotate(3deg)',
          opacity: clamp(frame, [32, 48], [0, 1]),
        }}
      >
        宋
      </div>
      <StoryCaption>宋国有个农夫，天天在田里劳作。</StoryCaption>
    </AbsoluteFill>
  );
};

const ImpactScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const impactAt = 59;
  const impact = spring({
    fps,
    frame: frame - impactAt,
    durationInFrames: 22,
    config: {damping: 12, stiffness: 230, mass: 0.62},
  });
  const rabbitX = clamp(frame, [4, impactAt], [-470, 900]);
  const rabbitY = 690 - Math.sin(clamp(frame, [4, impactAt], [0, Math.PI * 3])) * 42;
  const shake =
    frame >= impactAt && frame <= impactAt + 12
      ? Math.sin((frame - impactAt) * Math.PI * 0.8) * (12 - (frame - impactAt))
      : 0;
  const farmer: PaperCollageLayerSpec = {
    id: 'farmer-witness',
    src: layer('farmer-working'),
    x: 165,
    y: 405,
    width: 430,
    delay: 6,
    role: 'secondary',
    direction: -1,
    zIndex: 10,
    opacity: 0.78,
  };
  const stump: PaperCollageLayerSpec = {
    id: 'impact-stump',
    src: layer('stump'),
    x: 1190,
    y: 650,
    width: 520,
    delay: 0,
    role: 'primary',
    direction: 1,
    zIndex: 22,
  };

  return (
    <AbsoluteFill
      style={{
        overflow: 'hidden',
        transform: `translate(${shake}px, ${-Math.abs(shake) * 0.28}px)`,
      }}
    >
      <FieldPlate src={plate} camera={clamp(frame, [0, 120], [0.2, 0.55])} />
      <PaperCollageLayer spec={farmer} />
      {[0, 1, 2, 3].map((index) => (
        <div
          key={index}
          style={{
            position: 'absolute',
            left: 120 + index * 125,
            top: 700 + index * 23,
            zIndex: 15,
            width: 230 - index * 22,
            height: 5,
            background: C.ink,
            opacity: clamp(frame, [10 + index * 2, 28 + index * 2], [0, 0.46]),
            transform: 'rotate(-7deg)',
          }}
        />
      ))}
      {frame < impactAt + 2 ? (
        <Img
          src={staticFile(layer('rabbit-running'))}
          style={{
            position: 'absolute',
            left: rabbitX,
            top: rabbitY,
            width: 430,
            zIndex: 24,
            transform: `rotate(${Math.sin(frame / 4) * 2}deg)`,
            filter: 'drop-shadow(0 14px 12px rgba(45,25,18,.32))',
          }}
        />
      ) : (
        <Img
          src={staticFile(layer('rabbit-fallen'))}
          style={{
            position: 'absolute',
            left: 910,
            top: 748,
            width: 350,
            zIndex: 25,
            opacity: clamp(frame, [impactAt + 1, impactAt + 7], [0, 1]),
            transform: `translateY(${-24 * (1 - impact)}px) rotate(${-7 * (1 - impact)}deg)`,
            filter: 'drop-shadow(0 12px 10px rgba(45,25,18,.3))',
          }}
        />
      )}
      <PaperCollageLayer spec={stump} />
      <div
        style={{
          position: 'absolute',
          left: 930,
          top: 215,
          zIndex: 50,
          width: 190,
          height: 190,
          display: 'grid',
          placeItems: 'center',
          color: C.paperLight,
          background: C.red,
          borderRadius: '50%',
          border: `7px solid ${C.paperLight}`,
          boxShadow: `0 0 0 4px ${C.ink}, 12px 15px 0 rgba(49,26,18,.18)`,
          fontFamily: '"STKaiti", "Kaiti SC", serif',
          fontSize: 86,
          fontWeight: 900,
          opacity: frame < impactAt ? 0 : 1,
          transform: `scale(${0.35 + impact * 0.65}) rotate(${-11 + impact * 8}deg)`,
        }}
      >
        咚
      </div>
      <StoryCaption from={4}>一天，一只野兔飞奔而来，撞在树桩上。</StoryCaption>
    </AbsoluteFill>
  );
};

const LuckyScene: React.FC = () => {
  const frame = useCurrentFrame();
  const farmer: PaperCollageLayerSpec = {
    id: 'farmer-holding',
    src: layer('farmer-holding'),
    x: 650,
    y: 290,
    width: 500,
    delay: 7,
    role: 'primary',
    direction: -1,
    zIndex: 22,
  };
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <FieldPlate src={plate} camera={clamp(frame, [0, 120], [0.35, 0.72])} />
      {[0, 1, 2, 3, 4, 5].map((index) => {
        const reveal = clamp(frame, [18 + index * 4, 32 + index * 4], [0, 1]);
        const angle = (index / 6) * Math.PI * 2;
        return (
          <div
            key={index}
            style={{
              position: 'absolute',
              left: 830 + Math.cos(angle) * 260,
              top: 510 + Math.sin(angle) * 240,
              zIndex: 12,
              width: 86,
              height: 86,
              borderRadius: '50%',
              background: index % 2 ? '#d2a64d' : C.ochre,
              border: `4px solid ${C.paperLight}`,
              opacity: reveal * 0.9,
              transform: `scale(${0.55 + reveal * 0.45}) rotate(${index * 9}deg)`,
              boxShadow: '5px 7px 0 rgba(53,31,19,.2)',
            }}
          />
        );
      })}
      <PaperCollageLayer spec={farmer} />
      <PaperTag title="一次偶然" note="他却把它当成了规律" x={1180} y={110} width={560} from={22} />
      <div
        style={{
          position: 'absolute',
          left: 192,
          top: 166,
          zIndex: 44,
          padding: '17px 26px',
          color: C.paperLight,
          background: C.redDark,
          border: `3px solid ${C.paperLight}`,
          fontFamily: '"PingFang SC", sans-serif',
          fontSize: 27,
          fontWeight: 800,
          opacity: clamp(frame, [45, 61], [0, 1]),
          transform: 'rotate(-3deg)',
        }}
      >
        白捡一只兔子
      </div>
      <StoryCaption>农夫白捡了兔子，以为好运还会再来。</StoryCaption>
    </AbsoluteFill>
  );
};

const AbandonedHoe: React.FC = () => {
  const frame = useCurrentFrame();
  const reveal = clamp(frame, [20, 38], [0, 1]);
  return (
    <div
      style={{
        position: 'absolute',
        left: 275,
        top: 710,
        zIndex: 20,
        width: 470,
        height: 210,
        opacity: reveal,
        transform: `translateY(${35 * (1 - reveal)}px) rotate(-13deg)`,
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 20,
          top: 92,
          width: 390,
          height: 17,
          borderRadius: 8,
          background: '#6e4a2a',
          boxShadow: '0 8px 8px rgba(50,27,16,.28)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 385,
          top: 58,
          width: 76,
          height: 84,
          background: '#62584b',
          clipPath: 'polygon(0 17%, 100% 0, 82% 100%, 13% 85%)',
          border: `3px solid ${C.paperLight}`,
        }}
      />
    </div>
  );
};

const WaitingScene: React.FC = () => {
  const frame = useCurrentFrame();
  const waiting: PaperCollageLayerSpec = {
    id: 'farmer-waiting',
    src: layer('farmer-waiting'),
    x: 770,
    y: 390,
    width: 480,
    delay: 5,
    role: 'primary',
    direction: -1,
    zIndex: 25,
  };
  const stump: PaperCollageLayerSpec = {
    id: 'waiting-stump',
    src: layer('stump'),
    x: 1125,
    y: 665,
    width: 510,
    delay: 0,
    role: 'secondary',
    direction: 1,
    zIndex: 22,
  };
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <FieldPlate src={plate} camera={clamp(frame, [0, 120], [0.35, 0.6])} />
      {[0, 1, 2].map((index) => {
        const local = frame - index * 30;
        const opacity = clamp(local, [2, 12, 25, 36], [0, 0.9, 0.9, 0]);
        const x = clamp(local, [0, 38], [175, 1460]);
        const y = 120 + Math.sin(clamp(local, [0, 38], [0, Math.PI])) * -54;
        return (
          <div
            key={index}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              zIndex: 8,
              width: 112,
              height: 112,
              borderRadius: '50%',
              background: C.red,
              opacity,
              boxShadow: '0 0 0 6px rgba(246,236,213,.75), 9px 11px 0 rgba(55,29,17,.14)',
            }}
          />
        );
      })}
      <AbandonedHoe />
      <PaperCollageLayer spec={stump} />
      <PaperCollageLayer spec={waiting} />
      <PaperTag title="一天又一天" note="农夫不再下地，只等下一只兔子" x={120} y={105} width={650} from={16} />
      <div
        style={{
          position: 'absolute',
          right: 105,
          top: 120,
          zIndex: 42,
          display: 'flex',
          gap: 12,
        }}
      >
        {['第一天', '第二天', '又一天'].map((text, index) => (
          <div
            key={text}
            style={{
              padding: '13px 17px',
              color: index === 2 ? C.paperLight : C.ink,
              background: index === 2 ? C.redDark : C.paper,
              border: `2px solid ${C.ink}`,
              fontFamily: '"PingFang SC", sans-serif',
              fontSize: 20,
              fontWeight: 800,
              opacity: clamp(frame, [35 + index * 12, 48 + index * 12], [0, 1]),
              transform: `rotate(${[-2, 1, -1][index]}deg)`,
              boxShadow: '4px 5px 0 rgba(35,19,15,.2)',
            }}
          >
            {text}
          </div>
        ))}
      </div>
      <StoryCaption>于是，他放下农具，天天守着树桩。</StoryCaption>
    </AbsoluteFill>
  );
};

const WitheredScene: React.FC = () => {
  const frame = useCurrentFrame();
  const camera = clamp(frame, [0, 120], [0.2, 1]);
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.redDark}}>
      <FieldPlate src={plate} mood="dry" camera={camera} shade={camera} />
      {Array.from({length: 19}).map((_, index) => {
        const reveal = clamp(frame, [8 + index * 2, 24 + index * 2], [0, 1]);
        return (
          <div
            key={index}
            style={{
              position: 'absolute',
              left: 75 + index * 102,
              bottom: 95 + (index % 3) * 18,
              zIndex: 8,
              width: 8,
              height: 165 + (index % 4) * 26,
              background: index % 2 ? '#5e4b32' : '#735b39',
              opacity: reveal * 0.52,
              transformOrigin: '50% 100%',
              transform: `rotate(${index % 2 ? 17 : -15}deg) scaleY(${reveal})`,
            }}
          />
        );
      })}
      <Img
        src={staticFile(layer('stump'))}
        style={{
          position: 'absolute',
          left: 1130,
          top: 680,
          width: 430,
          zIndex: 14,
          opacity: 0.78,
          filter: 'grayscale(.35) sepia(.25) drop-shadow(0 14px 12px rgba(38,23,16,.3))',
        }}
      />
      <Img
        src={staticFile(layer('farmer-waiting'))}
        style={{
          position: 'absolute',
          left: 865,
          top: 500,
          width: 340,
          zIndex: 17,
          opacity: 0.72,
          transform: `translateY(${Math.sin(frame / 25) * 2}px)`,
          filter: 'grayscale(.45) sepia(.28) drop-shadow(0 15px 12px rgba(38,23,16,.3))',
        }}
      />
      <PaperTag title="兔子没来" note="田地却先荒芜了" x={160} y={122} width={570} from={12} />
      <div
        style={{
          position: 'absolute',
          left: 197,
          top: 390,
          zIndex: 40,
          color: C.redDark,
          fontFamily: '"STKaiti", "Kaiti SC", serif',
          fontSize: 64,
          fontWeight: 900,
          letterSpacing: 7,
          opacity: clamp(frame, [52, 74], [0, 0.82]),
          transform: 'rotate(-3deg)',
        }}
      >
        一无所获
      </div>
      <StoryCaption>可是，兔子再也没有出现，田地也荒芜了。</StoryCaption>
    </AbsoluteFill>
  );
};

const MoralScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const closingSeal = spring({
    fps,
    frame: frame - 126,
    durationInFrames: 20,
    config: {damping: 14, stiffness: 190, mass: 0.78},
  });
  return (
    <AbsoluteFill
      style={{
        overflow: 'hidden',
        backgroundColor: C.redDark,
        backgroundImage:
          'radial-gradient(circle at 20% 15%, rgba(255,226,180,.09), transparent 27%), radial-gradient(circle at 76% 68%, rgba(18,7,5,.26), transparent 45%), repeating-linear-gradient(3deg, rgba(255,255,255,.018) 0 2px, transparent 2px 8px)',
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 650,
          top: 70,
          zIndex: 8,
          padding: '12px 26px',
          color: C.ink,
          background: C.paper,
          border: `3px solid ${C.ink}`,
          fontFamily: '"PingFang SC", sans-serif',
          fontSize: 25,
          fontWeight: 850,
          letterSpacing: 4,
          opacity: clamp(frame, [5, 18], [0, 1]),
          transform: 'rotate(-1deg)',
        }}
      >
        一次偶然 ≠ 永远的规律
      </div>
      <div
        style={{
          position: 'absolute',
          left: 270,
          top: 245,
          zIndex: 12,
          display: 'flex',
          gap: 28,
        }}
      >
        {['守', '株', '待', '兔'].map((char, index) => {
          const entered = spring({
            fps,
            frame: frame - index * 7,
            durationInFrames: 28,
            config: {damping: 13, stiffness: 170, mass: 0.8},
          });
          return (
            <div
              key={char}
              style={{
                width: 320,
                height: 390,
                display: 'grid',
                placeItems: 'center',
                color: index === 1 ? C.paperLight : C.red,
                background: index === 1 ? C.red : C.paperLight,
                border: `5px solid ${C.ink}`,
                clipPath:
                  'polygon(2% 3%, 19% 1%, 36% 4%, 55% 1%, 73% 5%, 98% 2%, 96% 28%, 99% 52%, 96% 76%, 98% 98%, 71% 96%, 49% 99%, 27% 96%, 2% 99%, 4% 74%, 1% 51%, 4% 25%)',
                boxShadow: '15px 18px 0 rgba(25,10,8,.35)',
                fontFamily: '"STKaiti", "Kaiti SC", serif',
                fontSize: 184,
                fontWeight: 900,
                opacity: entered,
                transform: `translateY(${85 * (1 - entered)}px) rotate(${[-3, 2, -1, 3][index] * (1 - entered)}deg) scale(${0.82 + 0.18 * entered})`,
              }}
            >
              {char}
            </div>
          );
        })}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 300,
          right: 300,
          bottom: 98,
          zIndex: 20,
          padding: '24px 34px',
          color: C.ink,
          background: C.paper,
          border: `3px solid ${C.ink}`,
          clipPath:
            'polygon(1% 9%, 9% 4%, 20% 7%, 34% 2%, 48% 6%, 62% 2%, 78% 7%, 91% 3%, 99% 9%, 97% 91%, 87% 96%, 72% 92%, 57% 98%, 43% 94%, 28% 98%, 13% 93%, 2% 97%)',
          boxShadow: '11px 13px 0 rgba(25,10,8,.34)',
          textAlign: 'center',
          fontFamily: '"PingFang SC", sans-serif',
          fontSize: 34,
          lineHeight: 1.3,
          fontWeight: 850,
          letterSpacing: 2,
          opacity: clamp(frame, [26, 45], [0, 1]),
          transform: `translateY(${20 * (1 - clamp(frame, [26, 45], [0, 1]))}px)`,
        }}
      >
        把偶然错当必然，只会错过真正的收获。
      </div>
      <div
        style={{
          position: 'absolute',
          right: 148,
          top: 748,
          zIndex: 28,
          width: 136,
          height: 136,
          display: 'grid',
          placeItems: 'center',
          color: C.red,
          background: C.paperLight,
          border: `8px double ${C.red}`,
          borderRadius: '50%',
          boxShadow: '9px 11px 0 rgba(25,10,8,.28)',
          fontFamily: '"STKaiti", "Kaiti SC", serif',
          fontSize: 76,
          fontWeight: 900,
          opacity: closingSeal,
          transform: `scale(${1.38 - 0.38 * closingSeal}) rotate(${8 * (1 - closingSeal)}deg)`,
        }}
      >
        完
      </div>
      <AbsoluteFill
        style={{
          zIndex: 26,
          pointerEvents: 'none',
          background: 'rgba(25,10,8,.08)',
          opacity: clamp(frame, [145, 164], [0, 1]),
        }}
      />
    </AbsoluteFill>
  );
};

const TornTransition: React.FC = () => {
  const frame = useCurrentFrame();
  const boundaries = [120, 240, 360, 480, 600];
  const boundary = boundaries.find((value) => Math.abs(frame - value) <= 13);
  if (boundary === undefined) {
    return null;
  }
  const progress = clamp(frame, [boundary - 13, boundary + 13], [0, 1]);
  const x = -2200 + progress * 4400;
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: -100,
        zIndex: 100,
        width: 1120,
        height: 1280,
        background: C.red,
        clipPath:
          'polygon(2% 0, 96% 0, 100% 8%, 95% 19%, 99% 31%, 94% 44%, 100% 57%, 95% 70%, 99% 83%, 94% 100%, 0 100%, 5% 86%, 1% 72%, 6% 59%, 1% 45%, 5% 30%, 0 16%)',
        boxShadow: '0 0 70px rgba(36,16,11,.42)',
        transform: 'rotate(-4deg)',
      }}
    />
  );
};

const StoryAudio: React.FC = () => {
  const voiceStarts = [12, 123, 243, 363, 483, 597];
  return (
    <>
      <Audio src={staticFile('audio/premium-motion-v2/ambient.wav')} volume={0.12} loop />
      {voiceStarts.map((from, index) => (
        <Sequence key={from} from={from} layout="none">
          <Audio
            src={staticFile(`audio/idiom-shou-zhu-dai-tu/vo-${String(index + 1).padStart(2, '0')}.wav`)}
            volume={1}
          />
        </Sequence>
      ))}
      {[115, 235, 355, 475, 595].map((from) => (
        <Sequence key={from} from={from} layout="none">
          <Audio src={staticFile('audio/idiom-shou-zhu-dai-tu/paper-whoosh.wav')} volume={0.52} />
        </Sequence>
      ))}
      <Sequence from={179} layout="none">
        <Audio src={staticFile('audio/idiom-shou-zhu-dai-tu/rabbit-thump.wav')} volume={0.84} />
      </Sequence>
      {[14, 247, 374, 613, 620, 627, 634].map((from) => (
        <Sequence key={from} from={from} layout="none">
          <Audio src={staticFile('audio/premium-motion-v2/magnetic.wav')} volume={0.26} />
        </Sequence>
      ))}
      <Sequence from={645} layout="none">
        <Audio src={staticFile('audio/premium-motion-v2/lock.wav')} volume={0.38} />
      </Sequence>
    </>
  );
};

export const IdiomShouZhuDaiTu: React.FC = () => (
  <AbsoluteFill style={{background: C.redDark, fontFamily: '"PingFang SC", sans-serif'}}>
    <Sequence from={0} durationInFrames={120} premountFor={30}>
      <OpeningScene />
    </Sequence>
    <Sequence from={120} durationInFrames={120} premountFor={30}>
      <ImpactScene />
    </Sequence>
    <Sequence from={240} durationInFrames={120} premountFor={30}>
      <LuckyScene />
    </Sequence>
    <Sequence from={360} durationInFrames={120} premountFor={30}>
      <WaitingScene />
    </Sequence>
    <Sequence from={480} durationInFrames={120} premountFor={30}>
      <WitheredScene />
    </Sequence>
    <Sequence from={600} durationInFrames={165} premountFor={30}>
      <MoralScene />
    </Sequence>
    <TornTransition />
    <StoryAudio />
  </AbsoluteFill>
);

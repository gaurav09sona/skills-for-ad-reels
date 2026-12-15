import {AbsoluteFill, Audio, Easing, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {apexYAt} from './camera';
import {config, H, registration, timeline} from './data';
import {EndCard} from './EndCard';
import {Grain} from './Grain';
import {Headline} from './Headline';
import {Limb} from './Limb';
import {Shot} from './Shot';
import scoreInfo from '../data/score.json';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const HorizonFilm: React.FC = () => {
  const frame = useCurrentFrame();
  const {open, shots, texts, end} = timeline;

  let scene: React.ReactNode;
  let headline: React.ReactNode = null;
  if (frame < open.to) {
    // Opening: the dawn limb, barely rising.
    const y = interpolate(frame, [0, open.to], [timeline.camera.openLimbApex, timeline.camera.openLimbApex - 0.012]) * H;
    scene = <Limb apexY={y} dawn={1} />;
  } else if (frame < end.from) {
    const index = shots.findIndex((s) => frame >= s.from && frame < s.to);
    const slot = shots[index];
    scene = <Shot slot={slot} index={index} frame={frame} />;
    const beat = texts.find((t) => frame >= t.from && frame < t.to);
    if (beat) {
      const first = texts[0];
      const last = texts[texts.length - 1];
      const size = interpolate(frame, [first.from, last.to], [config.text.sizeStart, config.text.sizeEnd], {
        ...clamp,
        easing: Easing.inOut(Easing.quad),
      });
      const intro = interpolate(frame, [first.from, first.from + 7], [0, 1], clamp);
      headline = (
        <Headline
          beat={beat}
          frame={frame}
          apexY={apexYAt(frame)}
          size={size}
          ink={registration[slot.id]?.ink ?? 'light'}
          intro={intro}
        />
      );
    }
  } else {
    scene = <EndCard frame={frame} />;
  }

  return (
    <AbsoluteFill style={{backgroundColor: '#0f1217', overflow: 'hidden'}}>
      {scene}
      {headline}
      <Grain frame={frame} />
      {scoreInfo.file ? <Audio src={staticFile(scoreInfo.file)} /> : null}
    </AbsoluteFill>
  );
};

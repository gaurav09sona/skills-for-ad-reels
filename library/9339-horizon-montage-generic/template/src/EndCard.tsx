import {Easing, interpolate} from 'remotion';
import {config, H, timeline} from './data';
import {SERIF, SERIF_WEIGHT, useFontReady} from './fonts';
import {Limb} from './Limb';
import {OrbMark} from './OrbMark';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Resolve: a quiet night limb, the tagline, then the lockup. The camera finally
// tilts down until the sunrise band returns to the exact opening frame (loop seam).
export const EndCard: React.FC<{frame: number}> = ({frame}) => {
  useFontReady();
  const end = timeline.end;
  const tilt = interpolate(frame, [end.tilt.from, end.tilt.to], [0, 1], {
    ...clamp,
    easing: Easing.bezier(0.55, 0, 0.25, 1),
  });
  const settle = interpolate(frame, [end.from, end.tilt.from], [0, 1], clamp);
  const limbStart = end.limbApexStart * H + 10 * (1 - settle);
  const limbY = limbStart + (end.limbApexEnd * H - limbStart) * tilt;
  const lift = limbY - limbStart; // the type rides the same camera move
  const dawn = interpolate(tilt, [0.25, 1], [0, 1], clamp);

  const [b1, b2] = end.beats;
  const in1 = interpolate(frame, [b1.from, b1.from + 10], [0, 1], clamp);
  const x12 = interpolate(frame, [b2.from - 3, b2.from + 3], [0, 1], clamp);
  const in2 = interpolate(frame, [b2.from - 3, b2.from + 6], [0, 1], clamp);
  const fadeOut = interpolate(-lift, [0.36 * H, 0.46 * H], [1, 0], clamp);
  const ink = config.text.lightInk;
  const base: React.CSSProperties = {
    position: 'absolute',
    left: 0,
    right: 0,
    top: 0.47 * H + lift,
    transform: 'translateY(-50%)',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    gap: 22,
    color: ink,
    fontFamily: SERIF,
    fontWeight: SERIF_WEIGHT,
    letterSpacing: '-0.01em',
    textShadow: '0 0 24px rgba(0,0,0,0.4)',
  };
  return (
    <>
      <Limb apexY={limbY} dawn={dawn} blur={interpolate(tilt, [0, 1], [3, 5])} />
      {frame < b2.from + 3 && (
        <div style={{...base, fontSize: 64, opacity: in1 * (1 - x12), filter: `blur(${(1 - in1) * 8}px)`}}>
          {b1.text}
        </div>
      )}
      {frame >= b2.from - 3 && (
        <div style={{...base, fontSize: 70, opacity: in2 * fadeOut}}>
          {'mark' in b2 && b2.mark === 'orb' ? <OrbMark size={56} color={ink} /> : null}
          <span>{b2.text}</span>
        </div>
      )}
    </>
  );
};

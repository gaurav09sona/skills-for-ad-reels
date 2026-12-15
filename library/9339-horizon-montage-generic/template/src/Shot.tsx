import {Img, staticFile} from 'remotion';
import {apexYAt, globalZoomAt} from './camera';
import {H, registration, ShotSlot, W} from './data';

// A registered still that inherits the global camera: its detected apex is pinned
// to the shared horizon, then it breathes in slowly for the length of the cut.
export const Shot: React.FC<{slot: ShotSlot; index: number; frame: number}> = ({slot, index, frame}) => {
  const reg = registration[slot.id];
  const apexY = apexYAt(frame);
  if (!reg) {
    return (
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, background: '#111'}}>
        <circle cx={W / 2} cy={apexY + 2844} r={2844} fill="#333" />
      </svg>
    );
  }
  const p = (frame - slot.from) / Math.max(1, slot.to - slot.from);
  const zoom = globalZoomAt(frame) * (1 + 0.028 * p);
  const s = reg.scale * zoom;
  // Tiny organic drift so stills never feel frozen.
  const dx = 2.2 * Math.sin(frame * 0.071 + index * 1.9);
  const dy = 1.4 * Math.sin(frame * 0.053 + index * 0.7);
  const left = reg.apexX + dx - reg.apex[0] * s;
  const top = apexY + dy - reg.apex[1] * s;
  return (
    <Img
      src={staticFile(reg.src)}
      style={{
        position: 'absolute',
        left: 0,
        top: 0,
        width: reg.w,
        height: reg.h,
        transformOrigin: '0 0',
        transform: `translate(${left}px, ${top}px) scale(${s})`,
      }}
    />
  );
};

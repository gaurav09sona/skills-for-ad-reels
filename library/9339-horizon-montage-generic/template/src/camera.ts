import {Easing, interpolate} from 'remotion';
import {config, H, timeline} from './data';

const {from, to} = timeline.montage;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// One continuous camera runs through every world: the shared horizon rises slowly
// and the lens pushes in, so hard cuts read as a single unbroken move.
export const apexYAt = (frame: number) =>
  interpolate(frame, [from, to], [config.apex.yStart, config.apex.yEnd], {
    ...clamp,
    easing: Easing.inOut(Easing.sin),
  }) * H;

export const globalZoomAt = (frame: number) =>
  interpolate(frame, [from, to], [1, 1.07], {...clamp, easing: Easing.in(Easing.quad)});

import {interpolate} from 'remotion';

/**
 * interpolate 的两端 clamp 简写：frame 落在 input 区间外时钳住不外推。
 *
 *   clamp(frame, [inStart, inEnd], [outStart, outEnd])
 *
 * 纸片动画里几乎所有"某帧到某帧之间淡入/位移到位"都用它，
 * 免得手写 extrapolate 配置。
 */
export const clamp = (frame: number, input: number[], output: number[]) =>
  interpolate(frame, input, output, {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

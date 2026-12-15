// 复古拼贴风配色与字体
export const C = {
  kraft: '#E9DFC9', // 牛皮纸米
  brick: '#B23A2E', // 砖红
  mustard: '#E8B931', // 芥末黄
  teal: '#2E6E6A', // 深青
  ink: '#1A1A1A', // 墨黑
  paper: '#F4EDDC', // 更浅的纸色（卡片底）
  white: '#FAF6EA', // 模切白描边
};

export const FONT = '"Microsoft YaHei", "PingFang SC", sans-serif';

export const FPS = 30;

// 定格动画式量化：把 0..1 的连续进度切成 steps 档（stop-motion feel）
export const quantize = (t: number, steps: number): number => {
  const clamped = Math.max(0, Math.min(1, t));
  return Math.round(clamped * steps) / steps;
};

// 12 帧定格弹出进度（6 档）
export const popProgress = (frame: number, delay = 0): number => {
  const t = (frame - delay) / 12;
  return quantize(t, 6);
};

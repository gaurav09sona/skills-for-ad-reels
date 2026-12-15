/**
 * 国风纸片动画 · 配色 token
 *
 * VOX 纸纹风：暖米白纸底 + 墨线描边 + 朱红印章强调。
 * 全套片子共用这一组色，换风格从这里改。用途与取色规则见 style/palette.md。
 */
export const guofeng = {
  red: '#8f2019', // 朱红：印章 / 主强调
  redDark: '#591612', // 暗红：背景底 / 收尾场
  paper: '#efe2c6', // 纸：次级标签底
  paperLight: '#f8efd9', // 亮纸：主标签 / 高亮块
  ink: '#241a14', // 墨：描边 / 正文字
  ochre: '#b3833f', // 赭石：辅助点缀
  dust: '#806a4d', // 尘：远景 / 弱化
} as const;

/** 示例代码里沿用的简写别名（等同 guofeng）。 */
export const C = guofeng;

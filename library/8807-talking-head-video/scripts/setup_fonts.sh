#!/bin/bash
# 把字体接线到一个 Remotion 构建目录: setup_fonts.sh <remotion项目根目录>
# - 思源宋体 Heavy(开源 OFL,skill 自带)必拷
# - Anthropic Serif/Sans(Claude 桌面端自带,商业授权)存在则拷;不存在自动回退,不报错
# ⚠️ 发布/分享构建产物时,不要把 AnthropicSerif/AnthropicSans 一起分发(授权归 Anthropic)。
set -e
DEST="${1:?用法: setup_fonts.sh <remotion项目根目录>}"
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$DEST/public/fonts"

cp "$SKILL_DIR/assets/fonts/"*.otf "$SKILL_DIR/assets/fonts/"*.ttf "$DEST/public/fonts/" 2>/dev/null
echo "✓ 开源字体 $(ls "$SKILL_DIR/assets/fonts" | wc -l | tr -d " ") 个(思源宋体/得意黑/霞鹜文楷/汇文明朝体/SpecialElite)"

AF="/Applications/Claude.app/Contents/Resources/fonts"
if [ -f "$AF/AnthropicSerif-Romans-Variable-25x258.ttf" ]; then
  cp "$AF/AnthropicSerif-Romans-Variable-25x258.ttf" "$DEST/public/fonts/AnthropicSerif.ttf"
  cp "$AF/AnthropicSans-Romans-Variable-25x258.ttf" "$DEST/public/fonts/AnthropicSans.ttf"
  echo "✓ Anthropic Serif/Sans (from Claude.app)"
else
  # 路径可能随版本变化,兜底搜索一次
  FOUND=$(find /Applications/Claude.app -iname "AnthropicSerif-Romans*.ttf" 2>/dev/null | head -1)
  if [ -n "$FOUND" ]; then
    cp "$FOUND" "$DEST/public/fonts/AnthropicSerif.ttf"
    cp "$(dirname "$FOUND")/$(basename "$FOUND" | sed 's/Serif/Sans/')" "$DEST/public/fonts/AnthropicSans.ttf" 2>/dev/null || true
    echo "✓ Anthropic fonts (found at $FOUND)"
  else
    echo "○ 未找到 Claude 桌面端字体,将回退到思源宋体(不影响渲染)"
  fi
fi

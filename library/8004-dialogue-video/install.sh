#!/usr/bin/env bash
# One-click installer for dialogue-video skill
# Usage: bash <(curl -fsSL https://raw.githubusercontent.com/skkeoriw/ai-skills/main/dialogue-video/install.sh)
set -euo pipefail

SKILL_NAME="dialogue-video"
REPO_URL="https://github.com/skkeoriw/ai-skills"
RAW_BASE="https://raw.githubusercontent.com/skkeoriw/ai-skills/main"
ARCHIVE_URL="https://github.com/skkeoriw/ai-skills/archive/refs/heads/main.tar.gz"

# ── 选择安装目标 ──────────────────────────────────────────────
TARGET="${1:-}"
if [[ -z "$TARGET" ]]; then
  echo "🛠  选择安装 ${SKILL_NAME} 到哪个 AI 工具："
  echo "  1) Claude       (~/.claude/skills/)"
  echo "  2) Cursor       (~/.cursor/skills/)"
  echo "  3) Codex        (~/.codex/skills/)"
  echo "  4) Gemini       (~/.gemini/skills/)"
  echo "  5) 全部安装"
  read -rp "请输入编号 [1-5]: " CHOICE
  case "$CHOICE" in
    1) TARGET="claude"  ;;
    2) TARGET="cursor"  ;;
    3) TARGET="codex"   ;;
    4) TARGET="gemini"  ;;
    5) TARGET="all"     ;;
    *) echo "❌ 无效选项"; exit 1 ;;
  esac
fi

case "$TARGET" in
  claude)  DIRS=("$HOME/.claude/skills") ;;
  cursor)  DIRS=("$HOME/.cursor/skills") ;;
  codex)   DIRS=("$HOME/.codex/skills")  ;;
  gemini)  DIRS=("$HOME/.gemini/skills") ;;
  all)
    DIRS=(
      "$HOME/.claude/skills"
      "$HOME/.cursor/skills"
      "$HOME/.codex/skills"
      "$HOME/.gemini/skills"
    ) ;;
  *) echo "❌ 不支持的 target: $TARGET"; exit 1 ;;
esac

echo ""
echo "🚀 安装 ${SKILL_NAME} ..."
echo "   来源: ${REPO_URL}"
echo ""

# ── 下载并解压 ────────────────────────────────────────────────
TMPWORK=$(mktemp -d /tmp/install-skill-XXXXXX)
trap 'rm -rf "$TMPWORK"' EXIT

echo "   📦 下载中..."
curl -fsSL "$ARCHIVE_URL" -o "$TMPWORK/repo.tar.gz"
tar -xzf "$TMPWORK/repo.tar.gz" -C "$TMPWORK"
EXTRACTED="$TMPWORK/ai-skills-main/${SKILL_NAME}"

if [[ ! -d "$EXTRACTED" ]]; then
  echo "❌ 解压失败，找不到 ${SKILL_NAME} 目录" >&2
  exit 1
fi

# ── 安装到各目标目录 ──────────────────────────────────────────
for BASE_DIR in "${DIRS[@]}"; do
  DEST="${BASE_DIR}/${SKILL_NAME}"
  mkdir -p "$BASE_DIR"
  rm -rf "$DEST"
  cp -r "$EXTRACTED" "$DEST"
  find "$DEST/scripts" -name "*.sh" -exec chmod +x {} \; 2>/dev/null || true
  echo "  ✅ → $DEST"
done

echo ""
echo "✅ 安装完成！"
echo "   对 AI 说：「把这段音频做成视频」即可触发 ${SKILL_NAME}"
echo ""
echo "📖 文档: ${REPO_URL}"
echo ""

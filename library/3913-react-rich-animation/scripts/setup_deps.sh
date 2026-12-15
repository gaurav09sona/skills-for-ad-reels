#!/bin/bash
# React Rich Animation - 依存関係セットアップスクリプト
# 使用方法: bash setup_deps.sh [オプション]
#
# オプション:
#   --all          全ライブラリをインストール
#   --minimal      CSS/Framer Motionのみ
#   --text         テキスト+スクロールアニメーション
#   --3d           3Dエフェクト
#   --webgl        WebGL背景エフェクト
#   --interaction  インタラクションアニメーション
#   --help         ヘルプ表示

set -e

# 色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
  echo ""
  echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
  echo -e "${BLUE}  🎨 React Rich Animation - Setup${NC}"
  echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
  echo ""
}

print_success() {
  echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
  echo -e "${BLUE}→ $1${NC}"
}

print_warn() {
  echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
  echo -e "${RED}✗ $1${NC}"
}

show_help() {
  echo "使用方法: bash setup_deps.sh [オプション]"
  echo ""
  echo "オプション:"
  echo "  --all          全ライブラリをインストール（推奨）"
  echo "  --minimal      CSS/Framer Motionのみ（最小構成）"
  echo "  --text         テキスト+スクロールアニメーション（GSAP）"
  echo "  --3d           3Dエフェクト（Three.js + R3F）"
  echo "  --webgl        WebGL背景エフェクト（OGL）"
  echo "  --interaction  インタラクション（use-gesture + react-spring）"
  echo "  --help         このヘルプを表示"
  echo ""
  echo "複数オプションを組み合わせ可能:"
  echo "  bash setup_deps.sh --minimal --text"
  echo ""
  echo "オプションなしの場合はインタラクティブモードで起動します。"
}

# パッケージマネージャー検出
detect_package_manager() {
  if [ -f "bun.lockb" ] || [ -f "bun.lock" ]; then
    echo "bun"
  elif [ -f "pnpm-lock.yaml" ]; then
    echo "pnpm"
  elif [ -f "yarn.lock" ]; then
    echo "yarn"
  elif [ -f "package-lock.json" ]; then
    echo "npm"
  else
    # デフォルト: npm
    echo "npm"
  fi
}

install_cmd() {
  local pm=$1
  shift
  case $pm in
    bun)  bun add "$@" ;;
    pnpm) pnpm add "$@" ;;
    yarn) yarn add "$@" ;;
    npm)  npm install "$@" ;;
  esac
}

install_dev_cmd() {
  local pm=$1
  shift
  case $pm in
    bun)  bun add -d "$@" ;;
    pnpm) pnpm add -D "$@" ;;
    yarn) yarn add -D "$@" ;;
    npm)  npm install -D "$@" ;;
  esac
}

# インストール関数
install_minimal() {
  print_info "Framer Motion をインストール中..."
  install_cmd "$PM" motion
  print_success "Framer Motion インストール完了"
}

install_text() {
  print_info "GSAP + ScrollTrigger をインストール中..."
  install_cmd "$PM" gsap @gsap/react
  print_success "GSAP インストール完了"
}

install_3d() {
  print_info "Three.js + React Three Fiber をインストール中..."
  install_cmd "$PM" three @react-three/fiber @react-three/drei
  install_dev_cmd "$PM" @types/three
  print_success "Three.js + R3F インストール完了"
}

install_webgl() {
  print_info "OGL (軽量WebGL) をインストール中..."
  install_cmd "$PM" ogl
  print_success "OGL インストール完了"
}

install_interaction() {
  print_info "ジェスチャー + Spring をインストール中..."
  install_cmd "$PM" @use-gesture/react @react-spring/web
  print_success "ジェスチャーライブラリ インストール完了"
}

install_optional_3d() {
  print_info "オプション: 物理演算 + ポストプロセス をインストール中..."
  install_cmd "$PM" @react-three/rapier @react-three/postprocessing
  print_success "オプション3Dライブラリ インストール完了"
}

# メイン処理
main() {
  print_header

  # package.json確認
  if [ ! -f "package.json" ]; then
    print_error "package.json が見つかりません。プロジェクトルートで実行してください。"
    exit 1
  fi

  # パッケージマネージャー検出
  PM=$(detect_package_manager)
  print_info "パッケージマネージャー: ${PM}"

  # 引数解析
  if [ $# -eq 0 ]; then
    # インタラクティブモード
    echo ""
    echo "インストールする構成を選択してください:"
    echo ""
    echo "  1) 全ライブラリ（推奨）"
    echo "  2) 最小構成（Framer Motionのみ）"
    echo "  3) カスタム選択"
    echo ""
    read -p "選択 [1/2/3]: " choice

    case $choice in
      1)
        install_minimal
        install_text
        install_3d
        install_webgl
        install_interaction
        echo ""
        read -p "物理演算 + ポストプロセスも追加しますか? [y/N]: " opt3d
        if [[ "$opt3d" =~ ^[Yy]$ ]]; then
          install_optional_3d
        fi
        ;;
      2)
        install_minimal
        ;;
      3)
        echo ""
        read -p "Framer Motion (基本アニメーション) [Y/n]: " ans
        [[ ! "$ans" =~ ^[Nn]$ ]] && install_minimal

        read -p "GSAP (テキスト/スクロールアニメーション) [Y/n]: " ans
        [[ ! "$ans" =~ ^[Nn]$ ]] && install_text

        read -p "Three.js + R3F (3Dエフェクト) [Y/n]: " ans
        [[ ! "$ans" =~ ^[Nn]$ ]] && install_3d

        read -p "OGL (WebGL背景エフェクト) [y/N]: " ans
        [[ "$ans" =~ ^[Yy]$ ]] && install_webgl

        read -p "ジェスチャー + Spring (インタラクション) [y/N]: " ans
        [[ "$ans" =~ ^[Yy]$ ]] && install_interaction
        ;;
      *)
        print_error "無効な選択です"
        exit 1
        ;;
    esac
  else
    # コマンドライン引数モード
    for arg in "$@"; do
      case $arg in
        --all)
          install_minimal
          install_text
          install_3d
          install_webgl
          install_interaction
          ;;
        --minimal)     install_minimal ;;
        --text)        install_text ;;
        --3d)          install_3d ;;
        --webgl)       install_webgl ;;
        --interaction) install_interaction ;;
        --help)        show_help; exit 0 ;;
        *)
          print_error "不明なオプション: $arg"
          show_help
          exit 1
          ;;
      esac
    done
  fi

  echo ""
  echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
  echo -e "${GREEN}  ✅ セットアップ完了！${NC}"
  echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
  echo ""
  echo "次のステップ:"
  echo "  1. references/project-setup.md を参考にVite/TypeScript/Tailwindを設定"
  echo "  2. アニメーションコンポーネントをsrc/components/に配置"
  echo "  3. npm run dev で開発サーバーを起動"
  echo ""
}

main "$@"

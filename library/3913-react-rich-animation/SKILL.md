---
name: react-rich-animation
description: >
  ReactBits風のリッチなアニメーション・パーティクル・背景エフェクト・テキストアニメーション・インタラクティブUIコンポーネントをReactで生成するスキル。
  新規コンポーネントの生成と既存プロジェクトへのアニメーション追加の両方に対応。TypeScript/JavaScript両対応、Tailwind CSSスタイリング。
  React + Python(FastAPI/Flask)バックエンドのアーキテクチャにも対応。

  このスキルは以下のような場面で必ず使うこと：
  「動きのある」「アニメーション」「パーティクル」「エフェクト」「ReactBits風」「リッチなUI」
  「Three.js」「WebGL」「GSAP」「Framer Motion」「テキストアニメ」「背景アニメ」
  「スクロールアニメーション」「ホバーエフェクト」「3Dカード」「マウス追従」
  「インタラクティブ」「モーション」「トランジション」等のキーワードが含まれる場合。
  ユーザーが「かっこいいサイト」「動きをつけたい」「見た目をリッチにしたい」と言った場合も発動する。
---

# React Rich Animation スキル

ReactBitsライブラリ（123種のコンポーネント）のパターンをベースに、プロダクション品質のリッチアニメーションReactコンポーネントを生成するスキル。

## ワークフロー

### Step 1: ユーザーの要望を理解する

まず、以下を確認する：
- 何を作りたいか（背景、テキスト演出、UIコンポーネント、インタラクション）
- どのページ・セクションに使うか（ヒーロー、LP、ダッシュボード等）
- パフォーマンス要件（モバイル対応が必要か、軽量にしたいか）
- 既存プロジェクトへの追加か、新規作成か

### Step 2: 最適なライブラリとパターンを選定する

ユーザーの要望に応じて、以下のガイドラインでライブラリを選ぶ：

| ユースケース | 推奨ライブラリ | 参照ファイル |
|------------|--------------|------------|
| 3Dパーティクル・メッシュ・空間演出 | Three.js + @react-three/fiber | `references/three-fiber-patterns.md` |
| シェーダーベースの背景・流体・歪み | OGL / 生WebGL + GLSL | `references/ogl-webgl-patterns.md` |
| テキストの分割アニメ・スクロール連動 | GSAP + ScrollTrigger | `references/gsap-patterns.md` |
| マウス追従・ジェスチャー・物理演出 | Framer Motion + @use-gesture/react | `references/framer-motion-patterns.md` |
| シンプルなフェード・スライド | CSS Transitions + Tailwind | CSSで直接実装 |

複合的なケースでは複数のライブラリを組み合わせる。

### Step 3: リファレンスを読んでコンポーネントを生成する

要望のカテゴリに応じて、以下のリファレンスファイルを読む：

- **背景エフェクトが欲しい** → `references/backgrounds.md` を読む
- **インタラクティブアニメーションが欲しい** → `references/animations.md` を読む
- **テキスト演出が欲しい** → `references/text-animations.md` を読む
- **UIコンポーネントが欲しい** → `references/components.md` を読む
- **プロジェクトセットアップが必要** → `references/project-setup.md` を読む

カテゴリが不明な場合は、全リファレンスの目次を確認し、最も近いパターンを見つける。

### Step 4: コードを生成する

以下の設計原則に従ってコンポーネントを生成する：

#### 🔴 必須チェックリスト（全コンポーネント共通）

以下は全てのコンポーネント生成時に **必ず** 満たすべき要件である。一つでも欠けていたら生成をやり直すこと。

- [ ] `displayName` — コンポーネントに `ComponentName.displayName = 'ComponentName'` を設定する
- [ ] `forwardRef` — 外部からDOM参照が必要な場合は `React.forwardRef` でラップする（テキストアニメーション系は必須）
- [ ] `prefers-reduced-motion` — モーション軽減設定を必ず検出し、アニメーションを停止または軽減する
- [ ] `useMemo` — パーティクル配列、ジオメトリ、計算コストの高い値をメモ化する
- [ ] `useRef` — アニメーション状態（マウス位置、フレームカウント等）は `useRef` で管理する。**`useState` は描画に直結する値のみ**
- [ ] `cleanup` — `useEffect` の return で必ずアニメーションをクリーンアップする（GSAP: `ctx.revert()`、RAF: `cancelAnimationFrame`、Observer: `disconnect()`）
- [ ] `aria-hidden` — 装飾的なアニメーション要素に `aria-hidden="true"` を設定する
- [ ] JSDoc — 全Propsに説明コメントを付与する

```tsx
// ✅ 必須パターン例
const MyComponent = React.forwardRef<HTMLDivElement, MyComponentProps>(
  ({ speed = 1, color = '#fff', className, ...props }, ref) => {
    const prefersReducedMotion = useRef(
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    );
    // ...
    return <div ref={ref} aria-hidden="true" className={className} {...props} />;
  }
);
MyComponent.displayName = 'MyComponent';
```

#### Props設計
- 全てのビジュアルパラメータをPropsで外部から制御可能にする（**最低5つ以上**のカスタマイズ可能Props）
- 合理的なデフォルト値を必ず設定する
- Props型を明確に定義する（TypeScriptの場合はinterfaceで）
- `className` と `style` Propsを常に含めてカスタマイズ性を確保する

```tsx
// 良い例：全パラメータがカスタマイズ可能
interface ParticleFieldProps {
  /** パーティクル数 */
  count?: number;          // デフォルト: 300
  /** メインカラー */
  color?: string;          // デフォルト: '#5227FF'
  /** アニメーション速度（0-2） */
  speed?: number;          // デフォルト: 0.4
  /** パーティクルサイズ(px) */
  size?: number;           // デフォルト: 1.5
  /** マウス追従を有効にする */
  interactive?: boolean;   // デフォルト: true
  /** コンテナに追加するCSSクラス */
  className?: string;
  /** コンテナに追加するスタイル */
  style?: React.CSSProperties;
}
```

#### パフォーマンス最適化
- `useMemo` でパーティクル配列やジオメトリの初期化をメモ化する（**必須**）
- `useRef` でアニメーション状態を管理し、不要な再レンダリングを避ける（**必須**）
- `requestAnimationFrame` または `useFrame`（R3F）でアニメーションループを回す
- `instancedMesh` で大量オブジェクトをバッチ描画する（Three.js）
- `will-change` CSSプロパティで合成レイヤーを最適化する（DOM操作系）（**必須**）
- Canvasのリサイズは `ResizeObserver` で監視する
- Canvas系は `window.devicePixelRatio` を考慮して高解像度対応する（**必須**）

```tsx
// ✅ Canvas高解像度対応パターン
const dpr = window.devicePixelRatio || 1;
canvas.width = rect.width * dpr;
canvas.height = rect.height * dpr;
ctx.scale(dpr, dpr);
```

#### アクセシビリティ（**必須**）
- `prefers-reduced-motion` メディアクエリに **必ず** 対応し、動きを軽減または停止する
- 装飾的なアニメーションには `aria-hidden="true"` を付ける
- キーボードフォーカスがアニメーション要素に移った時の適切な挙動

```tsx
// ✅ 必須: prefers-reduced-motion 対応
const prefersReducedMotion = useRef(
  typeof window !== 'undefined'
    ? window.matchMedia('(prefers-reduced-motion: reduce)').matches
    : false
);

useEffect(() => {
  if (prefersReducedMotion.current) return; // アニメーションをスキップ
  // ... アニメーション開始
}, []);
```

#### レスポンシブ対応
- コンテナのサイズに応じてパーティクル数やエフェクト強度を調整する
- モバイルではGPU負荷の高いエフェクトを軽量版に切り替える
- `viewport` の width/height を参照してスケーリングする

#### TypeScript / JavaScript 両対応
- ユーザーが指定しなければTypeScript（.tsx）で出力する
- JavaScript希望の場合は型注釈を除去して.jsx で出力する
- どちらの場合もJSDoc コメントでパラメータを説明する

#### GSAP / ScrollTrigger 使用時の必須パターン

テキストアニメーションやスクロール連動系で GSAP を使用する場合は **必ず** 以下に従うこと：

```jsx
// ✅ GSAP 必須クリーンアップパターン
useEffect(() => {
  const ctx = gsap.context(() => {
    // gsap.to / ScrollTrigger.create 等
  }, containerRef);
  return () => ctx.revert(); // 必ず revert() でクリーンアップ
}, []);
```

#### Framer Motion 使用時の必須パターン

ホバーやジェスチャー系で Framer Motion を使用する場合は **必ず** 以下に従うこと：

- マウス位置などの高頻度更新値は `useRef` + `useMotionValue` で管理し、**`useState` は使わない**
- `spring` トランジションで自然な動きを実現する
- `forwardRef` でラップし外部からref参照可能にする

```tsx
// ✅ Framer Motion 必須パターン
const x = useMotionValue(0);
const y = useMotionValue(0);
const rotateX = useTransform(y, [-0.5, 0.5], [maxTilt, -maxTilt]);
const rotateY = useTransform(x, [-0.5, 0.5], [-maxTilt, maxTilt]);
```

### Step 5: 統合ガイドを提供する

生成したコンポーネントをユーザーのプロジェクトに統合するために：

1. **必要なパッケージのインストールコマンド**を提示する
2. **ファイル配置の推奨**（`src/components/animations/` 等）を案内する
3. **使用例コード**（親コンポーネントでの呼び出し方）を示す
4. **パフォーマンスに関する注意事項**を伝える

プロジェクトセットアップが必要な場合は `scripts/setup_deps.sh` を参照する。

## コンポーネントカタログ（全123種）

### Animations（29種）
Antigravity, BlobCursor, CircularText, ClickSpark, Crosshair, DNAHelix, Dock, FairyDust,
FollowCursor, FuzzyOverlay, GradientCursor, GridBeam, LiquidTrail, MagnetLines,
Noise, OrbitingCircles, PixelTrail, Ribbons, RollingGallery, ShinyText, SparklesText,
SplashCursor, SpringText, SquishyMouse, TextCurve, TextPressure, TiltCard, Trail, Wobble

### Backgrounds（36種）
Aurora, Balatro, Ballpit, Beams, ColorBends, DarkVeil, Dither, DotGrid, FaultyTerminal,
FloatingLines, Galaxy, GradientBlinds, Grainient, GridDistortion, GridMotion, GridScan,
Hyperspeed, Iridescence, LetterGlitch, LightPillar, LightRays, Lightning, LiquidChrome,
LiquidEther, Orb, Particles, PixelBlast, PixelSnow, Plasma, Prism, PrismaticBurst,
RippleGrid, Silk, Squares, Threads, Waves

### TextAnimations（23種）
ASCIIText, BlurText, CountUp, DecryptedText, FallingText, FlipText, FuzzyText,
GlitchText, GradientText, LetterSwap, MorphingText, RotatingText, ScrollFloat,
ScrollReveal, ScrollText, ScrollVelocity, ShinyText, SplitText, TextMorph,
TextShimmer, TrueFocus, TypeWriter, VariableFont

### Components（35種）
AnimatedList, BounceCards, BubbleMenu, CardNav, CardSwap, Carousel, ChromaGrid,
CircularGallery, Counter, DecayCard, Dock, DomeGallery, ElasticSlider, FlowingMenu,
FluidGlass, FlyingPosters, Folder, GlassIcons, GlassSurface, GooeyNav, InfiniteMenu,
Lanyard, MagicBento, Masonry, ModelViewer, PillNav, PixelCard, ProfileCard,
ReflectiveCard, ScrollStack, SpotlightCard, Stack, StaggeredMenu, Stepper, TiltedCard

## ライブラリ依存関係

コンポーネントが使用する主要ライブラリ：

| ライブラリ | バージョン | 用途 |
|----------|----------|------|
| three | ^0.167.1 | 3Dレンダリングエンジン |
| @react-three/fiber | ^9.3.0 | React用Three.jsレンダラー |
| @react-three/drei | ^10.7.4 | R3Fヘルパーコンポーネント |
| @react-three/rapier | ^2.1.0 | 物理エンジン統合 |
| @react-three/postprocessing | ^3.0.4 | ポストプロセスエフェクト |
| gsap | ^3.13.0 | 汎用アニメーションフレームワーク |
| @gsap/react | ^2.1.2 | GSAP React統合 |
| motion (framer-motion) | ^12.23.12 | React用アニメーションライブラリ |
| @use-gesture/react | ^10.2.27 | ジェスチャーハンドリング |
| ogl | ^1.0.11 | 軽量WebGLライブラリ |
| lenis | ^1.3.13 | スムーズスクロール |
| matter-js | ^0.20.0 | 2D物理エンジン |
| meshline | ^3.3.1 | Three.js用ライン描画 |

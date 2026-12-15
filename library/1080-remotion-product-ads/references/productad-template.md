# ProductAd template — full code

Drop these files into a Remotion project under `src/ProductAd/` (plus the two
shared files `src/theme.ts` and `src/constants.ts`), then register compositions
in `src/Root.tsx`. Requires `@remotion/google-fonts` and `@remotion/transitions`.
Canvas is **1080×1920 @ 30fps**.

Every scene prop except the content is optional and defaults to the original
behavior, so one template serves many videos and old videos never break when you
add a capability.

---

## `src/constants.ts` — fonts

Fonts are embedded into the render (deterministic across machines) and include a
Cyrillic subset. `FONT_FAMILY` (Montserrat) is the default; `FONT_HEADING` /
`FONT_BODY` are an optional serif+sans pairing used opt-in per composition.

```ts
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadLora } from "@remotion/google-fonts/Lora";
import { loadFont as loadRaleway } from "@remotion/google-fonts/Raleway";

export const FONT_FAMILY = loadFont("normal", {
  subsets: ["cyrillic", "latin"],
  weights: ["400", "600", "700"],
}).fontFamily;

export const FONT_HEADING = loadLora("normal", {
  subsets: ["cyrillic", "latin"],
  weights: ["500", "600", "700"],
}).fontFamily;

export const FONT_BODY = loadRaleway("normal", {
  subsets: ["cyrillic", "latin"],
  weights: ["400", "500", "600"],
}).fontFamily;
```

---

## `src/theme.ts` — tokens

```ts
import { FONT_FAMILY, FONT_HEADING, FONT_BODY } from "./constants";

export { FONT_FAMILY, FONT_HEADING, FONT_BODY };

export const COLORS = {
  bgDark: "#120E1F",
  white: "#ffffff",
  textMuted: "rgba(255,255,255,0.85)",
  panelBg: "rgba(0,0,0,0.6)",
  // Light-theme text (dark ink on light backgrounds)
  ink: "#16202B",
  inkMuted: "#5A6B7A",
} as const;
```

---

## `src/ProductAd/ProductAd.tsx` — schema + composition

```tsx
import { zColor } from "@remotion/zod-types";
import { AbsoluteFill } from "remotion";
import { TransitionSeries, springTiming } from "@remotion/transitions";
import { slide } from "@remotion/transitions/slide";
import { z } from "zod";
import { HookScene } from "./HookScene";
import { ProductScene } from "./ProductScene";
import { BenefitScene } from "./BenefitScene";
import { CtaScene } from "./CtaScene";

export const productAdSchema = z.object({
  productImage: z.string(),
  productName: z.string(),
  tagline: z.string(),
  hookText: z.string(),
  benefitText: z.string(),
  price: z.string(),
  ctaText: z.string(),
  disclaimerText: z.string(),
  accentColor: zColor(),
  backgroundImage: z.string().optional(),
  productCutout: z.boolean().optional(),
  bgGradient: z.string().optional(),
  light: z.boolean().optional(),
  benefitTitle: z.string().optional(),
  // Per-scene durations (frames). Default to the constants so existing
  // compositions keep their timing.
  hookDuration: z.number().optional(),
  productDuration: z.number().optional(),
  benefitDuration: z.number().optional(),
  ctaDuration: z.number().optional(),
  // Typography + product-size overrides (default Montserrat / base size).
  fontHeading: z.string().optional(),
  fontBody: z.string().optional(),
  productScale: z.number().optional(),
});

export const HOOK_DURATION = 90;
export const PRODUCT_DURATION = 105;
export const BENEFIT_DURATION = 120;
export const CTA_DURATION = 135;
export const TRANSITION_DURATION = 20;

const transitionTiming = springTiming({
  config: { damping: 200 },
  durationInFrames: TRANSITION_DURATION,
});

export const ProductAd: React.FC<z.infer<typeof productAdSchema>> = ({
  productImage,
  productName,
  tagline,
  hookText,
  benefitText,
  price,
  ctaText,
  disclaimerText,
  accentColor,
  backgroundImage,
  productCutout,
  bgGradient,
  light,
  benefitTitle,
  hookDuration = HOOK_DURATION,
  productDuration = PRODUCT_DURATION,
  benefitDuration = BENEFIT_DURATION,
  ctaDuration = CTA_DURATION,
  fontHeading,
  fontBody,
  productScale,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#120E1F" }}>
      <TransitionSeries>
        <TransitionSeries.Sequence durationInFrames={hookDuration}>
          <HookScene
            hookText={hookText}
            accentColor={accentColor}
            backgroundImage={backgroundImage}
            bgGradient={bgGradient}
            light={light}
            fontHeading={fontHeading}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition
          timing={transitionTiming}
          presentation={slide({ direction: "from-right" })}
        />
        <TransitionSeries.Sequence durationInFrames={productDuration}>
          <ProductScene
            productImage={productImage}
            productName={productName}
            tagline={tagline}
            accentColor={accentColor}
            durationInFrames={productDuration}
            backgroundImage={backgroundImage}
            productCutout={productCutout}
            bgGradient={bgGradient}
            light={light}
            fontHeading={fontHeading}
            fontBody={fontBody}
            productScale={productScale}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition
          timing={transitionTiming}
          presentation={slide({ direction: "from-right" })}
        />
        <TransitionSeries.Sequence durationInFrames={benefitDuration}>
          <BenefitScene
            benefitText={benefitText}
            accentColor={accentColor}
            backgroundImage={backgroundImage}
            bgGradient={bgGradient}
            light={light}
            benefitTitle={benefitTitle}
            fontHeading={fontHeading}
            fontBody={fontBody}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition
          timing={transitionTiming}
          presentation={slide({ direction: "from-right" })}
        />
        <TransitionSeries.Sequence durationInFrames={ctaDuration}>
          <CtaScene
            price={price}
            ctaText={ctaText}
            disclaimerText={disclaimerText}
            productImage={productImage}
            accentColor={accentColor}
            backgroundImage={backgroundImage}
            productCutout={productCutout}
            bgGradient={bgGradient}
            light={light}
            fontHeading={fontHeading}
            fontBody={fontBody}
            productScale={productScale}
          />
        </TransitionSeries.Sequence>
      </TransitionSeries>
    </AbsoluteFill>
  );
};
```

`durationInFrames` on the `<Composition>` must equal
`hookDuration + productDuration + benefitDuration + ctaDuration − 3 × TRANSITION_DURATION`.

---

## `src/ProductAd/SceneBackground.tsx`

```tsx
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

export const SceneBackground: React.FC<{
  readonly backgroundImage?: string;
  readonly fallback: string;
  readonly overlay?: number;
}> = ({ backgroundImage, fallback, overlay = 0.3 }) => {
  if (!backgroundImage) {
    return <AbsoluteFill style={{ background: fallback }} />;
  }
  return (
    <AbsoluteFill>
      <Img
        src={staticFile(backgroundImage)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      <AbsoluteFill style={{ backgroundColor: `rgba(0,0,0,${overlay})` }} />
    </AbsoluteFill>
  );
};
```

---

## `src/ProductAd/HookScene.tsx`

Words animate in with a small stagger; odd-indexed words take the accent color.

```tsx
import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, FONT_FAMILY } from "../theme";
import { SceneBackground } from "./SceneBackground";

export const HookScene: React.FC<{
  readonly hookText: string;
  readonly accentColor: string;
  readonly backgroundImage?: string;
  readonly bgGradient?: string;
  readonly light?: boolean;
  readonly fontHeading?: string;
}> = ({ hookText, accentColor, backgroundImage, bgGradient, light, fontHeading }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = hookText.split(" ");

  return (
    <AbsoluteFill>
      <SceneBackground
        backgroundImage={backgroundImage}
        fallback={bgGradient ?? "linear-gradient(160deg, #2E1F47 0%, #120E1F 70%)"}
        overlay={0.3}
      />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "0 80px" }}>
        <h1
          style={{
            fontFamily: fontHeading ?? FONT_FAMILY,
            fontWeight: "bold",
            fontSize: 88,
            color: light ? COLORS.ink : "white",
            textAlign: "center",
            lineHeight: 1.2,
            backgroundColor: light ? "transparent" : "rgba(0,0,0,0.6)",
            borderRadius: 32,
            padding: "48px 56px",
          }}
        >
          {words.map((word, i) => {
            const scale = spring({ fps, frame: frame - i * 5, config: { damping: 200 } });
            return (
              <span
                key={`${word}-${i}`}
                style={{
                  display: "inline-block",
                  marginLeft: 12,
                  marginRight: 12,
                  color: i % 2 === 1 ? accentColor : light ? COLORS.ink : "white",
                  transform: `scale(${scale})`,
                }}
              >
                {word}
              </span>
            );
          })}
        </h1>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
```

---

## `src/ProductAd/ProductScene.tsx`

Product image (cutout with silhouette shadow, or photo in a rounded card) with a
slow zoom, plus name + tagline. `productScale` multiplies the base width.

```tsx
import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, FONT_FAMILY } from "../theme";
import { SceneBackground } from "./SceneBackground";

export const ProductScene: React.FC<{
  readonly productImage: string;
  readonly productName: string;
  readonly tagline: string;
  readonly accentColor: string;
  readonly durationInFrames: number;
  readonly backgroundImage?: string;
  readonly productCutout?: boolean;
  readonly bgGradient?: string;
  readonly light?: boolean;
  readonly fontHeading?: string;
  readonly fontBody?: string;
  readonly productScale?: number;
}> = ({
  productImage, productName, tagline, accentColor, durationInFrames,
  backgroundImage, productCutout, bgGradient, light, fontHeading, fontBody, productScale = 1,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const entrance = spring({ fps, frame, config: { damping: 200 } });
  const zoom = interpolate(frame, [0, durationInFrames], [1, 1.06]);
  const imgWidth = 560 * productScale;

  return (
    <AbsoluteFill>
      <SceneBackground backgroundImage={backgroundImage} fallback={bgGradient ?? "#120E1F"} overlay={0.3} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        {productCutout ? (
          <Img
            src={staticFile(productImage)}
            style={{
              width: imgWidth,
              display: "block",
              transform: `scale(${entrance * zoom})`,
              filter: "drop-shadow(0 30px 55px rgba(0,0,0,0.6))",
            }}
          />
        ) : (
          <div style={{ transform: `scale(${entrance * zoom})`, boxShadow: "0 40px 80px rgba(0,0,0,0.5)", borderRadius: 24, overflow: "hidden" }}>
            <Img src={staticFile(productImage)} style={{ width: imgWidth, display: "block" }} />
          </div>
        )}
        <div style={{ marginTop: 44, padding: "24px 48px", backgroundColor: light ? "transparent" : "rgba(0,0,0,0.6)", borderRadius: 24, textAlign: "center" }}>
          <div style={{ fontFamily: fontHeading ?? FONT_FAMILY, fontSize: 64, fontWeight: "bold", color: light ? COLORS.ink : "white" }}>
            {productName}
          </div>
          <div style={{ fontFamily: fontBody ?? FONT_FAMILY, fontSize: 36, color: accentColor, marginTop: 12 }}>
            {tagline}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
```

---

## `src/ProductAd/BenefitChip.tsx`

```tsx
import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_FAMILY } from "../theme";

export const BenefitChip: React.FC<{
  readonly text: string;
  readonly delay: number;
  readonly accentColor: string;
  readonly light?: boolean;
}> = ({ text, delay, accentColor, light }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = spring({ fps, frame: frame - delay, config: { damping: 200 } });

  return (
    <div
      style={{
        fontFamily: FONT_FAMILY,
        fontSize: 40,
        color: light ? "#16202B" : "white",
        backgroundColor: light ? "rgba(255,255,255,0.55)" : "rgba(255,255,255,0.08)",
        border: `2px solid ${accentColor}`,
        borderRadius: 100,
        padding: "20px 48px",
        margin: "16px 0",
        opacity: progress,
        transform: `scale(${progress}) translateY(${(1 - progress) * 20}px)`,
      }}
    >
      {text}
    </div>
  );
};
```

---

## `src/ProductAd/BenefitScene.tsx`

Two modes from one prop: if `benefitText` contains `·` it renders **chips**
(split on `·`); otherwise it renders a **prose paragraph**. This is why you never
need to reshape a long benefit sentence into fake bullet points.

```tsx
import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, FONT_FAMILY } from "../theme";
import { BenefitChip } from "./BenefitChip";
import { SceneBackground } from "./SceneBackground";

export const BenefitScene: React.FC<{
  readonly benefitText: string;
  readonly accentColor: string;
  readonly backgroundImage?: string;
  readonly bgGradient?: string;
  readonly light?: boolean;
  readonly benefitTitle?: string;
  readonly fontHeading?: string;
  readonly fontBody?: string;
}> = ({
  benefitText, accentColor, backgroundImage, bgGradient, light,
  benefitTitle = "Что даёт приём:", fontHeading, fontBody,
}) => {
  const items = benefitText.split("·").map((s) => s.trim()).filter(Boolean);
  const isProse = items.length <= 1;

  if (isProse) {
    return (
      <ProseBenefit
        text={benefitText.trim()}
        accentColor={accentColor}
        backgroundImage={backgroundImage}
        bgGradient={bgGradient}
        light={light}
        benefitTitle={benefitTitle}
        fontHeading={fontHeading}
        fontBody={fontBody}
      />
    );
  }

  return (
    <AbsoluteFill>
      <SceneBackground backgroundImage={backgroundImage} fallback={bgGradient ?? "#120E1F"} overlay={0.3} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", padding: "48px 60px", backgroundColor: light ? "transparent" : "rgba(0,0,0,0.6)", borderRadius: 40 }}>
          {benefitTitle ? (
            <div style={{ fontFamily: fontHeading ?? FONT_FAMILY, fontSize: 44, color: accentColor, marginBottom: 40 }}>
              {benefitTitle}
            </div>
          ) : null}
          {items.map((item, i) => (
            <BenefitChip key={item} text={item} delay={i * 15} accentColor={accentColor} light={light} />
          ))}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ProseBenefit: React.FC<{
  readonly text: string;
  readonly accentColor: string;
  readonly backgroundImage?: string;
  readonly bgGradient?: string;
  readonly light?: boolean;
  readonly benefitTitle?: string;
  readonly fontHeading?: string;
  readonly fontBody?: string;
}> = ({ text, accentColor, backgroundImage, bgGradient, light, benefitTitle, fontHeading, fontBody }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = spring({ fps, frame, config: { damping: 200 } });

  return (
    <AbsoluteFill>
      <SceneBackground backgroundImage={backgroundImage} fallback={bgGradient ?? "#120E1F"} overlay={0.3} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "0 70px" }}>
        <div
          style={{
            display: "flex", flexDirection: "column", alignItems: "center",
            padding: "56px 64px", maxWidth: 900,
            backgroundColor: light ? "transparent" : "rgba(0,0,0,0.6)", borderRadius: 40,
            opacity: progress,
            transform: `scale(${0.96 + progress * 0.04}) translateY(${(1 - progress) * 24}px)`,
          }}
        >
          {benefitTitle ? (
            <div style={{ fontFamily: fontHeading ?? FONT_FAMILY, fontSize: 46, fontWeight: "bold", color: accentColor, marginBottom: 36, textAlign: "center" }}>
              {benefitTitle}
            </div>
          ) : null}
          <p style={{ margin: 0, fontFamily: fontBody ?? FONT_FAMILY, fontSize: 50, lineHeight: 1.42, color: light ? COLORS.ink : "white", textAlign: "center" }}>
            {text}
          </p>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
```

> The default `benefitTitle` and chip separator are conventions, not hard rules —
> localize/change them freely per project. Set `benefitTitle: ""` to hide the
> title (common for a pure prose benefit).

---

## `src/ProductAd/CtaScene.tsx`

Product image + a springy price + optional CTA line, with the legal disclaimer
pinned to the bottom. `productScale` multiplies the image width here too.

```tsx
import React from "react";
import { AbsoluteFill, Img, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, FONT_FAMILY } from "../theme";
import { SceneBackground } from "./SceneBackground";

export const CtaScene: React.FC<{
  readonly price: string;
  readonly ctaText: string;
  readonly disclaimerText: string;
  readonly productImage: string;
  readonly accentColor: string;
  readonly backgroundImage?: string;
  readonly productCutout?: boolean;
  readonly bgGradient?: string;
  readonly light?: boolean;
  readonly fontHeading?: string;
  readonly fontBody?: string;
  readonly productScale?: number;
}> = ({
  price, ctaText, disclaimerText, productImage, accentColor,
  backgroundImage, productCutout, bgGradient, light, fontHeading, fontBody, productScale = 1,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const priceScale = spring({ fps, frame: frame - 10, config: { damping: 150 } });
  const cutoutWidth = 540 * productScale;
  const cardWidth = 420 * productScale;

  return (
    <AbsoluteFill>
      <SceneBackground backgroundImage={backgroundImage} fallback={bgGradient ?? "#120E1F"} overlay={0.3} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "0 90px" }}>
        <Img
          src={staticFile(productImage)}
          style={
            productCutout
              ? { width: cutoutWidth, filter: "drop-shadow(0 26px 46px rgba(0,0,0,0.5))" }
              : { width: cardWidth, borderRadius: 16, boxShadow: "0 20px 40px rgba(0,0,0,0.5)" }
          }
        />
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", marginTop: 40, padding: "32px 56px", backgroundColor: light ? "transparent" : "rgba(0,0,0,0.6)", borderRadius: 32 }}>
          <div style={{ fontFamily: fontHeading ?? FONT_FAMILY, fontSize: 96, fontWeight: "bold", color: light ? COLORS.ink : "white", transform: `scale(${priceScale})` }}>
            {price}
          </div>
          {ctaText ? (
            <div style={{ fontFamily: fontBody ?? FONT_FAMILY, fontSize: 44, color: accentColor, marginTop: 20, textAlign: "center" }}>
              {ctaText}
            </div>
          ) : null}
        </div>
        <div style={{ position: "absolute", bottom: 80, left: 70, right: 70, padding: "18px 28px", backgroundColor: light ? "transparent" : "rgba(0,0,0,0.6)", borderRadius: 20, fontFamily: fontBody ?? FONT_FAMILY, fontSize: 22, lineHeight: 1.4, color: light ? COLORS.inkMuted : "rgba(255,255,255,0.85)", textAlign: "center" }}>
          {disclaimerText}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
```

---

## Registering a video — `src/Root.tsx`

```tsx
<Composition
  id="MyProductAd"
  component={ProductAd}
  durationInFrames={585}   // sum(scene durations) − 3×20
  fps={30}
  width={1080}
  height={1920}
  schema={productAdSchema}
  defaultProps={{
    productImage: "products/my-product-cut.png",
    productName: "Product name",
    tagline: "Short tagline",
    hookText: "Attention-grabbing line",
    benefitText: "One flowing sentence about what it does…",  // no "·" → prose
    price: "1695 ₽",
    ctaText: "",
    disclaimerText: "Legal/disclaimer boilerplate.",
    accentColor: "#059669",
    bgGradient: "linear-gradient(165deg, #FBFDF7 0%, #E4F0DB 100%)",
    light: true,
    productCutout: true,
    benefitTitle: "",
    hookDuration: 90,
    productDuration: 150,
    benefitDuration: 270,
    ctaDuration: 135,
    productScale: 1.3,
  }}
/>
```

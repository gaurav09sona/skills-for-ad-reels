/**
 * BITÁCORA KIT — componentes EXTRA del design system de landing_comunidad,
 * traducidos a movimiento para Remotion. Complementa BitacoraEdit.tsx.
 *
 * Cópialo a <RMT>/src/BitacoraKit.tsx e impórtalo:
 *   import { Mk, HeadlineFix, Washi, ChipOutline, Ficha, StickyCTA, revealIn } from "./BitacoraKit";
 *
 * Cada componente viene de una receta real del ANALISIS-DISENO-LANDING.md
 * (la sección está citada). Todos aceptan inS/outS en SEGUNDOS.
 */
import React from "react";
import {
  AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate, spring, Easing,
} from "remotion";

// ===== tokens .night (mismos que BitacoraEdit) =====
export const PAPER = "#16150f", PAPER2 = "#1c1b14", CARD = "#1f1e17", CARD2 = "#26251c";
export const INK = "#ece9dd", INK_HI = "#ffffff";
export const INK_60 = "rgba(236,233,221,0.56)", INK_15 = "rgba(236,233,221,0.14)", INK_08 = "rgba(236,233,221,0.07)";
export const LIME = "#faff69", LIME_D = "#fbff46", RED = "#c0392b";
export const SCRAWL_MUT = "#a0a0a0";   // tachones "a lápiz" en modo noche
export const SHADOW_PASTE = "0 1px 1px rgba(0,0,0,0.4), 0 10px 22px -8px rgba(0,0,0,0.85)";
export const SHADOW_STAMP = "2px 3px 0 rgba(0,0,0,0.9)";
export const GLOW = "0 0 18px 3px rgba(251,255,70,0.4)";

export const F_DISPLAY = `Bricolage800, "Arial Black", sans-serif`;
export const F_BODY = `Hanken700, system-ui, sans-serif`;
export const F_MONO = `Spline600, ui-monospace, monospace`;
export const F_HAND = `Caveat700, "Comic Sans MS", cursive`;
export const F_SERIF = `Georgia, "Times New Roman", serif`;

// ============================================================================
// §5.9 · REVEAL oficial de la marca: sube + escala + DESENFOCA.
// El blur es la firma; un fade normal no se ve igual. cubic-bezier(.16,1,.3,1)
// ============================================================================
export const revealIn = (frame: number, inS: number, fps: number, dur = 0.85) => {
  const p = interpolate(frame, [inS * fps, (inS + dur) * fps], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  return {
    opacity: p,
    transform: `translateY(${(1 - p) * 34}px) scale(${0.96 + p * 0.04})`,
    filter: `blur(${(1 - p) * 6}px)`,
  } as React.CSSProperties;
};

// ============================================================================
// §5.8 · Mk — TRAZOS DIBUJADOS A MANO ("la animación estrella" del sistema).
// Óvalo que rodea, subrayado grueso, tachón o flecha, que se DIBUJAN con
// stroke-dasharray. Es lo que más se siente "hecho a mano" en movimiento.
//   kind: "oval" rodea una palabra · "underline" subraya · "strike" tacha ·
//         "arrow" apunta · "circle-arrow" rodea y sale flecha
// Colócalo encima del texto con las mismas coords que la palabra.
// ============================================================================
export const Mk: React.FC<{
  kind?: "oval" | "underline" | "strike" | "arrow";
  inS: number; outS?: number; x: number; y: number; w: number; h?: number;
  color?: string; width?: number; dur?: number; fps?: number; rot?: number;
}> = ({ kind = "underline", inS, outS, x, y, w, h = 60, color = LIME_D, width = 9, dur = 0.9, fps = 30, rot = 0 }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [inS * fps, (inS + dur) * fps], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
    easing: Easing.bezier(0.6, 0.05, 0.2, 1),
  });
  const out = outS ? interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  if (p <= 0.001 || out <= 0.001) return null;

  const LEN = 1400; // largo suficiente para cualquier path
  const dash = { strokeDasharray: LEN, strokeDashoffset: LEN * (1 - p) } as React.CSSProperties;
  const common = { fill: "none", stroke: color, strokeWidth: width, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };

  return (
    <svg viewBox="0 0 100 100" preserveAspectRatio="none"
      style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: out, overflow: "visible", transform: `rotate(${rot}deg)`, pointerEvents: "none" }}>
      {kind === "oval" && (
        // óvalo a mano: no cierra perfecto, arranca y termina desfasado
        <path d="M92,50 C92,74 72,90 50,90 C26,90 7,74 7,50 C7,26 27,10 50,10 C74,10 93,25 93,52" {...common} style={dash} />
      )}
      {kind === "underline" && (
        <path d="M2,64 C22,54 42,72 62,60 C78,50 90,66 99,58" {...common} style={dash} />
      )}
      {kind === "strike" && (
        <>
          <path d="M1,52 C20,42 38,62 56,50 C74,38 88,58 99,46" {...common} style={dash} />
          <path d="M1,64 C22,56 40,72 58,62 C76,52 88,68 99,60" {...common} strokeWidth={width * 0.55} opacity={0.6} style={dash} />
        </>
      )}
      {kind === "arrow" && (
        <>
          <path d="M4,12 C28,30 52,48 88,72" {...common} style={dash} />
          <path d="M88,72 L64,68 M88,72 L82,48" {...common} style={dash} />
        </>
      )}
    </svg>
  );
};

// ============================================================================
// §5.7 · HeadlineFix — el patrón de titular ESTRELLA de la landing:
// una palabra del titular TACHADA + la corrección manuscrita encima con ✓.
// (en la landing: "Lo que falta es ~~talento~~  quién te pague ✓")
// Perfecto para un gancho: dices lo que la gente cree y lo corriges en vivo.
// ============================================================================
export const HeadlineFix: React.FC<{
  inS: number; outS: number; x: number; y: number; w?: number; fps?: number;
  pre: React.ReactNode;          // "Lo que falta es "
  wrong: string;                 // "talento"  (se tacha)
  fix: string;                   // "quién te pague"  (manuscrito encima)
  fixAt?: number;                // seg en que se dibuja el tachón (default inS+0.9)
  size?: number;
}> = ({ inS, outS, x, y, w = 1000, fps = 30, pre, wrong, fix, fixAt, size = 96 }) => {
  const frame = useCurrentFrame();
  const rv = revealIn(frame, inS, fps);
  const out = interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tAt = fixAt ?? inS + 0.9;
  const fixP = spring({ frame: frame - tAt * fps - 10, fps, config: { damping: 12 } });
  if (out <= 0.001) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, opacity: (rv.opacity as number) * out, transform: rv.transform, filter: rv.filter }}>
      <div style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: size, lineHeight: 0.86, letterSpacing: "-0.04em", color: INK_HI }}>
        {pre}
        <span style={{ position: "relative", display: "inline-block" }}>
          {wrong}
          {/* tachón dibujado sobre la palabra */}
          <Mk kind="strike" inS={tAt} x={-8} y={size * 0.18} w={size * wrong.length * 0.52} h={size * 0.5}
            color={SCRAWL_MUT} width={9} dur={0.5} fps={fps} />
          {/* corrección manuscrita arriba a la derecha, con ✓ */}
          <span style={{
            position: "absolute", left: "58%", top: -size * 0.42,
            fontFamily: F_HAND, fontSize: size * 0.46, color: LIME, whiteSpace: "nowrap",
            transform: `rotate(-6deg) scale(${0.7 + fixP * 0.3})`, opacity: fixP,
            textShadow: "0 2px 12px rgba(0,0,0,0.6)",
          }}>{fix} ✓</span>
        </span>
      </div>
    </div>
  );
};

// ============================================================================
// §5.6 · Washi — cinta lima rayada, rotada -1.5°, cruzando la pantalla con
// contenido en LOOP infinito. En la landing alterna beneficios propios con
// nombres de competidores tachados. En video da movimiento constante barato.
// ============================================================================
export const Washi: React.FC<{
  items: { text: string; strike?: boolean }[];
  inS: number; outS: number; y: number; fps?: number; speed?: number; rot?: number; size?: number;
}> = ({ items, inS, outS, y, fps = 30, speed = 90, rot = -1.5, size = 40 }) => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [inS * fps, inS * fps + 10, outS * fps - 8, outS * fps], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (a <= 0.001) return null;
  const shift = ((frame - inS * fps) / fps) * speed;
  const row = [...items, ...items]; // duplicado 2x para el loop
  return (
    <div style={{
      position: "absolute", left: -60, right: -60, top: y, opacity: a,
      transform: `rotate(${rot}deg)`, overflow: "hidden",
      background: `repeating-linear-gradient(90deg, rgba(255,255,255,.16) 0 9px, transparent 9px 18px), rgba(250,255,105,.92)`,
      borderTop: `1.5px solid ${PAPER}`, borderBottom: `1.5px solid ${PAPER}`,
      padding: "12px 0",
    }}>
      <div style={{ display: "flex", width: "max-content", transform: `translateX(${-(shift % 3000)}px)`, gap: 42, alignItems: "center" }}>
        {row.map((it, i) => (
          <span key={i} style={{ display: "flex", alignItems: "center", gap: 42, whiteSpace: "nowrap" }}>
            <span style={{
              fontFamily: F_DISPLAY, fontWeight: 800, fontSize: size, color: PAPER,
              textDecoration: it.strike ? "line-through" : "none",
              textDecorationThickness: it.strike ? 3 : undefined,
              opacity: it.strike ? 0.55 : 1,
            }}>{it.text}</span>
            <span style={{ fontFamily: F_SERIF, fontStyle: "italic", fontSize: size, color: PAPER, opacity: 0.5 }}>·</span>
          </span>
        ))}
      </div>
    </div>
  );
};

// ============================================================================
// §5.11 · ChipOutline — pastilla mono con BORDE (no rellena). Para listas de
// features sin gritar: "Sin nada técnico · En español · Desde tu celular".
// Rotación alternada ±0.8° y entrada escalonada.
// ============================================================================
export const ChipOutline: React.FC<{
  items: string[]; inS: number; outS: number; x: number; y: number;
  fps?: number; stagger?: number; size?: number; gap?: number;
}> = ({ items, inS, outS, x, y, fps = 30, stagger = 0.12, size = 26, gap = 16 }) => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (out <= 0.001) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, display: "flex", gap, flexWrap: "wrap", maxWidth: 900, opacity: out }}>
      {items.map((t, i) => {
        const p = spring({ frame: frame - (inS + i * stagger) * fps, fps, config: { damping: 12 } });
        return (
          <div key={i} style={{
            fontFamily: F_MONO, fontSize: size, letterSpacing: "0.04em",
            border: `1.5px solid ${INK}`, borderRadius: 100, padding: "9px 20px",
            background: CARD, color: INK,
            transform: `rotate(${i % 2 ? 0.8 : -0.8}deg) scale(${0.8 + p * 0.2})`,
            opacity: p,
          }}>{t}</div>
        );
      })}
    </div>
  );
};

// ============================================================================
// §5.10 · Ficha — tarjeta con PESTAÑA que sobresale ("FICHA 01"), borde ink,
// rotación alternada y media 9:16 con botón play lima. Para mostrar ejemplos.
// ============================================================================
export const Ficha: React.FC<{
  tab: string; title: string; desc?: string; badge?: string;
  media?: string;            // ruta de imagen (staticFile) opcional
  inS: number; outS: number; x: number; y: number; w?: number; fps?: number; rot?: number;
}> = ({ tab, title, desc, badge, media, inS, outS, x, y, w = 340, fps = 30, rot = -0.7 }) => {
  const frame = useCurrentFrame();
  const rv = revealIn(frame, inS, fps);
  const out = interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (out <= 0.001) return null;
  return (
    <div style={{
      position: "absolute", left: x, top: y, width: w,
      opacity: (rv.opacity as number) * out, transform: `${rv.transform} rotate(${rot}deg)`, filter: rv.filter,
      background: CARD, border: `1.5px solid ${INK}`, borderRadius: 4,
      boxShadow: SHADOW_PASTE, padding: 20,
    }}>
      {/* pestaña */}
      <div style={{
        position: "absolute", top: -15, left: 18,
        fontFamily: F_MONO, fontSize: 17, letterSpacing: "0.12em", textTransform: "uppercase",
        background: CARD2, border: `1.5px solid ${INK}`, padding: "3px 11px", color: INK,
      }}>{tab}</div>

      {media ? (
        <div style={{ aspectRatio: "9/16", border: `1.5px solid ${INK}`, borderRadius: 3, overflow: "hidden", position: "relative", marginBottom: 14 }}>
          <Img src={media} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
      ) : (
        <div style={{
          aspectRatio: "9/16", border: `1.5px solid ${INK}`, borderRadius: 3, marginBottom: 14,
          background: `repeating-linear-gradient(135deg, ${INK_08} 0 2px, transparent 2px 12px), ${PAPER2}`,
          display: "flex", alignItems: "center", justifyContent: "center",
        }}>
          <div style={{ width: 62, height: 62, borderRadius: "50%", background: LIME, border: `2px solid ${PAPER}`, boxShadow: SHADOW_STAMP, display: "flex", alignItems: "center", justifyContent: "center", color: PAPER, fontSize: 26 }}>▶</div>
        </div>
      )}
      {badge && <div style={{ display: "inline-block", fontFamily: F_MONO, fontSize: 15, background: LIME, color: PAPER, padding: "4px 10px", borderRadius: 3, marginBottom: 8 }}>{badge}</div>}
      <div style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 34, letterSpacing: "-0.03em", color: INK_HI, lineHeight: 0.94 }}>{title}</div>
      {desc && <div style={{ fontFamily: F_BODY, fontSize: 21, color: INK_60, marginTop: 6, lineHeight: 1.35 }}>{desc}</div>}
    </div>
  );
};

// ============================================================================
// §5.15 · StickyCTA — barra inferior oscura que ENTRA desde abajo
// (translateY 150% → 0). Ideal para el cierre del video / la última frase.
// ============================================================================
export const StickyCTA: React.FC<{
  text: string; cta: string; inS: number; outS?: number; fps?: number;
}> = ({ text, cta, inS, outS, fps = 30 }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [inS * fps, (inS + 0.45) * fps], [1.5, 0], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic),
  });
  const out = outS ? interpolate(frame, [outS * fps - 10, outS * fps], [0, 1.5], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 0;
  const shift = Math.max(p, out);
  return (
    <div style={{
      position: "absolute", left: 24, right: 24, bottom: 24,
      transform: `translateY(${shift * 100}%)`,
      background: PAPER, border: `1.5px solid ${INK_15}`, borderRadius: 10,
      padding: "16px 16px 16px 30px", display: "flex", alignItems: "center", justifyContent: "space-between",
      boxShadow: "0 10px 30px rgba(0,0,0,.45)",
    }}>
      <span style={{ fontFamily: F_BODY, fontWeight: 700, fontSize: 38, color: INK }}>{text}</span>
      <span style={{
        fontFamily: F_BODY, fontWeight: 700, fontSize: 34, background: LIME, color: PAPER,
        border: `2px solid ${PAPER}`, borderRadius: 4, padding: "12px 26px",
        boxShadow: SHADOW_STAMP, transform: "rotate(-0.8deg)",
      }}>{cta} →</span>
    </div>
  );
};

// ============================================================================
// §5.4 · Highlight de marcador lima para BODY/titulares (no solo el karaoke):
// la banda lima se "pinta" de izquierda a derecha.
// ============================================================================
export const Marker: React.FC<{ children: React.ReactNode; inS: number; fps?: number; dur?: number }> =
  ({ children, inS, fps = 30, dur = 0.45 }) => {
    const frame = useCurrentFrame();
    const p = interpolate(frame, [inS * fps, (inS + dur) * fps], [0, 100], {
      extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.quad),
    });
    return (
      <span style={{
        background: `linear-gradient(transparent 8%, ${LIME} 8% 96%, transparent 96%)`,
        backgroundSize: `${p}% 100%`, backgroundRepeat: "no-repeat",
        color: p > 45 ? PAPER : INK_HI, padding: "0 .06em", borderRadius: 2,
        transition: "none",
      }}>{children}</span>
    );
  };

// ============================================================================
// MODO CLARO (papel crema) — para alternar secciones y romper la monotonía.
// Son los MISMOS componentes: solo cambia el juego de tokens.
// Envuelve la sección en <PaperLight> y pasa los tokens claros.
// ============================================================================
export const LIGHT = {
  PAPER: "#f4f1e8", PAPER2: "#efebdd", CARD: "#fcfbf6", CARD2: "#f7f4ea",
  INK: "#16150f", INK_HI: "#0d0c07", INK_60: "rgba(22,21,15,.56)", INK_15: "rgba(22,21,15,.13)",
  LIME: "#faff69", LIME_INK: "#4f5100",  // ← sobre papel el TEXTO lima debe ser dark-olive
  GRID: "rgba(40,70,120,.07)",
  SHADOW_PASTE: "0 1px 1px rgba(22,21,15,.08), 0 10px 22px -8px rgba(22,21,15,.32)",
  SHADOW_STAMP: "2px 3px 0 rgba(22,21,15,.85)",
};

export const PaperLight: React.FC<{ vis?: number }> = ({ vis = 1 }) => (
  <AbsoluteFill style={{
    opacity: vis,
    background: `
      linear-gradient(${LIGHT.GRID} 1px, transparent 1px) 0 0 / 100% 30px,
      linear-gradient(90deg, ${LIGHT.GRID} 1px, transparent 1px) 0 0 / 30px 100%,
      radial-gradient(120% 80% at 70% -10%, #faf7ef 0, ${LIGHT.PAPER} 46%, #ece7d8 100%)`,
  }} />
);

// ############################################################################
// TEMA TERMINAL (branding-dante, el de las GUÍAS de la Bóveda) — para mostrar
// prompts y código. Convive con el tema bitácora: mismo lima #faff69.
// Tokens reales de lead_magnets_dante/app/globals.css
// ############################################################################
export const T = {
  VOID: "#151515", CARBON: "#1f1f1c", GRAPHITE: "#282828", IRON: "#3a3a3a",
  STEEL: "#414141", TRUE_BLACK: "#000000",
  SMOKE: "#a0a0a0", FOG: "#bcbcbb", BONE: "#dfdfdf", PAPER: "#e5e7eb", WHITE: "#ffffff",
  LIME: "#faff69", LIME_GLOW: "#fbff46", DARK_OLIVE: "#4f5100", OLIVE_INK: "#161600",
};
export const F_CODE = `Inconsolata, ui-monospace, SFMono-Regular, Menlo, monospace`;

// ============================================================================
// PromptBox ⭐ — la caja de prompt REAL de sus guías: carbon + borde iron,
// Inconsolata, prefijo "$ " en lima. Con `typeS` el prompt se ESCRIBE solo
// (efecto terminal) — lo más útil para los tutoriales donde muestra prompts.
// ============================================================================
export const PromptBox: React.FC<{
  text: string; inS: number; outS: number; x: number; y: number; w?: number;
  title?: string; fps?: number; typeS?: number; size?: number; rot?: number;
}> = ({ text, inS, outS, x, y, w = 900, title = "El Prompt", fps = 30, typeS, size = 26, rot = -0.5 }) => {
  const frame = useCurrentFrame();
  const rv = revealIn(frame, inS, fps);
  const out = interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // typewriter: si typeS está, revela n caracteres por segundo hasta llenar
  const shown = typeS
    ? text.slice(0, Math.max(0, Math.floor(interpolate(frame, [(inS + 0.35) * fps, (inS + 0.35 + typeS) * fps], [0, text.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }))))
    : text;
  const caret = typeS && shown.length < text.length && Math.floor(frame / 8) % 2 === 0;
  if (out <= 0.001) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, opacity: (rv.opacity as number) * out, transform: `${rv.transform} rotate(${rot}deg)`, filter: rv.filter }}>
      {title && (
        <div style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: size * 1.5, color: T.WHITE, marginBottom: 12, letterSpacing: "-0.02em" }}>{title}</div>
      )}
      <div style={{ background: T.CARBON, border: `1px solid ${T.IRON}`, borderRadius: 10, padding: "22px 26px", boxShadow: SHADOW_PASTE }}>
        <pre style={{ fontFamily: F_CODE, fontSize: size, color: T.PAPER, whiteSpace: "pre-wrap", wordBreak: "break-word", margin: 0, lineHeight: 1.5 }}>
          <span style={{ color: T.LIME }}>$ </span>{shown}
          {caret && <span style={{ color: T.LIME }}>▋</span>}
        </pre>
      </div>
    </div>
  );
};

// Código inline (fondo graphite, Inconsolata) — para nombres de herramientas/campos
export const Code: React.FC<{ children: React.ReactNode; size?: number }> = ({ children, size = 30 }) => (
  <span style={{ fontFamily: F_CODE, fontSize: size, background: T.GRAPHITE, color: T.PAPER, borderRadius: 4, padding: "2px 8px" }}>{children}</span>
);

// ============================================================================
// §6.3 · StampWord — palabra ENMARCADA en una caja rotada (la landing la usa
// para destacar palabras dentro de los párrafos de la carta de ventas).
// ============================================================================
export const StampWord: React.FC<{ children: React.ReactNode; inS: number; fps?: number; color?: string; size?: number; rot?: number }> =
  ({ children, inS, fps = 30, color = LIME, size = 40, rot = -2 }) => {
    const frame = useCurrentFrame();
    const p = spring({ frame: frame - inS * fps, fps, config: { damping: 11 } });
    return (
      <span style={{
        display: "inline-block", border: `2.5px solid ${color}`, borderRadius: 4,
        padding: "2px 12px", color, fontFamily: F_DISPLAY, fontWeight: 800, fontSize: size,
        transform: `rotate(${rot}deg) scale(${0.8 + p * 0.2})`, opacity: p,
      }}>{children}</span>
    );
  };

// ============================================================================
// §6.12 · Checklist — lista con CUADRADITOS lima que se marcan uno por uno.
// Para "lo que incluye" / "lo que necesitas".
// ============================================================================
export const Checklist: React.FC<{
  items: string[]; inS: number; outS: number; x: number; y: number;
  fps?: number; stagger?: number; size?: number;
}> = ({ items, inS, outS, x, y, fps = 30, stagger = 0.28, size = 34 }) => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (out <= 0.001) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: out, display: "flex", flexDirection: "column", gap: 16 }}>
      {items.map((t, i) => {
        const at = inS + i * stagger;
        const p = spring({ frame: frame - at * fps, fps, config: { damping: 12 } });
        const check = interpolate(frame, [(at + 0.12) * fps, (at + 0.3) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 16, opacity: p, transform: `translateX(${(1 - p) * 22}px)` }}>
            <div style={{
              width: size * 0.82, height: size * 0.82, flexShrink: 0, borderRadius: 3,
              border: `2px solid ${INK}`, background: check > 0.5 ? LIME : "transparent",
              display: "flex", alignItems: "center", justifyContent: "center",
              color: PAPER, fontSize: size * 0.6, fontWeight: 900,
            }}>{check > 0.5 ? "✓" : ""}</div>
            <span style={{ fontFamily: F_BODY, fontWeight: 700, fontSize: size, color: INK }}>{t}</span>
          </div>
        );
      })}
    </div>
  );
};

// ============================================================================
// §6.5 · BigNumber — cifra GIGANTE en lima con anotación Caveat al margen
// (la landing lo usa en la sección de números: "<$20", "$0/mes").
// ============================================================================
export const BigNumber: React.FC<{
  value: string; note?: string; sub?: string; inS: number; outS: number;
  x: number; y: number; fps?: number; size?: number;
}> = ({ value, note, sub, inS, outS, x, y, fps = 30, size = 190 }) => {
  const frame = useCurrentFrame();
  const rv = revealIn(frame, inS, fps, 0.7);
  const out = interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const noteP = spring({ frame: frame - (inS + 0.45) * fps, fps, config: { damping: 12 } });
  if (out <= 0.001) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: (rv.opacity as number) * out, transform: rv.transform, filter: rv.filter }}>
      <div style={{ position: "relative", display: "inline-block" }}>
        <span style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: size, color: LIME, letterSpacing: "-0.05em", lineHeight: 0.85, textShadow: `0 0 40px rgba(251,255,70,0.28)` }}>{value}</span>
        {note && (
          <span style={{
            position: "absolute", left: "104%", top: size * 0.12, whiteSpace: "nowrap",
            fontFamily: F_HAND, fontSize: size * 0.28, color: LIME,
            transform: `rotate(-7deg) scale(${0.7 + noteP * 0.3})`, opacity: noteP,
          }}>↙ {note}</span>
        )}
      </div>
      {sub && <div style={{ fontFamily: F_BODY, fontWeight: 700, fontSize: size * 0.17, color: INK_60, marginTop: 10, maxWidth: 460 }}>{sub}</div>}
    </div>
  );
};

// ============================================================================
// Callout — caja de aviso tipo "⚠ ANTES DE EMPEZAR" de las guías:
// fondo tenue, borde, etiqueta mono arriba.
// ============================================================================
export const Callout: React.FC<{
  label: string; children: React.ReactNode; inS: number; outS: number;
  x: number; y: number; w?: number; fps?: number; accent?: string; size?: number;
}> = ({ label, children, inS, outS, x, y, w = 820, fps = 30, accent = LIME, size = 30 }) => {
  const frame = useCurrentFrame();
  const rv = revealIn(frame, inS, fps);
  const out = interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (out <= 0.001) return null;
  return (
    <div style={{
      position: "absolute", left: x, top: y, width: w,
      opacity: (rv.opacity as number) * out, transform: `${rv.transform} rotate(-0.4deg)`, filter: rv.filter,
      background: "rgba(250,255,105,0.07)", border: `1.5px solid ${accent}`, borderRadius: 8,
      padding: "20px 24px", boxShadow: SHADOW_PASTE,
    }}>
      <div style={{ fontFamily: F_MONO, fontSize: size * 0.62, letterSpacing: "0.12em", textTransform: "uppercase", color: accent, marginBottom: 10 }}>{label}</div>
      <div style={{ fontFamily: F_BODY, fontWeight: 700, fontSize: size, color: INK, lineHeight: 1.4 }}>{children}</div>
    </div>
  );
};

// ============================================================================
// §6.13 · Seal — sello circular tipo "30 días" (garantía / badge).
// ============================================================================
export const Seal: React.FC<{
  top: string; big: string; bottom?: string; inS: number; outS?: number;
  x: number; y: number; d?: number; fps?: number;
}> = ({ top, big, bottom, inS, outS, x, y, d = 230, fps = 30 }) => {
  const frame = useCurrentFrame();
  const p = spring({ frame: frame - inS * fps, fps, config: { damping: 10 } });
  const out = outS ? interpolate(frame, [outS * fps - 8, outS * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  const spin = interpolate(frame - inS * fps, [0, 40], [-14, -6], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (out <= 0.001) return null;
  return (
    <div style={{
      position: "absolute", left: x, top: y, width: d, height: d, borderRadius: "50%",
      border: `3px solid ${LIME}`, background: "rgba(250,255,105,0.08)",
      display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center",
      opacity: p * out, transform: `rotate(${spin}deg) scale(${0.6 + p * 0.4})`, boxShadow: GLOW,
    }}>
      <span style={{ fontFamily: F_MONO, fontSize: d * 0.075, letterSpacing: "0.14em", textTransform: "uppercase", color: LIME }}>{top}</span>
      <span style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: d * 0.3, color: LIME, lineHeight: 0.9, letterSpacing: "-0.03em" }}>{big}</span>
      {bottom && <span style={{ fontFamily: F_HAND, fontSize: d * 0.14, color: LIME }}>{bottom}</span>}
    </div>
  );
};

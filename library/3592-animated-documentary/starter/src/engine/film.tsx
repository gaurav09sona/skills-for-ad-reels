// The compositor: draws every frame of the film on one canvas.
// - each shot is one slow, eased spline camera move (never parked), hard cuts between shots
// - layers move at different speeds by depth (parallax), so flat drawings get real depth
// - characters are lit by the shot's look (lit side / shade side / warm key rim), with a soft contact shadow
// - screen-space light pool, vignette, bloom and a gentle grade finish every frame
// - burned-in captions; audit mode logs any lettering that touches the frame edge, the captions, or a character
import React, { useEffect, useRef, useState } from "react";
import { AbsoluteFill, Audio, Sequence, useCurrentFrame, staticFile, delayRender, continueRender, getInputProps } from "remotion";
import { loadFont as loadPaper } from "@remotion/google-fonts/Inter";
import { loadFont as loadSign } from "@remotion/google-fonts/LondrinaSolid";
import { loadFont as loadChalk } from "@remotion/google-fonts/CaveatBrush";
import { loadFont as loadStamp } from "@remotion/google-fonts/SpecialElite";
import { rgba, AUD, CTX } from "./kit";
import { Pen } from "./pen";
import { drawHisto } from "./rig";
import type { Seg, CamK, CActor, Plan } from "./types";

const W = 1920, H = 1080;
const FONTS = [loadSign("normal", { weights: ["400"], subsets: ["latin"] }), loadChalk("normal", { weights: ["400"], subsets: ["latin"] }),
  loadStamp("normal", { weights: ["400"], subsets: ["latin"] }), loadPaper("normal", { weights: ["500", "600", "700", "900"], subsets: ["latin"] })];
const AUDIT = !!(getInputProps() as { audit?: boolean }).audit;
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

/** Catmull-Rom through the keys: smooth, continuous velocity */
const camOf = (s: Seg, f: number): CamK => {
  const keys = s.keys; let i = 0; while (i < keys.length - 2 && f > keys[i + 1][0]) i++;
  const k0 = keys[Math.max(0, i - 1)], k1 = keys[i], k2 = keys[i + 1], k3 = keys[Math.min(keys.length - 1, i + 2)];
  const t = clamp01((f - k1[0]) / (k2[0] - k1[0] || 1)), t2 = t * t, t3 = t2 * t;
  const cr = (j: number) => 0.5 * (2 * k1[j] + (-k0[j] + k2[j]) * t + (2 * k0[j] - 5 * k1[j] + 4 * k2[j] - k3[j]) * t2 + (-k0[j] + 3 * k1[j] - 3 * k2[j] + k3[j]) * t3);
  return { x: cr(1), y: cr(2), z: Math.max(1, cr(3)), r: cr(4) };
};
/** world -> screen for a layer at parallax depth par (1 = focus plane) */
const apply = (g: CanvasRenderingContext2D, c: CamK, par: number) => {
  const z = c.z * (1 + (par - 1) * 0.75), d = (par - 1) * 1.6 + 1;
  g.translate(W / 2, H / 2); g.rotate((c.r * Math.PI) / 180); g.scale(z, z);
  g.translate(-(960 + (c.x - 960) * d), -(540 + (c.y - 540) * d));
};
const bufs: HTMLCanvasElement[] = [];
const buf = (i: number, w = W, h = H) => bufs[i] ?? (bufs[i] = Object.assign(document.createElement("canvas"), { width: w, height: h }));
const ID = (g: CanvasRenderingContext2D) => g.setTransform(1, 0, 0, 1, 0, 0);
const ACT: [number, number, number, number][] = [];

const drawActor = (g: CanvasRenderingContext2D, a: CActor, s: Seg) => {
  const sc = a.h / 1000, m = g.getTransform(), L = s.look;
  const A = buf(1), ag = A.getContext("2d")!; ID(ag); ag.clearRect(0, 0, W, H); ag.setTransform(m); ag.translate(a.x - 300 * sc, a.y - 975 * sc); ag.scale(sc, sc);
  drawHisto(new Pen(ag), a.o, a.op);
  const px = a.x, py = a.y - a.h * 0.5, cx = m.a * px + m.c * py + m.e, cy = m.b * px + m.d * py + m.f, r = a.h * 0.5 * Math.hypot(m.a, m.b);
  const dx = L.kx * W - cx, dy = L.ky * H - cy, d = Math.hypot(dx, dy) || 1, ux = dx / d, uy = dy / d;
  { const hw = a.h * 0.17 * Math.hypot(m.a, m.b), top = m.b * px + m.d * (a.y - a.h * 0.92) + m.f, bot = m.b * px + m.d * a.y + m.f; ACT.push([cx - hw, top, cx + hw, bot]); }
  const B = buf(2), bg = B.getContext("2d")!;
  const pass = (stops: [number, string][], op: GlobalCompositeOperation) => { ID(bg); bg.globalCompositeOperation = "source-over"; bg.clearRect(0, 0, W, H);
    const gr = bg.createLinearGradient(cx + ux * r, cy + uy * r, cx - ux * r, cy - uy * r); stops.forEach(([t, c]) => gr.addColorStop(t, c)); bg.fillStyle = gr; bg.fillRect(0, 0, W, H);
    bg.globalCompositeOperation = "destination-in"; bg.drawImage(A, 0, 0); g.globalCompositeOperation = op; g.drawImage(B, 0, 0); };
  g.save(); ID(g); g.drawImage(A, 0, 0);
  pass([[0, L.amb], [0.5, L.amb], [1, L.shade]], "multiply");
  pass([[0, rgba(L.key, 0.3)], [0.3, rgba(L.key, 0)], [1, rgba(L.key, 0)]], "screen");
  g.restore(); g.globalCompositeOperation = "source-over";
};

const drawScene = (g: CanvasRenderingContext2D, plan: Plan, s: Seg, fr: number, c: CamK) => {
  const f = fr - s.a, L = s.look;
  for (const k of Object.keys(CTX)) delete CTX[k]; Object.assign(CTX, s.ctx ?? {});
  const cast = plan.cast(s, f, fr);
  ID(g); g.fillStyle = s.bg; g.fillRect(0, 0, W, H);
  for (const Lr of s.set) {
    g.save(); apply(g, c, Lr.par);
    if (Lr.draw) Lr.draw(new Pen(g), f);
    if (Lr.cast) for (const a of cast) if (a.slot === Lr.cast) {
      if (!a.noShadow) { g.save(); g.globalCompositeOperation = "multiply"; g.filter = "blur(8px)"; g.fillStyle = "rgba(30,22,44,0.5)"; g.beginPath(); g.ellipse(a.x, a.y - a.h * 0.02, a.h * 0.17, a.h * 0.03, 0, 0, 7); g.fill(); g.restore(); }
      drawActor(g, a, s);
    }
    g.restore(); g.filter = "none"; g.globalCompositeOperation = "source-over"; g.globalAlpha = 1;
  }
  // screen-space light: shadow pool away from the key, vignette, key glow, bloom, grade
  ID(g); const kx = L.kx * W, ky = L.ky * H, RM = Math.max(W, H), Rm = Math.min(W, H);
  g.globalCompositeOperation = "multiply"; let gr = g.createRadialGradient(W - kx, H - ky, 0, W - kx, H - ky, RM * 0.95);
  gr.addColorStop(0, rgba(L.pool, L.vig)); gr.addColorStop(0.55, rgba(L.pool, L.vig * 0.4)); gr.addColorStop(1, rgba(L.pool, 0)); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  gr = g.createRadialGradient(W / 2, H / 2, Rm * 0.46, W / 2, H / 2, RM * 0.72); gr.addColorStop(0, rgba(L.pool, 0)); gr.addColorStop(1, rgba(L.pool, L.vig)); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = "screen"; gr = g.createRadialGradient(kx, ky, 0, kx, ky, RM * 0.55);
  gr.addColorStop(0, rgba(L.key, 0.34)); gr.addColorStop(0.5, rgba(L.key, 0.1)); gr.addColorStop(1, rgba(L.key, 0)); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const BL = buf(5, W / 2, H / 2), bl = BL.getContext("2d")!; ID(bl); bl.filter = "blur(10px) brightness(0.62) contrast(2.4)"; bl.drawImage(g.canvas, 0, 0, W / 2, H / 2); bl.filter = "none";
  g.globalAlpha = 0.5; g.drawImage(BL, 0, 0, W, H); g.globalAlpha = 1;
  g.globalCompositeOperation = "source-over"; g.filter = s.grade ?? "contrast(1.14) saturate(1.3)"; g.drawImage(g.canvas, 0, 0); g.filter = "none";
};

/** audit mode (--props='{"audit":true}'): logs AUD|frame|EDGE / SUB / ACTOR / TEXT problems to the render log */
const audit = (plan: Plan, f: number) => { const M = 44, sub = plan.SUBS.some((x) => f >= x.at && f < x.end);
  for (const t of AUD) { const [x0, y0, x1, y1] = t.b; if (x1 < 0 || x0 > W || y1 < 0 || y0 > H) continue;
    if (x0 < M || x1 > W - M || y0 < M || y1 > H - M) console.log(`AUD|${f}|EDGE|${t.t}`); else if (sub && y1 > 925 && x1 > 420 && x0 < 1500) console.log(`AUD|${f}|SUB|${t.t}`);
    for (const a of ACT) if (x0 < a[2] && x1 > a[0] && y0 < a[3] && y1 > a[1]) console.log(`AUD|${f}|ACTOR|${t.t}`);
    for (const u of AUD) if (u !== t && u.t < t.t && x0 < u.b[2] && x1 > u.b[0] && y0 < u.b[3] && y1 > u.b[1]) console.log(`AUD|${f}|TEXT|${t.t} + ${u.t}`); } };

const render = (g: CanvasRenderingContext2D, plan: Plan, s: Seg, f: number) => {
  AUD.length = 0; ACT.length = 0;
  drawScene(g, plan, s, f, camOf(s, f - s.a));
  if (AUDIT) audit(plan, f);
};

export const makeFilm = (plan: Plan): React.FC => () => {
  const f = useCurrentFrame(), ref = useRef<HTMLCanvasElement>(null);
  const s = plan.SEGS.find((x) => f >= x.a && f < x.b) ?? plan.SEGS[plan.SEGS.length - 1];
  const [ready, setReady] = useState(false);
  useEffect(() => { const h = delayRender("fonts"); Promise.all(FONTS.map((x) => x.waitUntilDone())).then(() => document.fonts.ready).then(() => { setReady(true); continueRender(h); }); }, []);
  useEffect(() => { if (ready && ref.current) render(ref.current.getContext("2d")!, plan, s, f); }, [f, s, ready]);
  const sub = plan.SUBS.find((x) => f >= x.at && f < x.end);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} />
      {sub && (
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 54 }}>
          <div style={{ fontFamily: '"Inter", sans-serif', fontWeight: 500, fontSize: 36, color: "#fff", background: "rgba(0,0,0,0.5)", padding: "2px 14px", textAlign: "center", lineHeight: 1.2, textShadow: "0 2px 3px #000" }}>{sub.text}</div>
        </AbsoluteFill>
      )}
      {plan.AUDIO.map(([src, at], j) => <Sequence key={j} from={at}><Audio src={staticFile(src)} /></Sequence>)}
    </AbsoluteFill>
  );
};

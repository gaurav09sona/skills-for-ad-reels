"use client";

/*
 * Pattern B starter — Multi-scene pipeline animation.
 *
 * Copy to src/components/<MyPipeline>.tsx, then:
 *  1. Update SCENE_COORDS with per-scene (agent → SVG xy) maps
 *  2. Update the <SceneGroup> calls with your scenes
 *  3. Build out the right-panel chat/output JSX
 *  4. Update keyframe generator scene boundaries + run to regen CSS
 *  5. Wire in src/app/[lang]/page.tsx
 *
 * See SKILL.md → "Pattern B — Multi-scene pipeline" for the full recipe.
 */

import type { Slice } from "@/lib/dict-types";

// Dictionary key — rename to match your slice in en.json / pt.json
type Props = { dict: Slice<"myPipeline"> };

// SVG centre → container-percent offset. 1 SVG unit = 0.25 cqw.
const off = (x: number, y: number) => ({ dx: (x - 200) / 4, dy: (y - 140) / 4 });

// One coord map per scene. Keys MUST match dict.scenes[i].pills[k].from / .to.
// The focal node (the one in every scene) stays at SVG (200, 140).
const SCENE_COORDS: Record<string, Record<string, { x: number; y: number }>> = {
  "scene-1-slug": {
    APP:   { x:  70, y: 140 },
    API:   { x: 200, y: 140 },   // focal — always centre
    REDIS: { x: 340, y:  70 },
    DB:    { x: 340, y: 210 },
  },
  // ... add a map per scene
};

type Pill = {
  pillIdx: number;
  sceneIdx: number;
  from: string;
  to: string;
  text: string;
  fromOff: { dx: number; dy: number };
  toOff:   { dx: number; dy: number };
  fromSvg: { x: number; y: number };
  toSvg:   { x: number; y: number };
};

const DOTS_PER_EDGE = 12; // must match the value in the keyframe generator

export default function MyPipeline({ dict }: Props) {
  // Build the global pill list from the dictionary scenes.
  let pillIndex = 0;
  const allPills: Pill[] = [];
  for (let si = 0; si < dict.scenes.length; si++) {
    const scene = dict.scenes[si];
    const coords = SCENE_COORDS[scene.id];
    for (const pill of scene.pills) {
      pillIndex++;
      const src = coords?.[pill.from] ?? { x: 200, y: 140 };
      const dst = coords?.[pill.to]   ?? { x: 200, y: 140 };
      allPills.push({
        pillIdx: pillIndex,
        sceneIdx: si + 1,
        from: pill.from,
        to:   pill.to,
        text: pill.text,
        fromOff: off(src.x, src.y),
        toOff:   off(dst.x, dst.y),
        fromSvg: src,
        toSvg:   dst,
      });
    }
  }

  // Group pills by scene so each scene's <g> renders its own dots.
  const pillsByScene: Record<number, Pill[]> = {};
  for (const p of allPills) {
    (pillsByScene[p.sceneIdx] ??= []).push(p);
  }

  return (
    <section id="my-pipeline" className="relative py-16 md:py-24">
      <div className="mx-auto max-w-7xl px-6">
        <div className="reveal mx-auto max-w-3xl text-center">
          <span className="eyebrow">{dict.eyebrow}</span>
          <h2 className="display mt-4 text-[clamp(34px,4.6vw,54px)]">
            {dict.title.line1}<br />
            <span className="display-italic">{dict.title.italic}</span>
          </h2>
          <p className="mt-6 text-[16px] leading-[1.8]">{dict.lead}</p>
        </div>

        <div className="reveal mt-12">
          <article className="card rounded-2xl p-6 shadow-lg">
            <div className="flex items-center justify-between gap-4 border-b border-[#E2DFFA] pb-4">
              <div>
                <span className="eyebrow">live pipeline</span>
                <h3 className="display mt-2 text-[18px] tracking-[0.04em] text-[#0D0B1F]">
                  {dict.chat.header}
                </h3>
              </div>
              {/* Cycling scene label — uses same `ragScene*` keyframes that
                  drive the SVG <g> crossfade, so it stays in sync. */}
              <div className="rag-scene-label">
                {dict.scenes.map((scene, i) => (
                  <span key={scene.id} data-scene={String(i + 1)}>● {scene.label}</span>
                ))}
              </div>
            </div>

            <div className="mt-5 grid gap-6 lg:grid-cols-12 lg:gap-8">
              {/* LEFT: multi-scene SVG graph */}
              <div className="lg:col-span-6">
                <div className="rag-stage relative" style={{ aspectRatio: "10/7" }}>
                  <svg viewBox="0 0 400 280" className="absolute inset-0 h-full w-full">
                    <defs>
                      <radialGradient id="ragNode" cx="50%" cy="50%" r="50%">
                        <stop offset="0%"   stopColor="#7C3AED" stopOpacity=".9" />
                        <stop offset="60%"  stopColor="#7C3AED" stopOpacity=".25" />
                        <stop offset="100%" stopColor="#7C3AED" stopOpacity="0" />
                      </radialGradient>
                    </defs>

                    {dict.scenes.map((scene, i) => (
                      <SceneGroup
                        key={scene.id}
                        sceneId={i + 1}
                        coords={SCENE_COORDS[scene.id] ?? {}}
                        labelMap={dict.agents as Record<string, string>}
                        focal="API"
                        pillEdges={pillsByScene[i + 1] ?? []}
                      />
                    ))}
                  </svg>

                  {/* Bidirectional pills — one per global pillIdx */}
                  {allPills.map((p) => (
                    <div
                      key={p.pillIdx}
                      className="rag-pill"
                      data-pill={p.pillIdx}
                      style={{
                        ["--from-dx" as never]: p.fromOff.dx,
                        ["--from-dy" as never]: p.fromOff.dy,
                        ["--to-dx"   as never]: p.toOff.dx,
                        ["--to-dy"   as never]: p.toOff.dy,
                      } as React.CSSProperties}
                    >
                      <span className="rag-pill-from">{p.from}</span>
                      <span className="rag-pill-arrow">→</span>
                      <span className="rag-pill-to">{p.to}:</span> {p.text}
                    </div>
                  ))}
                </div>
              </div>

              {/* RIGHT: chat / output panel — builds across all scenes */}
              <div className="lg:col-span-6">
                <div className="relative h-full rounded-xl border border-[#E2DFFA] bg-white p-5">
                  {/* TODO: implement per-reveal rows. See RagFlow.tsx for the
                      canonical chat-style implementation; replace with whatever
                      narrative your pipeline shows (ETL stats, build log, etc.). */}
                  <div className="rag-row" data-reveal="user-msg">{dict.chat.userQuery}</div>
                  <div className="rag-row" data-reveal="answer">{dict.chat.answerLines.join(" ")}</div>
                  <div className="rag-stamp">{dict.chat.stamp}</div>
                </div>
              </div>
            </div>

            <ul className="mt-6 grid grid-cols-2 gap-3 border-t border-[#E2DFFA] pt-4 md:grid-cols-4">
              {dict.metrics.map((m) => (
                <li key={m.label} className="flex flex-col">
                  <span className="mono text-[10px] tracking-[0.18em] uppercase text-[#6B6580]">{m.label}</span>
                  <span className="display mt-1 text-[18px] text-[#0D0B1F]">{m.value}</span>
                </li>
              ))}
            </ul>
          </article>
        </div>
      </div>
    </section>
  );
}

/* SceneGroup — renders nodes, breadcrumb dot trails, and labels for one
 * scene inside its own fading <g>. The .rag-scene wrapper handles the
 * scene crossfade via @keyframes ragScene{n}. */
function SceneGroup({
  sceneId,
  coords,
  labelMap,
  focal,
  pillEdges,
}: {
  sceneId: number;
  coords: Record<string, { x: number; y: number }>;
  labelMap: Record<string, string>;
  focal: string;
  pillEdges: Pill[];
}) {
  const focalCoord = coords[focal];
  return (
    <g className="rag-scene" data-scene={String(sceneId)}>
      {/* Breadcrumb dots — DOTS_PER_EDGE per pill, evenly spaced along
          the source → destination line. Each circle's class
          `rag-dot[data-pill][data-dot]` matches a generated keyframe. */}
      {pillEdges.flatMap((p) => {
        const dots = [];
        for (let k = 0; k < DOTS_PER_EDGE; k++) {
          const t = (k + 0.5) / DOTS_PER_EDGE;
          const cx = p.fromSvg.x + (p.toSvg.x - p.fromSvg.x) * t;
          const cy = p.fromSvg.y + (p.toSvg.y - p.fromSvg.y) * t;
          dots.push(
            <circle
              key={`dot-${p.pillIdx}-${k}`}
              className="rag-dot"
              data-pill={p.pillIdx}
              data-dot={k}
              cx={cx}
              cy={cy}
              r={1.4}
            />,
          );
        }
        return dots;
      })}

      {/* Outer nodes (everything except the focal node) */}
      {Object.entries(coords).map(([name, { x, y }]) => {
        if (name === focal) return null;
        return (
          <g key={name}>
            <circle cx={x} cy={y} r="14" fill="url(#ragNode)" />
            <circle cx={x} cy={y} r="7"  fill="#fff" stroke="#7C3AED" strokeWidth="1.5" />
          </g>
        );
      })}

      {/* Focal node — bigger, stronger stroke */}
      {focalCoord && (
        <>
          <circle cx={focalCoord.x} cy={focalCoord.y} r="26" fill="url(#ragNode)" opacity=".5" />
          <circle cx={focalCoord.x} cy={focalCoord.y} r="14" fill="#fff" stroke="#820AD1" strokeWidth="2" />
          <circle cx={focalCoord.x} cy={focalCoord.y} r="3.5" fill="#820AD1" />
        </>
      )}

      {/* Labels — outer above their node, focal below + bold */}
      <g fontFamily="IBM Plex Mono,monospace" fontSize="9" fill="#6B6580" letterSpacing="1">
        {Object.entries(coords).map(([name, { x, y }]) => {
          const text = labelMap[name.toLowerCase()] ?? labelMap[name] ?? name;
          if (name === focal) {
            return <text key={name} x={x} y={y + 36} textAnchor="middle" fill="#0D0B1F" fontWeight="600">{text}</text>;
          }
          return <text key={name} x={x} y={y - 22} textAnchor="middle">{text}</text>;
        })}
      </g>
    </g>
  );
}

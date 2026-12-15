/*
 * Starter component for an animated diagram. Copy to
 * src/components/<MyDiagram>.tsx and customise the marked sections.
 *
 * Assumes the matching dictionary slice is at dict.<myDiagram> and the
 * keyframe block from templates/styles.css has been appended to globals.css.
 *
 * Loop: 6 beats × 2s = 12s. For 8 beats use the 8-beat keyframes in the
 * styles template and add data-beat={7} / data-beat={8} message slots.
 */

"use client";

import type { Slice } from "@/lib/dict-types";

// 1. Add a corresponding key to dict-types' Dict / your en.json before importing.
//    (Replace `myDiagram` with whatever you named the dictionary slice.)
type Props = { dict: Slice<"myDiagram"> };

export default function MyDiagram({ dict }: Props) {
  // 2. Map each agent to its destination offset from the SVG centre (200,140).
  //    Formula: dx = (svg_x - 200) / 4, dy = (svg_y - 140) / 4
  const dest: Record<string, { dx: number; dy: number }> = {
    USER:  { dx: -35, dy:   0 },  // SVG (60, 140)
    AGENT: { dx:   0, dy:   0 },  // SVG (200,140) — focal node
    TOOL:  { dx:  35, dy:   0 },  // SVG (340,140)
    // ... add your agents here
  };

  // 3. Tag each scripted message with its destination from the dest table.
  const messages = dict.messages.map((m) => ({
    ...m,
    ...(dest[m.from] ?? { dx: 0, dy: 0 }),
  }));

  return (
    <section id="my-diagram" className="relative py-28 md:py-36">
      <div className="mx-auto max-w-7xl px-6">
        {/* Header */}
        <div className="reveal mx-auto max-w-3xl text-center">
          <span className="eyebrow">{dict.eyebrow}</span>
          <h2 className="display mt-4 text-[clamp(34px,4.6vw,54px)]">
            {dict.title.line1}<br />
            <span className="display-italic">{dict.title.italic}</span>
          </h2>
          <p className="mt-6 text-[16px] leading-[1.8]">{dict.lead}</p>
        </div>

        {/* Card */}
        <div className="reveal mt-16">
          <article className="card rounded-2xl p-6 shadow-lg">
            <div className="flex items-center justify-between gap-4 border-b border-[#E2DFFA] pb-4">
              <div>
                <span className="eyebrow">{dict.cardEyebrow}</span>
                <h3 className="display mt-2 text-[18px] tracking-[0.04em] text-[#0D0B1F]">
                  {dict.cardTitle}
                </h3>
              </div>
              <span className="mono inline-flex items-center gap-2 rounded-full border border-[#E2DFFA] bg-[#F0EFFE] px-2.5 py-1 text-[10px] tracking-[0.18em] uppercase text-[#6B6580]">
                <span className="ag-live" /> live
              </span>
            </div>

            <div className="mt-5 grid gap-6 lg:grid-cols-12 lg:gap-8">
              {/* LEFT: agent graph + travelling messages */}
              <div className="lg:col-span-6">
                <div className="ag-stage relative" style={{ aspectRatio: "16/11" }}>
                  <svg viewBox="0 0 400 280" className="absolute inset-0 h-full w-full">
                    <defs>
                      <radialGradient id="myNode" cx="50%" cy="50%" r="50%">
                        <stop offset="0%"   stopColor="#7C3AED" stopOpacity=".9" />
                        <stop offset="60%"  stopColor="#7C3AED" stopOpacity=".25" />
                        <stop offset="100%" stopColor="#7C3AED" stopOpacity="0" />
                      </radialGradient>
                      <linearGradient id="myEdge" x1="0" y1="0" x2="1" y2="0">
                        <stop offset="0%"   stopColor="#7C3AED" stopOpacity=".15" />
                        <stop offset="50%"  stopColor="#820AD1" stopOpacity=".7" />
                        <stop offset="100%" stopColor="#7C3AED" stopOpacity=".15" />
                      </linearGradient>
                    </defs>

                    {/* 4. Edges — connect your agents. Repeat <line/> per edge. */}
                    <g stroke="url(#myEdge)" strokeWidth="1.4" fill="none" strokeDasharray="4 6">
                      <line x1="80"  y1="140" x2="180" y2="140" />{/* USER → AGENT */}
                      <line x1="220" y1="140" x2="320" y2="140" />{/* AGENT → TOOL */}
                    </g>

                    {/* 5. Outer nodes (everything except the focal node). */}
                    {[
                      [60,  140, dict.agents.user],
                      [340, 140, dict.agents.tool],
                    ].map(([cx, cy, label]) => (
                      <g key={String(label)}>
                        <circle cx={cx as number} cy={cy as number} r="16" fill="url(#myNode)" />
                        <circle cx={cx as number} cy={cy as number} r="8"  fill="#fff" stroke="#7C3AED" strokeWidth="1.5" />
                      </g>
                    ))}

                    {/* 6. Focal node at (200, 140) — keep this exact position. */}
                    <circle cx="200" cy="140" r="26" fill="url(#myNode)" opacity=".5" />
                    <circle cx="200" cy="140" r="14" fill="#fff" stroke="#820AD1" strokeWidth="2" />
                    <circle cx="200" cy="140" r="3.5" fill="#820AD1" />

                    {/* 7. Labels. textAnchor + y offset depending on which side of the node. */}
                    <g fontFamily="IBM Plex Mono,monospace" fontSize="9" fill="#6B6580" letterSpacing="1">
                      <text x="60"  y="172" textAnchor="middle">{dict.agents.user}</text>
                      <text x="200" y="178" textAnchor="middle" fill="#0D0B1F" fontWeight="600">{dict.agents.agent}</text>
                      <text x="340" y="172" textAnchor="middle">{dict.agents.tool}</text>
                    </g>
                  </svg>

                  {/* 8. Travelling messages. Each gets data-beat={1..6}. */}
                  {messages.map((m, i) => (
                    <div
                      key={`${m.from}-${i}`}
                      className="ag-msg mono"
                      data-beat={i + 1}
                      style={{ ["--dx" as never]: m.dx, ["--dy" as never]: m.dy } as React.CSSProperties}
                    >
                      <span className="ag-msg-from">{m.from} →</span> {m.text}
                    </div>
                  ))}
                </div>
              </div>

              {/* RIGHT: output panel that reveals progressively */}
              <div className="lg:col-span-6">
                <div className="relative h-full rounded-xl border border-[#E2DFFA] bg-[#FBFAFF] p-5">
                  <div className="mono text-[11px] text-[#7C3AED] font-semibold">
                    {dict.output.header}
                  </div>

                  {/*
                   * 9. Output rows. data-reveal={N} = "fade in at start of beat N,
                   *    persist until loop end". Use the same beat numbers as the
                   *    messages so left and right stay in sync.
                   */}
                  <div className="mt-3 space-y-1 text-[13px] text-[#0D0B1F]">
                    {dict.output.lines.map((line, i) => (
                      <p
                        key={i}
                        className="ag-row"
                        data-reveal={String(Math.min(i + 2, 6))}
                      >
                        {line}
                      </p>
                    ))}
                  </div>

                  {/* 10. End-of-loop stamp (optional) */}
                  <div className="ag-stamp mono">
                    <svg viewBox="0 0 24 24" className="h-3.5 w-3.5" fill="none">
                      <path d="M5 12l4 4 10-10" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                    {dict.output.stamp}
                  </div>
                </div>
              </div>
            </div>

            {/* 11. Metrics strip (optional). Drop the <ul> if not needed. */}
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

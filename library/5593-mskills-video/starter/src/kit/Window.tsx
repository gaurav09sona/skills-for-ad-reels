import React from "react";
import { c, mono, sans } from "./keys";
import type { Box } from "./Player";

const TITLE = 56;

export const Window = ({ box, title, label, children }: { box?: Box; title?: string; label?: string; children?: React.ReactNode }) => (
  <div
    style={{
      position: "absolute",
      ...(box ? { left: box.x, top: box.y, width: box.w, height: box.h } : { inset: 0 }),
      borderRadius: 18,
      overflow: "hidden",
      background: c.panel,
      border: `2px solid ${c.line}`,
      boxShadow: "0 40px 100px rgba(0,0,0,0.55)",
      fontFamily: sans,
      color: c.ink,
    }}
  >
    <div style={{ height: TITLE, display: "flex", alignItems: "center", gap: 10, padding: "0 20px", background: c.screen, borderBottom: `2px solid ${c.line}` }}>
      {[c.line, c.line, c.line].map((dot, i) => (
        <div key={i} style={{ width: 14, height: 14, borderRadius: 7, background: dot }} />
      ))}
      <div style={{ flex: 1, textAlign: "center", fontSize: 26, fontWeight: 700, color: c.ink2 }}>{title}</div>
      {label ? <div style={{ fontFamily: mono, fontSize: 22, color: c.ink2 }}>{label}</div> : <div style={{ width: 62 }} />}
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, top: TITLE, bottom: 0 }}>{children}</div>
  </div>
);

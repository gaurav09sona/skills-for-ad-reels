// React e2e harness — mounts the real ParallaxSplash starter against the
// fixture manifest and exposes the same debug hooks as the vanilla fixture.

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { ParallaxSplash } from "../../templates/parallax-react/ParallaxSplash";
import type { ParallaxController } from "../../templates/parallax-react/lib/controller";

declare global {
  interface Window {
    __parallax?: ParallaxController;
    __mounted?: boolean;
    __readyMode?: string;
    __profiles?: string[];
    __errors?: string[];
    __unmount?: () => void;
  }
}

const q = new URLSearchParams(location.search);
const container = document.getElementById("root")!;
const root = createRoot(container);

root.render(
  <StrictMode>
    <>
      <ParallaxSplash
        manifestUrl={q.get("manifest") ?? "./frames/sequence-manifest.json"}
        posterSrc={q.get("noposter") ? undefined : "./frames/poster.png"}
        motionPreference={(q.get("motion") as "auto" | "full" | "reduced") ?? "auto"}
        dprCap={q.get("dprCap") ? Number(q.get("dprCap")) : undefined}
        headline="Fixture headline"
        sub="Fixture supporting copy."
        cta={<a className="splash-cta" href="#next">Get started</a>}
        onController={(c) => {
          window.__parallax = c;
          window.__mounted = true;
        }}
        onReady={(mode) => { window.__readyMode = mode; }}
        onError={(err) => { window.__errors = (window.__errors ?? []).concat(err.message); }}
        onProfileSelected={(name) => { window.__profiles = (window.__profiles ?? []).concat(name); }}
      />
      <main id="next" style={{ height: 4000 }}>
        <h2>Content below</h2>
        <p>Long content so the splash can scroll fully offscreen.</p>
      </main>
    </>
  </StrictMode>,
);

window.__unmount = () => root.unmount();

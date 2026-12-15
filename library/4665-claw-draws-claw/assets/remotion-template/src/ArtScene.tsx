import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  continueRender,
  delayRender,
  staticFile,
} from "remotion";

export const ArtScene: React.FC = () => {
  const frame = useCurrentFrame();
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const [bridgeReady, setBridgeReady] = useState(false);
  const handleRef = useRef<number | null>(null);
  const lastRenderedFrame = useRef<number>(-1);

  // Delay render until bridge is ready on first frame
  const [initialHandle] = useState(() =>
    delayRender("Waiting for art-bridge to load")
  );
  const initialHandleContinued = useRef(false);

  // Listen for messages from the iframe
  const onMessage = useCallback(
    (e: MessageEvent) => {
      if (!e.data?.type) return;

      if (e.data.type === "bridge-ready") {
        setBridgeReady(true);
        if (!initialHandleContinued.current) {
          initialHandleContinued.current = true;
          // Don't continue yet — wait for first frame render
        }
      }

      if (e.data.type === "frame-rendered") {
        lastRenderedFrame.current = e.data.frame;
        // Continue the render for this frame
        if (handleRef.current !== null) {
          continueRender(handleRef.current);
          handleRef.current = null;
        }
        // Also continue the initial handle if this is the first frame
        if (initialHandleContinued.current && initialHandle) {
          continueRender(initialHandle);
        }
      }
    },
    [initialHandle]
  );

  useEffect(() => {
    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
  }, [onMessage]);

  // Send frame to iframe whenever frame changes
  useEffect(() => {
    if (!bridgeReady) return;
    if (!iframeRef.current?.contentWindow) return;
    if (lastRenderedFrame.current === frame) return;

    // Delay render until this frame is painted
    handleRef.current = delayRender(`Rendering art frame ${frame}`);

    iframeRef.current.contentWindow.postMessage(
      { type: "render-frame", frame },
      "*"
    );
  }, [frame, bridgeReady]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      <iframe
        ref={iframeRef}
        src={staticFile("art-bridge.html")}
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: "100%",
          height: "100%",
          border: "none",
          display: "block",
        }}
        sandbox="allow-scripts allow-same-origin"
      />
    </AbsoluteFill>
  );
};

import type { CSSProperties, ReactNode } from "react";
import { AbsoluteFill } from "remotion";
// The app's own stylesheet, so its components look exactly as they do in the app.
import "@/app/globals.css";

/**
 * Load the app's fonts with @remotion/google-fonts (or staticFile for local fonts) and expose them under the
 * CSS variables the app's stylesheet reads, e.g. what next/font would set:
 *   const { fontFamily: body } = loadInter("normal", { weights: ["400", "600"], subsets: ["latin"] });
 *   const FONT_VARIABLES = { "--font-body": body } as CSSProperties;
 */
const FONT_VARIABLES = {} as CSSProperties;

export const Theme = ({ children }: { children: ReactNode }) => (
  <AbsoluteFill style={{ ...FONT_VARIABLES, background: "var(--background)", color: "var(--foreground)" }}>{children}</AbsoluteFill>
);

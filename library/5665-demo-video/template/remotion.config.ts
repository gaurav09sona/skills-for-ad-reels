import { createRequire } from "node:module";
import { dirname, resolve } from "node:path";
import { Config } from "@remotion/cli/config";

/** Remotion compiles this file to CommonJS, so no import.meta. Its CLI runs from the video folder. */
const VIDEO_DIR = process.cwd();
const require = createRequire(resolve(VIDEO_DIR, "package.json"));
/** The app whose real components the scenes render. */
const APP_DIR = resolve(VIDEO_DIR, "../<app>");
const SHIM = resolve(VIDEO_DIR, "src/app-shim");
const packageDir = (name: string) => dirname(require.resolve(`${name}/package.json`));

/**
 * Scenes import the app's own hooks and views through its path alias. Only what can't run in a video is swapped:
 * the data hook reads the snapshot, and framework-only modules (router links, images) become plain elements.
 * One React copy for both, or hooks break.
 */
Config.overrideWebpackConfig((config) => {
  const existing = config.resolve?.alias ?? {};
  const remotionAliases = Array.isArray(existing) ? existing : Object.entries(existing).map(([name, alias]) => ({ name, alias }));
  return {
    ...config,
    resolve: {
      ...config.resolve,
      alias: [
        ...remotionAliases,
        { name: "@/hooks/use-data", alias: resolve(SHIM, "use-data.ts"), onlyModule: true },
        { name: "next/link", alias: resolve(SHIM, "link.tsx"), onlyModule: true },
        { name: "@", alias: APP_DIR },
        { name: "react", alias: packageDir("react") },
        { name: "react-dom", alias: packageDir("react-dom") },
      ],
    },
  };
});

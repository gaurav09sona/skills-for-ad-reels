// Runs the shared behavioral suite against the vanilla ES-module implementation.

// @ts-expect-error — plain JS module without type declarations
import { createScheduler } from "../../templates/parallax-vanilla/lib/scheduler.js";
// @ts-expect-error — plain JS module without type declarations
import { createFrameCache } from "../../templates/parallax-vanilla/lib/frame-cache.js";
// @ts-expect-error — plain JS module without type declarations
import { createFrameLoader } from "../../templates/parallax-vanilla/lib/frame-loader.js";
// @ts-expect-error — plain JS module without type declarations
import { validateManifest, frameUrl, joinUrl } from "../../templates/parallax-vanilla/lib/manifest.js";
// @ts-expect-error — plain JS module without type declarations
import { selectProfile, fallbackProfile } from "../../templates/parallax-vanilla/lib/profile-selector.js";

import { defineBehaviorSuite } from "./behavior.shared";

defineBehaviorSuite({
  label: "vanilla",
  createScheduler,
  createFrameCache,
  createFrameLoader,
  validateManifest,
  frameUrl,
  joinUrl,
  selectProfile,
  fallbackProfile,
});

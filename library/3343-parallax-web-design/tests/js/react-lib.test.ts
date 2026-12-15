// Runs the shared behavioral suite against the React/TypeScript implementation.

import { createScheduler } from "../../templates/parallax-react/lib/scheduler";
import { createFrameCache } from "../../templates/parallax-react/lib/frame-cache";
import { createFrameLoader } from "../../templates/parallax-react/lib/frame-loader";
import { validateManifest, frameUrl, joinUrl } from "../../templates/parallax-react/lib/manifest";
import { selectProfile, fallbackProfile } from "../../templates/parallax-react/lib/profile-selector";

import { defineBehaviorSuite } from "./behavior.shared";

defineBehaviorSuite({
  label: "react-lib",
  createScheduler,
  createFrameCache,
  createFrameLoader,
  validateManifest,
  frameUrl,
  joinUrl,
  selectProfile,
  fallbackProfile,
});

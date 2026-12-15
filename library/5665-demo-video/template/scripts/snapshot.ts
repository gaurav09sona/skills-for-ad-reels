/**
 * The app data the scenes show, keyed by the URL (or key) the app's own data hook asks for,
 * so the shimmed hook in src/app-shim serves it to the app's real components unchanged.
 *
 * Fill this in with the app's OWN loaders (the functions its API routes or server components call).
 * Never hand-write or invent data here: the video shows what the app really shows.
 */
import type { ScriptSection } from "./script.ts";
// import { getDashboard, getRecord } from "../../<app>/lib/data.ts";

export const buildSnapshot = async (sections: ScriptSection[]): Promise<Record<string, unknown>> => {
  const snapshot: Record<string, unknown> = {};
  // snapshot["/api/dashboard"] = await getDashboard();
  for (const { id, scene, arg } of sections) {
    // Scenes whose heading names a record, e.g. `## 04-detail detail:<id>`.
    if (scene !== "detail") continue;
    if (!arg) throw new Error(`${id}: the ${scene} scene needs a record, e.g. "## ${id} ${scene}:<id>".`);
    // snapshot[`/api/records/${arg}`] = await getRecord(arg);
  }
  return snapshot;
};

import snapshot from "../generated/snapshot.json";

const DATA: Record<string, unknown> = snapshot;

/**
 * Stands in for the app's data hook (fetch, polling, SWR, React Query...): serves sync's snapshot,
 * so every frame renders the same real data. Match the app hook's name, signature and return shape exactly,
 * then alias the app's import path to this file in remotion.config.ts.
 */
export const useData = <T>(url: string) => ({
  data: (DATA[url] ?? null) as T | null,
  loadError: url in DATA ? null : `${url} isn't in the snapshot. Run pnpm sync.`,
});
